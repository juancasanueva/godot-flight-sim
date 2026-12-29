extends "res://scenery/bay.gd"
## Entire relief and distant skyline are available synchronously. Lower blocks,
## street furniture and tree batches follow the camera, even in Offline mode.

const Geo := preload("res://scenery/nyc/geo.gd")
const Heights := preload("res://scenery/nyc/terrain/heights.gd")
const Block := preload("res://scenery/nyc/terrain/block.gd")
const Trees := preload("res://scenery/region/trees.gd")

var fields: Array = []
var map_texture: Texture2D
var _geo: GDScript
var _pack: String
var _core: String
var _inset: Rect2i
var _bounds: Rect2
var _side: float
var elevation: Texture2D
var _heights: Heights
var _trees := Trees.new()
var _survey: Dictionary
var _wanted := {}
var _resident := {}
var _queue: Array[Vector2i] = []
var _view := Vector3.INF
var _radius := 0.0
var _task := -1
var _job: Block
var _night := 0.0
var _relief_margin := 250.0


func _init(geo: GDScript = Geo, pack := "res://scenery/nyc/terrain/",
		core := "manhattan.jpg", inset := Rect2i(40, 24, 24, 32)) -> void:
	_geo = geo
	_bounds = geo.BOUNDS
	_side = geo.WIDTH / 4.0
	_pack = pack
	_core = core
	_inset = inset
	map_texture = load(pack + "map.jpg")


func _ready() -> void:
	var _held := Progress.fetch(["blocks.res", "region.jpg", _core, "towers.res"].map(func(part: String) -> String: return _pack + part), .5)
	var data := load(_pack + "blocks.res")
	_survey = data.get_meta("cells")
	_heights = Heights.new(data.get_meta("terrain"), fields, _geo)
	elevation = ImageTexture.create_from_image(_heights.image)
	peninsula = ground
	ground.shader = preload("res://scenery/nyc/terrain/ground.gdshader")
	ground.set_shader_parameter("relief", elevation)
	ground.set_shader_parameter("region", load(_pack + "region.jpg"))
	ground.set_shader_parameter("core_photo", load(_pack + _core))
	ground.set_shader_parameter("core_origin", Vector2(_inset.position))
	ground.set_shader_parameter("core_size", Vector2(_inset.size))
	ground.set_shader_parameter("tile_span", Vector2(_geo.TILES.size * 16))
	ground.set_shader_parameter("micro", preload("res://scenery/terrain/micro.png"))
	ground.set_shader_parameter("origin", _bounds.position)
	ground.set_shader_parameter("span", _bounds.size)
	var mesh := PlaneMesh.new()
	mesh.size = Vector2.ONE * _geo.WIDTH
	mesh.subdivide_width = 255
	mesh.subdivide_depth = 255
	mesh.material = ground
	for y in _geo.TILES.size.y:
		for x in _geo.TILES.size.x:
			var patch := MeshInstance3D.new()
			patch.mesh = mesh
			var center: Vector2 = _bounds.position + (Vector2(x,y) + Vector2.ONE * 0.5) * _geo.WIDTH
			patch.position = Vector3(center.x, 0, center.y)
			patch.extra_cull_margin = _relief_margin
			patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(patch)

	facades = ShaderMaterial.new()
	facades.shader = preload("res://scenery/world/architecture.gdshader")
	facades.set_shader_parameter("avenues", true)
	street = facades
	var skyline: Dictionary = load(_pack + "towers.res").get_meta("meshes")
	for key in skyline:
		var towers := _instance(key, skyline[key])
		towers.name = "Skyline_%d_%d" % [key.x, key.y]
		towers.visibility_range_end = 21000.0
		register_scenery(towers)
	Progress.mark(.7)


func _instance(key: Vector2i, mesh: Mesh) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var p := _bounds.position + Vector2(key) * _side
	node.position = Vector3(p.x, 0, p.y)
	node.mesh = mesh
	node.material_override = facades
	add_child(node)
	return node


