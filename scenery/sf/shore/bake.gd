extends SceneTree
## Compile the Bay's shoreline: distance fields, the ground levelled behind
## the edge, sea walls, piers, docks and moored boats.
## usage: godot --headless --path . -s scenery/sf/shore/bake.gd -- <tile directory>

const Geo := preload("res://scenery/sf/geo.gd")
const Survey := preload("res://scenery/sf/shore/survey.gd")
const Shore := preload("res://scenery/sf/shore/shore.gd")
const Port := preload("res://scenery/sf/shore/port.gd")
const River := preload("res://scenery/paris/terrain/river.gd")
const Bay := preload("res://scenery/bay.gd")
const Relief := Bay.ReliefSampler
const OUTPUT := "res://scenery/sf/shore/shore.res"
const SIZE := Vector2i(1280, 1792)
const QUAY := 304 # Three metres, as stored in the elevation rasters.
const DRY := 280 # The lowest dry land: 1.5 m.
const PATCH := 64

var dir: String
var grid := Geo.TILES.size * 4
var relief := Relief.new(false)
var tiles: Array[Survey] = []
var shores: Array[Shore] = []
var sea: River
var lakes: River
var codes := PackedInt32Array()


func _initialize() -> void:
	if OS.get_cmdline_user_args().size() != 1:
		printerr("Expected -- <tile directory>")
		quit(2)
		return
	dir = OS.get_cmdline_user_args()[0]
	tiles.resize(grid.x * grid.y)
	shores.resize(tiles.size())
	_run(_compile)
	var coast := {}
	var ponds := {}
	for tile in tiles:
		if not tile:
			quit(1)
			return
		if not tile.banks.is_empty():
			coast[tile.tile.cell] = tile.banks
		if not tile.ponds.is_empty():
			ponds[tile.tile.cell] = tile.ponds
	sea = River.new(coast, Geo)
	lakes = River.new(ponds, Geo)
	# The Marina lies on the closer relief, blended into the wide one.
	var corner := Vector2i(((Geo.project(-122.4500, 37.8130) + Geo.ORIGIN - Bay.FINE_START) / (Geo.PIXEL / 8.0)).floor()) / PATCH
	var limit := relief._fine.get_size() / PATCH
	var close := _level(Rect2i(corner * PATCH, (limit - corner).min(Vector2i(99, 5)) * PATCH), _place_close, _texel_close, 24)
	var levels := _level(Rect2i(Vector2i.ZERO, SIZE), _place, _texel, 4)
	_run(_build)
	var pack := Resource.new()
	pack.set_meta("fields", _merge())
	pack.set_meta("levels", levels)
	pack.set_meta("close", close)
	var totals := {"walls": 0, "docks": 0, "boats": 0}
	for part: String in totals:
		var kept := {}
		for i in tiles.size():
			var made: Variant = shores[i].get(part)
			if not made.is_empty():
				kept[tiles[i].tile.cell] = made
				totals[part] += made.size() if part == "boats" else made[Mesh.ARRAY_VERTEX].size()
		pack.set_meta(part, kept)
	print(coast.size(), " coastal districts, ", ponds.size(), " with lakes, ", levels.size(), " and ", close.size(), " levelled patches")
	print(totals.walls, " wall vertices, ", totals.docks, " dock vertices, ", totals.boats, " boats")
	quit(ResourceSaver.save(pack, OUTPUT, ResourceSaver.FLAG_COMPRESS))


func _run(work: Callable) -> void:
	var job := WorkerThreadPool.add_group_task(work, tiles.size(), 8)
	WorkerThreadPool.wait_for_group_task_completion(job)


func _compile(i: int) -> void:
	var index := Vector2i(i % grid.x, i / grid.x)
	var tile := Survey.new(relief.height_at)
	if tile.compile(index, dir, []):
		tiles[i] = tile
	else:
		printerr("Invalid tile: ", Geo.TILES.position * 4 + index)


func _build(i: int) -> void:
	var shore := Shore.new()
	shore.trace(tiles[i], _ground, sea.depth)
	shores[i] = shore


