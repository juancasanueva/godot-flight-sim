extends SceneTree
## Compile the Bay's buildings into packs for each streaming cell.
## usage: godot --headless --path . -s scenery/sf/city/bake.gd -- <tile directory>

const Geo := preload("res://scenery/sf/geo.gd")
const Survey := preload("res://scenery/sf/city/survey.gd")
const Reserves := preload("res://scenery/sf/landmarks/reserves.gd")
const Airfields := preload("res://scenery/airport/airfield_ground.gd")
const Relief := preload("res://scenery/bay.gd").ReliefSampler
const City := preload("res://scenery/sf/city/city.gd")

var dir: String
var grid := Geo.TILES.size * 4
var relief := Relief.new()
var fields := Airfields.new()
var tiles: Array[Array] = []


func _initialize() -> void:
	if OS.get_cmdline_user_args().size() != 1:
		printerr("Expected -- <tile directory>")
		quit(2)
		return
	dir = OS.get_cmdline_user_args()[0]
	tiles.resize(grid.x * grid.y)
	var job := WorkerThreadPool.add_group_task(_compile, tiles.size(), 8)
	WorkerThreadPool.wait_for_group_task_completion(job)
	var cells := {}
	var count := 0
	var corners := 0
	for i in tiles.size():
		if tiles[i].is_empty():
			quit(1)
			return
		for q in 4:
			var records: Array = tiles[i][q]
			if records[0].is_empty() and records[1].is_empty():
				continue
			cells[Vector2i(i % grid.x, i / grid.x) * 2 + Vector2i(q % 2, q / 2)] = records
			corners += records[0].size() + records[1].size()
	count = _index(cells)
	print(count, " buildings, ", corners, " points in ", cells.size(), " cells")
	var error := OK
	for half in 2:
		var pack := Resource.new()
		var part := {}
		for cell: Vector2i in cells:
			if int(cell.y >= City.SPLIT) == half:
				part[cell] = cells[cell]
		pack.set_meta("cells", part)
		error |= ResourceSaver.save(pack, City.PACKS[half], ResourceSaver.FLAG_COMPRESS)
	quit(error)


func _compile(i: int) -> void:
	var index := Vector2i(i % grid.x, i / grid.x)
	var cell := Survey.new([], Reserves.plots())
	cell.ground = relief.height_at
	var zones: Array = fields.zones + fields._maintenance
	if cell.compile(index, dir, zones):
		tiles[i] = cell.quarters()
	else:
		printerr("Invalid tile: ", Geo.TILES.position * 4 + index)


# Offsets by 60 m square, then the buildings touching it. An address holds
# the record's place, the neighbouring cell that owns it, and which list.
func _index(cells: Dictionary) -> int:
	var bins := {}
	var count := 0
	for cell: Vector2i in cells:
		for sky in 2:
			var shapes: PackedVector3Array = cells[cell][sky]
			var i := 0
			while i < shapes.size():
				var corners := int(shapes[i].x)
				var box := Rect2(shapes[i + 2].x, shapes[i + 2].y, 0, 0)
				for k in corners:
					box = box.expand(Vector2(shapes[i + 2 + k].x, shapes[i + 2 + k].y))
				var from := Vector2i((box.position / City.BIN).floor())
				var to := Vector2i((box.end / City.BIN).floor())
				for y in range(maxi(from.y, -City.BINS), mini(to.y, 2 * City.BINS - 1) + 1):
					for x in range(maxi(from.x, -City.BINS), mini(to.x, 2 * City.BINS - 1) + 1):
						var step := Vector2i((Vector2(x, y) / City.BINS).floor())
						var home := cell + step
						if not Geo.CELLS.has_point(home):
							continue
						var bin := Vector2i(x, y) - step * City.BINS
						var address := i * 9 + (1 - step.y) * 3 + 1 - step.x
						var list: Array = bins.get_or_add(home, [])
						if list.is_empty():
							list.resize(City.BINS * City.BINS)
						var at := bin.y * City.BINS + bin.x
						if list[at] == null:
							list[at] = PackedInt32Array()
						list[at].append(~address if sky else address)
				i += corners + 2
				count += 1
	for home: Vector2i in bins:
		var flat := PackedInt32Array()
		flat.resize(City.BINS * City.BINS + 1)
		for i in City.BINS * City.BINS:
			flat[i] = flat.size()
			if bins[home][i] != null:
				flat.append_array(bins[home][i])
		flat[City.BINS * City.BINS] = flat.size()
		if not cells.has(home):
			cells[home] = [PackedVector3Array(), PackedVector3Array()]
		cells[home].append(flat)
	for cell: Vector2i in cells:
		if cells[cell].size() < 3:
			cells[cell].append(PackedInt32Array())
	return count
