extends "res://scenery/nyc/terrain/bake.gd"
## Keep the gameplay water plane at zero, even on an inland river.

const Paris := preload("res://scenery/paris/geo.gd")
const Airports := preload("res://scenery/paris/airports/sites.gd")
const Reserves := preload("res://scenery/paris/landmarks/reserves.gd")
const Courts := preload("res://scenery/paris/terrain/survey.gd")
const Banks := preload("res://scenery/paris/terrain/banks.gd")
const River := preload("res://scenery/paris/terrain/river.gd")

var _outlines: Array[PackedVector2Array] = []
var _river: River
var _banks: Array[Banks] = []


func _init() -> void:
	geo = Paris
	fields = Airports.fields()
	output = "res://scenery/paris/terrain/"


func _prepare() -> void:
	zones.append_array(Airports.approach_zones())
	for site: Array in Reserves.OUTLINES.data.values():
		var center := Paris.project(site[0], site[1])
		var ring := PackedVector2Array()
		for i in range(2, site.size(), 2):
			ring.append(center + Vector2(site[i], site[i + 1]))
		_outlines.append(Geometry2D.offset_polygon(ring, 3.0)[0])


func _survey() -> Survey:
	var cutouts := [Reserves.NOTRE_DAME_FRONT, Reserves.SACRE_COEUR_BELFRY]
	var cell := Courts.new(Paris, Reserves.SITES + cutouts, Reserves.BRIDGES)
	cell.outlines = _outlines
	# Fountains and hilltop ponds are not connected to the Seine. Cutting
	# them to river level would excavate Montmartre and the Louvre courtyard.
	cell.rivers_only = true
	return cell


func _grade(elevation: Image) -> void:
	var size := elevation.get_size()
	# Shift inland levels to the river datum, tapering to the unmodified
	# Terrarium datum over the last kilometre before the streaming boundary.
	for y in size.y:
		for x in size.x:
			var c := elevation.get_pixel(x, y)
			var h := c.r8 * 256 + c.g8
			if h < 256:
				continue
			var edge := mini(mini(x, y), mini(size.x - x - 1, size.y - y - 1))
			h = maxi(296, h - roundi(28 * 16 * smoothstep(0, 40, edge)))
			elevation.set_pixel(x, y, Color8(h >> 8, h & 255, 0, c.a8))
	# A pair of distance sweeps limits the slope away from each water
	# sample across tile boundaries. Keep the quays at most 4 m high.
	for direction in [1, -1]:
		for j in size.y:
			var y := j if direction == 1 else size.y - 1 - j
			for i in size.x:
				var x := i if direction == 1 else size.x - 1 - i
				var c := elevation.get_pixel(x, y)
				var h := c.r8 * 256 + c.g8
				if h <= 320:
					continue
				var a := elevation.get_pixel(x - direction if i else x, y)
				var b := elevation.get_pixel(x, y - direction if j else y)
				var cap := maxi(320, mini(a.r8 * 256 + a.g8, b.r8 * 256 + b.g8) + 80)
				if cap < h:
					elevation.set_pixel(x, y, Color8(cap >> 8, cap & 255, 0, c.a8))
	Airports.grade_approaches(elevation)
	var fields := {}
	for cell: Courts in cells:
		if not cell.banks.is_empty():
			fields[cell.tile.cell] = cell.banks
	_river = River.new(fields)
	_raise_banks(elevation)


# The ground is cut along the exact shoreline when it is drawn. Continue the
# level of the quays under the water's edge so the cut is a clean step.
func _raise_banks(elevation: Image) -> void:
	var size := elevation.get_size()
	var pitch := Paris.WIDTH / 256.0
	for step in 2:
		var source := elevation.duplicate() as Image
		for y in range(3, size.y - 3):
			for x in range(3, size.x - 3):
				if source.get_pixel(x, y).r8 > 0:
					continue
				var at := Paris.BOUNDS.position + (Vector2(x, y) + Vector2.ONE * 0.5) * pitch
				if _river.depth(at) >= River.REACH - 1.0:
					continue
				var total := 0
				var count := 0
				for j in range(-1, 2):
					for i in range(-1, 2):
						var c := source.get_pixel(x + i, y + j)
						if c.r8 > 0:
							total += c.r8 * 256 + c.g8
							count += 1
				if count > 0:
					var h := roundi(float(total) / count)
					elevation.set_pixel(x, y, Color8(h >> 8, h & 255, 0, source.get_pixel(x, y).a8))


func _shore(i: int) -> void:
	var banks := Banks.new()
	var cell := cells[i] as Courts
	banks.build(cell, heights, _river.depth)
	_banks[i] = banks


func _save_river() -> int:
	_banks.resize(cells.size())
	var job := WorkerThreadPool.add_group_task(_shore, cells.size(), 6)
	WorkerThreadPool.wait_for_group_task_completion(job)
	var walls := {}
	var lakes := {}
	var berths := PackedVector4Array()
	for i in cells.size():
		var key: Vector2i = cells[i].tile.cell
		if not _banks[i].walls.is_empty():
			walls[key] = _banks[i].walls
		if not _banks[i].lakes.is_empty():
			lakes[key] = _banks[i].lakes
		berths.append_array(_banks[i].berths)
	print(walls.size(), " districts with banks, ", lakes.size(), " with lakes, ", berths.size(), " berths")
	var pack := Resource.new()
	pack.set_meta("fields", _river._fields)
	pack.set_meta("walls", walls)
	pack.set_meta("lakes", lakes)
	pack.set_meta("berths", berths)
	return ResourceSaver.save(pack, output + "river.res", ResourceSaver.FLAG_COMPRESS)


func _store(data: Dictionary, elevation: Image) -> int:
	var error := _save_river()
	# Two district packs stay below the individual file limit.
	var south := Resource.new()
	var cells_south := {}
	for key in data.keys():
		if key.y >= grid.y / 2:
			cells_south[key] = data[key]
			data.erase(key)
	south.set_meta("cells", cells_south)
	return error | super(data, elevation) | ResourceSaver.save(south, output + "south.res", ResourceSaver.FLAG_COMPRESS)
