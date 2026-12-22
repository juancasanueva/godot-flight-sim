extends "res://scenery/nyc/terrain/bake.gd"
## Compile the New York survey: buildings and their finishes, the permanent
## skyline, and the harbour's edge.

const NewYork := preload("res://scenery/nyc/city/survey.gd")
const NewYorkBlock := preload("res://scenery/nyc/city/block.gd")

const River := preload("res://scenery/paris/terrain/river.gd")
const Shore := preload("res://scenery/nyc/city/shore.gd")
const Rails := preload("res://scenery/nyc/city/rails.gd")

var _skipped := 0
var _harbor: River
var _shores: Array[Shore] = []


func _compile(i: int) -> void:
	var cell := NewYork.new()
	var index := Vector2i(i % grid.x, i / grid.x)
	cell.dem = dem[index / 4]
	if not cell.compile(index, dir, zones):
		printerr("Invalid tile: ", geo.TILES.position * 4 + index)
		return
	cell.terrain(dem[index / 4])
	cells[i] = cell


func _extrude(i: int) -> void:
	var cell := cells[i]
	if cell.towers.is_empty():
		return
	var block := NewYorkBlock.new(cell.tile.cell, geo)
	block.build_tile([cell.towers, PackedVector2Array()], heights)
	cell.tile = block
	_skipped += block.skipped


# The ground is cut along the exact shoreline when it is drawn. Carry the
# level of the waterfront out under the edge, and under every pier, so the
# cut is a clean step. Beaches slope through the waterline instead.
func _grade(elevation: Image) -> void:
	var fields := {}
	for cell: NewYork in cells:
		if not cell.banks.is_empty():
			fields[cell.tile.cell] = cell.banks
	_harbor = River.new(fields, geo)
	var size := elevation.get_size()
	var pitch: float = geo.WIDTH / 256.0
	var first: Vector2 = geo.BOUNDS.position
	for step in 3:
		var source := elevation.duplicate() as Image
		for y in size.y:
			for x in size.x:
				var c := source.get_pixel(x, y)
				if step > 0 and c.r8 > 0:
					continue
				var at := first + (Vector2(x, y) + Vector2.ONE * 0.5) * pitch
				var depth := _harbor.depth(at)
				if absf(depth) >= River.REACH - 1.0:
					continue
				var h := c.r8 * 256 + c.g8
				if step == 0:
					if Shore.exposed(at):
						h = mini(maxi(h, 296), roundi((clampf(0.5 - depth * 0.1, -4.0, 6.0) + 16.0) * 16.0))
						elevation.set_pixel(x, y, Color8(h >> 8, h & 255, 0, c.a8))
					continue
				if Shore.exposed(at):
					continue
				var total := 0
				var count := 0
				for j in range(maxi(0, y - 1), mini(size.y, y + 2)):
					for i in range(maxi(0, x - 1), mini(size.x, x + 2)):
						var near := source.get_pixel(i, j)
						if near.r8 > 0:
							total += near.r8 * 256 + near.g8
							count += 1
				if count > 0 or step == 2:
					h = clampi(roundi(float(total) / count) if count > 0 else 296, 296, 336)
					elevation.set_pixel(x, y, Color8(h >> 8, h & 255, 0, c.a8))


func _shore(i: int) -> void:
	var shore := Shore.new()
	shore.build(cells[i] as NewYork, heights, _harbor.depth)
	_shores[i] = shore


func _save_shore() -> int:
	_shores.resize(cells.size())
	var job := WorkerThreadPool.add_group_task(_shore, cells.size(), 6)
	WorkerThreadPool.wait_for_group_task_completion(job)
	var walls := {}
	var lakes := {}
	for i in cells.size():
		var key: Vector2i = cells[i].tile.cell
		if not _shores[i].walls.is_empty():
			walls[key] = _shores[i].walls
		if not _shores[i].lakes.is_empty():
			lakes[key] = _shores[i].lakes
	print(walls.size(), " districts with a waterfront, ", lakes.size(), " with lakes")
	var pack := Resource.new()
	pack.set_meta("fields", _harbor._fields)
	pack.set_meta("walls", walls)
	pack.set_meta("lakes", lakes)
	return ResourceSaver.save(pack, output + "shore.res", ResourceSaver.FLAG_COMPRESS)


func _save_rails() -> int:
	var pieces: Array[PackedVector2Array] = []
	for cell in cells:
		pieces.append_array(Rails.gather(cell))
	var lines := Rails.outside_bridges(Rails.join(pieces))
	var spans := preload("res://models/nyc/landmarks.glb").instantiate()
	var profile: Array = spans.get_node("Williamsburg").get_meta("extras").profile
	spans.free()
	var kit := preload("res://models/nyc/boroughs.glb").instantiate()
	var ramps: Array = kit.get_node("HellGate").get_meta("extras").ramps
	kit.free()
	var site: Vector2 = geo.project(Rails.Reserves.SITES.HellGate[0], Rails.Reserves.SITES.HellGate[1])
	var base := 0.0 if _harbor.afloat(site) else heights.sample(site.x, site.y)
	var crossings: Array[Callable] = [
		Rails.williamsburg.bind(profile, preload("res://scenery/nyc/landmarks/landmarks.gd")._deck),
		Rails.hell_gate.bind(ramps, base)]
	var laid := Rails.lay(lines, heights.sample, crossings)
	var pack := Resource.new()
	var metres := 0.0
	for line in laid.lines:
		metres += (line.size() - 1) * Rails.STATION
	print(laid.lines.size(), " elevated tracks, ", roundi(metres / 1000.0), " km")
	for part: String in laid:
		pack.set_meta(part, laid[part])
	return ResourceSaver.save(pack, output + "rails.res", ResourceSaver.FLAG_COMPRESS)


func _store(data: Dictionary, elevation: Image) -> int:
	print(_skipped, " towers without walls")
	var error := _save_shore() | _save_rails()
	# Two district packs stay below the individual file limit.
	var south := Resource.new()
	var lower := {}
	for key in data.keys():
		if key.y >= grid.y / 2:
			lower[key] = data[key]
			data.erase(key)
	south.set_meta("cells", lower)
	return error | super(data, elevation) | ResourceSaver.save(south, output + "south.res", ResourceSaver.FLAG_COMPRESS)
