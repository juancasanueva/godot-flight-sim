extends Node3D
## San Francisco Bay in meters: east +X, south +Z, Golden Gate midpoint at zero.

const Region := preload("res://scenery/region/region.gd")
const City := preload("res://scenery/sf/city/city.gd")
const Stream := preload("res://scenery/world/stream.gd")
var stream: Stream
const PIXEL := 30.19036
const SPAN := 1280.0 * PIXEL
const GATE_UV := Vector2(0.293824, 0.508361092)
const ORIGIN := GATE_UV * SPAN
const Airfields := preload("res://scenery/airport/airfield_ground.gd")
const GATE := preload("res://scenery/relief/gate.png")
const Tiles := preload("res://scenery/relief/tiles.gd")
const FINE_START := Vector2(Tiles.FINE.position) * (SPAN / 40.0)
const FINE_SIZE := Vector2(Tiles.FINE.size) * (SPAN / 40.0)
const FEATHER := 150.0
const BAY := preload("res://scenery/bay.jpg")
const CITY := preload("res://scenery/city.jpg")

var _detail := preload("res://scenery/terrain/detail.gd").new()
var _pages := preload("res://scenery/terrain/pages.gd").new()
var _region: Region
var _elapsed := 0.0
var _quality := 1
var distance_scale := 1.0
var _static_ranges: Dictionary[GeometryInstance3D, float] = {}
var _aircraft := Vector3.ONE * 100000.0
var _aircraft_scale := 1.0
var furniture: Node3D
signal road_focus(aircraft: Vector3, scale: float)
var street: ShaderMaterial = preload("res://scenery/relief/road_surface.gd").new()
var _traffic: Array[ShaderMaterial] = []
var freeway_materials: Array[ShaderMaterial] = []
var facades: ShaderMaterial
var city: City
var landmarks: Node3D
var ground := ShaderMaterial.new()
var peninsula := ShaderMaterial.new()
var _tiles := Tiles.new()
var _extensions: Array[MeshInstance3D] = []
static var _relief := ReliefSampler.new()
# Shared by the map, shoreline and terrain. Keep the original photo UVs;
# only the peninsula mesh needs the additional approach rows.
static var RELIEF := ImageTexture.create_from_image(_relief._heights)
static var SOUTH := ImageTexture.create_from_image(_relief._south.get_region(Rect2i(0, 0, 1280, 512)))


# Shared read-only CPU data. A worker calling a method on the Bay node itself
# would lock the node against destruction during a reload or replay cut.
class ReliefSampler:
	var _south := preload("res://scenery/airport/south.png").get_image()
	var _heights := preload("res://scenery/relief.png").get_image()
	var _fine: Image = GATE.get_image()


	func _init() -> void:
		Airfields.new().grade(_heights, _south)


	func _sample(x: int, y: int, source: Image) -> float:
		var c := source.get_pixel(x, y)
		return (c.r * 256.0 + c.g) * (255.0 / 16.0) - 16.0


	func height_at(x: float, z: float) -> float:
		var map := Vector2(x,z) + ORIGIN
		return sample_region(map, map / PIXEL - Vector2.ONE * .5)


	func sample_region(map: Vector2, pixel: Vector2) -> float:
		var p := pixel.clamp(Vector2.ZERO, Vector2(1279, 1791))
		if pixel.y > 1791 and Airfields.extension(map - ORIGIN):
			p.y = pixel.y
		if p.y >= 1281:
			return maxf(0, _bilinear(_south, p - Vector2(0,1280)))
		if p.y >= 1279:
			var seam := _bilinear(_heights, Vector2(p.x,1279))
			return maxf(0,lerpf(seam,_bilinear(_south,Vector2(p.x,1)),maxf(0,p.y-1280)))
		# Match the shader's texel centres and blend before clipping to sea level.
		var local := map - FINE_START
		var edge := local.min(FINE_SIZE - local)
		var weight := smoothstep(0.0, FEATHER, minf(edge.x, edge.y))
		var height := 0.0
		if weight < 1:
			height = _bilinear(_heights, p)
		if weight > 0:
			var q := local / (PIXEL / 8.0) - Vector2(0.5, 0.5)
			q = q.clamp(Vector2.ZERO, Vector2(_fine.get_size()) - Vector2.ONE)
			height = lerpf(height, _bilinear(_fine, q), weight)
		return maxf(0.0, height)


	func _bilinear(source: Image, p: Vector2) -> float:
		var i := floori(p.x)
		var j := floori(p.y)
		var east := mini(i + 1, source.get_width() - 1)
		var south := mini(j + 1, source.get_height() - 1)
		var a := lerpf(_sample(i, j, source), _sample(east, j, source), p.x - i)
		var b := lerpf(_sample(i, south, source), _sample(east, south, source), p.x - i)
		return lerpf(a, b, p.y - j)


