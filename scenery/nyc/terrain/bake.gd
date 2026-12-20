extends SceneTree
## Compile a fixed survey, giving near cells compact paths and the skyline a
## permanent mesh. No downloading, imports or scene work happens on workers.

const Survey := preload("res://scenery/nyc/terrain/survey.gd")
const Heights := preload("res://scenery/nyc/terrain/heights.gd")
const Geo := Heights.Geo
const Sites := preload("res://scenery/nyc/airports/sites.gd")
var output := "res://scenery/nyc/terrain/"
var geo: GDScript = Geo
var fields := Sites.fields()
var grid: Vector2i

var dir: String
var dem := {}
var cells: Array[Survey] = []
var zones: Array
var heights: Heights


func _initialize() -> void:
	if OS.get_cmdline_user_args().size() != 1:
		printerr("Expected -- <tile directory>")
		quit(2)
		return
	dir = OS.get_cmdline_user_args()[0]
	grid = geo.TILES.size * 4
	zones = Heights.Airfields.new(fields).zones
	_prepare()
	for y in geo.TILES.size.y:
		for x in geo.TILES.size.x:
			var key: Vector2i = geo.TILES.position + Vector2i(x, y)
			var image := Image.load_from_file(dir.path_join("%d-%d.png" % [key.x, key.y]))
			if not image or image.get_size() != Vector2i(256, 256):
				quit(1)
				return
			dem[Vector2i(x, y)] = image

	cells.resize(grid.x * grid.y)
	var job := WorkerThreadPool.add_group_task(_compile, cells.size(), 6)
	WorkerThreadPool.wait_for_group_task_completion(job)
	var elevation := Image.create_empty(grid.x * 64, grid.y * 64, false, Image.FORMAT_RGBA8)
	var count := 0
	var data := {}
	for cell in cells:
		if not cell:
			quit(1)
			return
		elevation.blit_rect(cell.relief, Rect2i(0,0,64,64), cell.tile.cell * 64)
		data[cell.tile.cell] = cell.records
		count += cell.count
	print(count, " building parts in ", data.size(), " tiles")
	_grade(elevation)
	heights = Heights.new(elevation.get_data(), fields, geo)
	job = WorkerThreadPool.add_group_task(_extrude, cells.size(), 6)
	WorkerThreadPool.wait_for_group_task_completion(job)
	var meshes := {}
	for cell in cells:
		if not cell.tile.arrays.is_empty():
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, cell.tile.arrays)
			meshes[cell.tile.cell] = mesh
	print("Skyline in ", meshes.size(), " tiles")
	var error := _store(data, elevation)
	var towers := Resource.new()
	towers.set_meta("meshes", meshes)
	error |= ResourceSaver.save(towers, output + "towers.res", ResourceSaver.FLAG_COMPRESS)
	quit(error)


func _prepare() -> void:
	pass


func _grade(_elevation: Image) -> void:
	pass


func _store(data: Dictionary, elevation: Image) -> int:
	var blocks := Resource.new()
	blocks.set_meta("cells", data)
	blocks.set_meta("terrain", elevation.get_data())
	return ResourceSaver.save(blocks, output + "blocks.res", ResourceSaver.FLAG_COMPRESS)


func _survey() -> Survey:
	return Survey.new()


func _compile(i: int) -> void:
	var cell := _survey()
	var index := Vector2i(i % grid.x, i / grid.x)
	if not cell.compile(index, dir, zones):
		printerr("Invalid tile: ", geo.TILES.position * 4 + index)
		return
	cell.terrain(dem[index / 4])
	cells[i] = cell


func _extrude(i: int) -> void:
	var cell := cells[i]
	if not cell.towers.is_empty():
		cell.tile.build_tile([cell.towers, PackedVector2Array()], heights)