# One field holds both kinds of water. Open coasts are dry in it: there the
# terrain itself meets the sea.
func _merge() -> Dictionary:
	var fields := {}
	var pitch := Geo.WIDTH / 4.0 / River.FINE
	for i in tiles.size():
		var cell: Vector2i = tiles[i].tile.cell
		var coast: PackedByteArray = tiles[i].banks
		var ponds: PackedByteArray = tiles[i].ponds
		var origin: Vector2 = tiles[i].tile.origin
		var field := PackedByteArray()
		field.resize(River.FINE * River.FINE)
		field.fill(1)
		var used := false
		for y in River.FINE:
			for x in River.FINE:
				var at := y * River.FINE + x
				var value := ponds[at] if not ponds.is_empty() else 1
				if not coast.is_empty() and coast[at] > value and Port.sheltered(origin + (Vector2(x, y) + Vector2.ONE * 0.5) * pitch):
					value = coast[at]
				field[at] = value
				used = used or value > 1
		if used:
			fields[cell] = field
	return fields


static func _place(x: int, y: int) -> Vector2:
	return (Vector2(x, y) + Vector2.ONE * 0.5) * Geo.PIXEL - Geo.ORIGIN


func _texel(x: int, y: int) -> Color:
	return relief._heights.get_pixel(x, y) if y < 1280 else relief._south.get_pixel(x, y - 1280)


static func _place_close(x: int, y: int) -> Vector2:
	return Bay.FINE_START + (Vector2(x, y) + Vector2.ONE * 0.5) * (Geo.PIXEL / 8.0) - Geo.ORIGIN


func _texel_close(x: int, y: int) -> Color:
	return relief._fine.get_pixel(x, y)


# The terrain is cut along the mapped shoreline when it is drawn. Carry the
# level of the waterfront out under the edge and below every pier, so the
# cut is a clean step, and lift the land that the survey left awash. Clear
# alpha marks the ground whose nearest water is a lake.
func _level(area: Rect2i, place: Callable, texel: Callable, steps: int) -> Dictionary:
	var size := area.size
	codes = PackedInt32Array()
	codes.resize(size.x * size.y)
	var state := PackedByteArray() # 0 leave, 1 settled, 2 water waiting
	state.resize(codes.size())
	var still := PackedByteArray()
	still.resize(codes.size())
	var waiting := PackedInt32Array()
	for y in size.y:
		for x in size.x:
			var i := y * size.x + x
			var c: Color = texel.call(area.position.x + x, area.position.y + y)
			var h := c.r8 * 256 + c.g8
			var at: Vector2 = place.call(area.position.x + x, area.position.y + y)
			var coast := sea.depth(at)
			if lakes.depth(at) > maxf(coast, -River.REACH + 1.0):
				still[i] = 1
			if Port.sheltered(at):
				if coast > 0.0 and still[i] == 0:
					state[i] = 2
					waiting.append(i)
				else:
					state[i] = 1
					h = maxi(h, QUAY if coast > -River.REACH + 1.0 else DRY)
			codes[i] = h
	for step in steps:
		var settled := {}
		var later := PackedInt32Array()
		for i in waiting:
			var x := i % size.x
			var y := i / size.x
			var total := 0
			var count := 0
			for j in range(maxi(0, y - 1), mini(size.y, y + 2)):
				for k in range(maxi(0, x - 1), mini(size.x, x + 2)):
					if state[j * size.x + k] == 1:
						total += codes[j * size.x + k]
						count += 1
			if count > 0:
				settled[i] = clampi(roundi(float(total) / count), QUAY, 336)
			else:
				later.append(i)
		for i: int in settled:
			codes[i] = settled[i]
			state[i] = 1
		waiting = later
	var patches := {}
	for py in size.y / PATCH:
		for px in size.x / PATCH:
			var changed := false
			var data := PackedByteArray()
			for y in range(py * PATCH, (py + 1) * PATCH):
				for x in range(px * PATCH, (px + 1) * PATCH):
					var i := y * size.x + x
					var c: Color = texel.call(area.position.x + x, area.position.y + y)
					changed = changed or codes[i] != c.r8 * 256 + c.g8 or still[i] == 1
					data.append_array([codes[i] >> 8, codes[i] & 255, c.b8, 255 * (1 - still[i])])
			if changed:
				patches[area.position / PATCH + Vector2i(px, py)] = data
	return patches


func _ground(x: float, z: float) -> float:
	var p := ((Vector2(x, z) + Geo.ORIGIN) / Geo.PIXEL - Vector2.ONE * 0.5).clamp(Vector2.ZERO, Vector2(SIZE) - Vector2.ONE * 1.01)
	var i := int(p.y) * SIZE.x + int(p.x)
	var f := p - p.floor()
	return lerpf(lerpf(codes[i], codes[i + 1], f.x), lerpf(codes[i + SIZE.x], codes[i + SIZE.x + 1], f.x), f.y) / 16.0 - 16.0