func _ready() -> void:
	_landscape()
	_peninsula()
	_city()
	_region = Region.new(self)
	add_child(_region)
	if stream:
		stream.trees = _region.trees
	for material in [ground, peninsula]:
		material.set_shader_parameter("regional_streets", preload("res://scenery/region/glow.png"))
	for airport in [false, true]:
		preload("res://scenery/terrain/freeways.gd").new().build(self, airport)
	for cars in find_children("FreewayTraffic", "MultiMeshInstance3D", true, false):
		_traffic.append(cars.material_override)


func set_traffic_time(seconds: float) -> void:
	_elapsed = seconds
	for paint in _traffic:
		paint.set_shader_parameter("elapsed", seconds)


func set_street_weather(wetness: float, night: float) -> void:
	ground.set_shader_parameter("wetness", wetness)
	peninsula.set_shader_parameter("night", night)
	var haze = ground.get_shader_parameter("distance_haze")
	var hour = facades.get_shader_parameter("hour") if facades else null
	if _region:
		_region.sync(_elapsed, wetness, night, 12.0 if hour == null else hour, haze)
	if landmarks:
		landmarks.follow(facades, _elapsed)
	if stream:
		stream.sync_streets(_elapsed, wetness, night)
	street.set_shader_parameter("wetness", wetness)
	street.set_shader_parameter("night", night)
	for surface in freeway_materials:
		surface.set_shader_parameter("wetness", wetness)
		surface.set_shader_parameter("night", night)
	for paint in _traffic:
		paint.set_shader_parameter("night", night)


func set_quality(index: int) -> void:
	_quality = clampi(index, 0, 2)
	_aircraft_scale = [0.6, 1.0, 1.3][_quality]
	for material in [ground, peninsula]:
		material.set_shader_parameter("aircraft_scale", _aircraft_scale)
	road_focus.emit(_aircraft, _aircraft_scale)


# Only register permanent scenery, not individual streamed tiles. Keep the
# original endpoint so selecting another preset never compounds the scale.
func register_scenery(node: GeometryInstance3D) -> void:
	_static_ranges[node] = node.visibility_range_end
	node.visibility_range_end *= distance_scale


func set_draw_distance(scale: float) -> void:
	if distance_scale == scale:
		return
	distance_scale = scale
	for node in _static_ranges:
		if is_instance_valid(node):
			node.visibility_range_end = _static_ranges[node] * scale


func set_world_mode(mode: int) -> void:
	if stream and (mode == 0 or stream.source.online != (mode == 2)):
		stream.free()
		stream = null
		for patch in _extensions:
			patch.visible = true
	if mode != 0 and not stream:
		stream = Stream.new(Vector2.ONE * PIXEL * .5 - ORIGIN, PIXEL * 256, _regional_height, mode == 2)
		if _region:
			stream.trees = _region.trees
		add_child(stream)


func set_aircraft_focus(world_position: Vector3) -> void:
	_aircraft = world_position
	for material in [ground, peninsula]:
		material.set_shader_parameter("aircraft_focus", _aircraft)
	road_focus.emit(_aircraft, _aircraft_scale)


func height_at(x: float, z: float) -> float:
	var map := Vector2(x,z) + ORIGIN
	var p := map / PIXEL - Vector2.ONE * .5
	if p.y >= 1791 and Airfields.extension(Vector2(x, z)):
		if not stream or not stream.has_terrain(Vector3(x, 0, z)):
			return _relief.sample_region(map, p)
	if stream:
		if p.x < 0 or p.y < 0 or p.x >= 1280 or p.y >= 1792:
			return stream.height_at(x,z)
	elif p.x < 0 or p.y < 0 or p.x >= 1279 or p.y >= 1791:
		return 0.0
	return _relief.sample_region(map, p)


func _regional_height(x: float, z: float) -> float:
	return _relief.height_at(x, z)


