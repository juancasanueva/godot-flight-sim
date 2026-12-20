extends SceneTree
## Compile a fixed survey, giving near cells compact paths and the skyline a
## permanent mesh. No downloading, imports or scene work happens on workers.

const Survey := preload("res://scenery/nyc/terrain/survey.gd")
const Heights := preload("res://scenery/nyc/terrain/heights.gd")
const Geo := Heights.Geo
const Sites := preload("res://scenery/nyc/airports/sites.gd")
const OUTPUT := "res://scenery/nyc/terrain/"
const GRID := Geo.TILES.size * 4

var dir: String
var dem := {}
var cells: Array[Survey] = []
var zones := Heights.Airfields.new(Sites.fields()).zones
var heights: Heights


func _initialize() -> void:
	if OS.get_cmdline_user_args().size() != 1:
		printerr("Expected -- <tile directory>")
		quit(2)
		return
	dir = OS.get_cmdline_user_args()[0]
	for y in Geo.TILES.size.y:
		for x in Geo.TILES.size.x:
			var key := Geo.TILES.position + Vector2i(x, y)
			var image := Image.load_from_file(dir.path_join("%d-%d.png" % [key.x, key.y]))
			if not image or image.get_size() != Vector2i(256, 256):
				quit(1)
				return
			dem[Vector2i(x, y)] = image

	cells.resize(GRID.x * GRID.y)
	var job := WorkerThreadPool.add_group_task(_compile, cells.size(), 6)
	WorkerThreadPool.wait_for_group_task_completion(job)
	var elevation := Image.create_empty(Heights.SIZE.x, Heights.SIZE.y, false, Image.FORMAT_RGBA8)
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
	heights = Heights.new(elevation.get_data(), Sites.fields())
	job = WorkerThreadPool.add_group_task(_extrude, cells.size(), 6)
	WorkerThreadPool.wait_for_group_task_completion(job)
	var meshes := {}
	for cell in cells:
		if not cell.tile.arrays.is_empty():
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, cell.tile.arrays)
			meshes[cell.tile.cell] = mesh
	print("Skyline in ", meshes.size(), " tiles")
	var blocks := Resource.new()
	blocks.set_meta("cells", data)
	blocks.set_meta("terrain", elevation.get_data())
	var towers := Resource.new()
	towers.set_meta("meshes", meshes)
	var error := ResourceSaver.save(blocks, OUTPUT + "blocks.res", ResourceSaver.FLAG_COMPRESS)
	error |= ResourceSaver.save(towers, OUTPUT + "towers.res", ResourceSaver.FLAG_COMPRESS)
	quit(error)


func _compile(i: int) -> void:
	var cell := Survey.new()
	var index := Vector2i(i % GRID.x, i / GRID.x)
	if not cell.compile(index, dir, zones):
		printerr("Invalid tile: ", Geo.TILES.position * 4 + index)
		return
	cell.terrain(dem[index / 4])
	cells[i] = cell


func _extrude(i: int) -> void:
	var cell := cells[i]
	if not cell.towers.is_empty():
		cell.tile.build_tile([cell.towers, PackedVector2Array()], heights)