func height_at(x: float, z: float) -> float:
	if _bounds.has_point(Vector2(x, z)):
		return _heights.sample(x, z)
	return stream.height_at(x, z) if stream else 0.0


func set_world_mode(mode: int) -> void:
	if stream and (mode == 0 or stream.source.online != (mode == 2)):
		stream.free()
		stream = null
	if mode != 0 and not stream:
		stream = Stream.new(_bounds.position, _geo.WIDTH, _heights.sample, mode == 2, _geo.TILES)
		stream.trees = _trees
		add_child(stream)


func set_street_weather(wetness: float, night: float) -> void:
	super.set_street_weather(wetness, night)
	_night = night
	for entry in _resident.values():
		entry[1].sync(_elapsed, night)


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if not camera:
		return
	var position_m := camera.global_position
	if stream:
		var focus := position_m if _aircraft.y == 100000.0 else _aircraft
		stream.update(position_m, focus, _quality, distance_scale)
		stream.sync_lighting(ground, facades)
	var reach := (2850.0 + 1000.0 * _quality) * distance_scale
	if _radius != reach or position_m.distance_squared_to(_view) > 140.0 * 140.0:
		_plan(position_m, reach)
	if _task != -1:
		if not WorkerThreadPool.is_task_completed(_task):
			return
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
		if _wanted.has(_job.cell):
			_mount(_job)
		_job = null
	if not _queue.is_empty():
		_job = _new_block(_queue.pop_front())
		_task = WorkerThreadPool.add_task(_job.build_tile.bind(_survey[_job.cell], _heights))


func _new_block(key: Vector2i) -> Block:
	return Block.new(key, _geo)


func _exit_tree() -> void:
	if _task != -1:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1


func _plan(camera: Vector3, reach: float) -> void:
	_view = camera
	_radius = reach
	_wanted.clear()
	_queue.clear()
	var p := Vector2(camera.x, camera.z) - _bounds.position
	for cell in _survey:
		var start := Vector2(cell) * _side
		var nearest := p.clamp(start, start + Vector2.ONE * _side)
		var distance := Vector2(p.distance_to(nearest), camera.y).length()
		if distance <= reach:
			_wanted[cell] = distance
			if _resident.has(cell):
				_cell_detail(cell)
			elif not _job or _job.cell != cell:
				_queue.append(cell)
	_queue.sort_custom(func(a, b): return _wanted[a] < _wanted[b])
	for cell in _resident.keys():
		if not _wanted.has(cell):
			_resident[cell][0].free()
			_resident.erase(cell)


func _mount(job: Block) -> void:
	var mesh := ArrayMesh.new()
	if not job.arrays.is_empty():
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, job.arrays)
	var tile := _instance(job.cell, mesh)
	tile.name = "Cell_%d_%d" % [job.cell.x, job.cell.y]
	job.streets.mount(tile, distance_scale)
	job.streets.sync(_elapsed, _night)
	if job.stands:
		var grove := Node3D.new()
		grove.name = "Trees"
		tile.add_child(grove)
		_trees.mount(grove, job.stands)
	_resident[job.cell] = [tile, job.streets]
	_cell_detail(job.cell)


func _cell_detail(cell: Vector2i) -> void:
	var tile: MeshInstance3D = _resident[cell][0]
	var distance: float = _wanted[cell]
	tile.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if distance < 1800 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_resident[cell][1].set_distance_scale(distance_scale)
	_resident[cell][1].set_traffic_distance(distance)
	var grove := tile.get_node_or_null("Trees")
	if grove:
		_trees.detail(grove, distance)


func contact(p: Vector3) -> bool:
	var offset := Vector2(p.x, p.z) - _bounds.position
	var cell := Vector2i((offset / _side).floor())
	if p.y > maxf(650.0, _relief_margin) or not _survey.has(cell):
		return false
	var start := Vector2(cell) * _side
	return Block.contact(_survey[cell], offset - start, p.y, _bounds.position + start, _heights)