func _landscape() -> void:
	var material := ground
	material.shader = preload("res://scenery/ground.gdshader")
	material.set_shader_parameter("relief", RELIEF)
	material.set_shader_parameter("gate", GATE)
	material.set_shader_parameter("fine_start", FINE_START)
	material.set_shader_parameter("fine_size", FINE_SIZE)
	material.set_shader_parameter("feather", FEATHER)
	material.set_shader_parameter("bay", BAY)
	material.set_shader_parameter("streets", preload("res://scenery/lights/streets.png"))
	material.set_shader_parameter("city", CITY)
	material.set_shader_parameter("gate_uv", GATE_UV)
	material.set_shader_parameter("span", SPAN)

	_tiles.build(self, material)
	_detail.apply(self, material)


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera:
		if stream:
			var focus := camera.global_position if _aircraft.y == 100000.0 else _aircraft
			stream.update(camera.global_position, focus, _quality, distance_scale)
			for patch in _extensions:
				patch.visible = not stream.has_terrain(patch.position)
			stream.sync_lighting(ground, facades)
		_tiles.update(camera.global_position, _aircraft, _aircraft_scale)
		_detail.update(camera.global_position, _quality, distance_scale)
		_pages.update(camera.global_position, _quality, distance_scale)
		_region.update(camera.global_position, _quality, _relief.height_at, distance_scale)
		furniture.update(self, camera.global_position, _quality, distance_scale)


func _city() -> void:
	furniture = preload("res://scenery/buildings/districts/corners.gd").new()
	city = City.new()
	city.install(self)
	facades = city.facades
	for key in ["bay", "gate_uv", "span"]:
		facades.set_shader_parameter(key, ground.get_shader_parameter(key))
	preload("res://scenery/buildings/districts/blocks.gd").new().install(self)
	landmarks = preload("res://scenery/sf/landmarks/landmarks.gd").new()
	add_child(landmarks)
	landmarks.setup(self)


func _scatter(mesh: Mesh, poses: Array[Transform3D], colors: PackedColorArray, limit: float) -> MultiMeshInstance3D:
	if poses.is_empty():
		return null

	var block := MultiMesh.new()
	block.transform_format = MultiMesh.TRANSFORM_3D
	block.use_colors = true
	block.mesh = mesh
	block.instance_count = poses.size()
	for i in poses.size():
		block.set_instance_transform(i, poses[i])
		block.set_instance_color(i, colors[i])
	var batch := MultiMeshInstance3D.new()
	batch.multimesh = block
	batch.visibility_range_end = limit
	add_child(batch)
	return batch


func _peninsula() -> void:
	var material := peninsula
	material.shader = preload("res://scenery/airport/south.gdshader")
	_pages.setup(self, material)
	material.set_shader_parameter("south", ImageTexture.create_from_image(_relief._south))
	material.set_shader_parameter("north", RELIEF)
	material.set_shader_parameter("wide", preload("res://scenery/airport/peninsula.jpg"))
	material.set_shader_parameter("detail", preload("res://scenery/airport/sfo.jpg"))
	material.set_shader_parameter("micro", preload("res://scenery/terrain/micro.png"))
	var patch := PlaneMesh.new()
	patch.size = Vector2.ONE * (128*PIXEL)
	patch.subdivide_depth = 127
	patch.subdivide_width = 127
	patch.material = material
	for j in 4:
		for i in 10:
			var tile := MeshInstance3D.new()
			var center := (Vector2(i,j+10)*128 + Vector2.ONE*64.5)*PIXEL - ORIGIN
			tile.position = Vector3(center.x,0,center.y)
			tile.mesh = patch
			tile.custom_aabb = AABB(Vector3(-1933,-16,-1933), Vector3(3866,900,3866))
			tile.visibility_range_end = 21000
			register_scenery(tile)
			add_child(tile)
	for area: Rect2i in Airfields.EXTENSIONS:
		var extension := PlaneMesh.new()
		extension.size = Vector2(area.size) * PIXEL
		extension.subdivide_width = area.size.x - 1
		extension.subdivide_depth = area.size.y - 1
		extension.material = material
		var tile := MeshInstance3D.new()
		var center := Vector2(area.get_center()) * PIXEL + Airfields.FIRST
		tile.position = Vector3(center.x, 0, center.y)
		tile.mesh = extension
		tile.extra_cull_margin = 64
		tile.visibility_range_end = 21000
		register_scenery(tile)
		_extensions.append(tile)
		add_child(tile)
