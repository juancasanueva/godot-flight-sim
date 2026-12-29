extends Node3D
## San Francisco Bay in meters: east +X, south +Z, Golden Gate midpoint at zero.

const Progress := preload("res://flight/progress.gd")
const Region := preload("res://scenery/region/region.gd")
const City := preload("res://scenery/sf/city/city.gd")
const Stream := preload("res://scenery/world/stream.gd")
const Frame := preload("res://scenery/sf/geo.gd")
const Shoreline := preload("res://scenery/paris/terrain/river.gd")
var stream: Stream
const PIXEL := 30.19036
const SPAN := 1280.0 * PIXEL
const GATE_UV := Vector2(0.293824, 0.508361092)
const ORIGIN := GATE_UV * SPAN
const Airfields := preload("res://scenery/airport/airfield_ground.gd")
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
var shore: Node3D
var life: Node3D
var ground := ShaderMaterial.new()
var peninsula := ShaderMaterial.new()
var _tiles := Tiles.new()
var _extensions: Array[MeshInstance3D] = []
const LOFTY := 5900.0 # Just above the ceiling of the arcade flight model.
var _south: Array[MeshInstance3D] = []
var _lofty := false
static var _relief := ReliefSampler.new(false)
# Shared by the map and the sea: the bed runs up to the shore. Keep the original
# photo UVs; only the peninsula mesh needs the additional approach rows.
static var RELIEF := ImageTexture.create_from_image(_relief._bed)
static var SOUTH := ImageTexture.create_from_image(_relief._south_bed)
# Drawn as terrain: level with the quays right across the mapped shoreline,
# where the shader cuts it. The other cities share this script, so everything
# about San Francisco's own shore waits until its landscape is built.
static var GROUND: ImageTexture
# Four-metre relief from Marin to Twin Peaks, shared by the terrain and the sea.
static var GATE: ImageTexture
static var BANKS: Texture2D
static var SHELTER: ImageTexture
# Calm, silty water in the port, blending into the open Bay.
static var HAVENS: ImageTexture


static func _open_port() -> void:
	if GROUND:
		return
	_relief.level()
	GROUND = ImageTexture.create_from_image(_relief._heights)
	GATE = ImageTexture.create_from_image(_relief._fine)
	if _relief._shore:
		BANKS = _relief._shore.texture()
	var port: Image = load("res://scenery/sf/shore/port.gd").shelter()
	SHELTER = ImageTexture.create_from_image(port)
	HAVENS = _soften(port)


# Shared read-only CPU data. A worker calling a method on the Bay node itself
# would lock the node against destruction during a reload or replay cut.
class ReliefSampler:
	# The headless renderer hands out the texture's own image: copy it, or the
	# survey bakes would start from ground that is already levelled.
	var _south: Image = preload("res://scenery/airport/south.png").get_image().duplicate()
	var _heights: Image = preload("res://scenery/relief.png").get_image().duplicate()
	var _fine: Image = load("res://scenery/relief/gate.png").get_image().duplicate()
	const SHORE := "res://scenery/sf/shore/shore.res"
	var _bed: Image
	var _south_bed: Image
	var _shore: Shoreline


	func _init(shore := true) -> void:
		for image: Image in [_heights, _south, _fine]:
			image.convert(Image.FORMAT_RGBA8)
		Airfields.new().grade(_heights, _south)
		_bed = _heights.duplicate()
		_south_bed = _south.get_region(Rect2i(0, 0, 1280, 512))
		if shore:
			level()


	## Bring the port up to its quays, and tell its water from the land.
	func level() -> void:
		if not ResourceLoader.exists(SHORE):
			return
		var pack := load(SHORE)
		_shore = Shoreline.new(pack.get_meta("fields"), Frame)
		var levels: Dictionary = pack.get_meta("levels")
		for at: Vector2i in levels:
			var south := at.y >= 20
			_paste(_south if south else _heights, at - Vector2i(0, 20 if south else 0), levels[at])
		var close: Dictionary = pack.get_meta("close")
		for at: Vector2i in close:
			_paste(_fine, at, close[at])


	func _paste(image: Image, at: Vector2i, data: PackedByteArray) -> void:
		var patch := Image.create_from_data(64, 64, false, Image.FORMAT_RGBA8, data)
		image.blit_rect(patch, Rect2i(0, 0, 64, 64), at * 64)


	# The terrain carries on under the edge of the port; the water is at zero.
	func _wet(x: float, z: float) -> bool:
		if not _shore or _shore.depth(Vector2(x, z)) <= 0.0:
			return false
		var p := Vector2i((Vector2(x, z) + ORIGIN) / PIXEL).clamp(Vector2i.ZERO, Vector2i(1279, 1791))
		var c := _heights.get_pixelv(p) if p.y < 1280 else _south.get_pixel(p.x, p.y - 1280)
		return c.a > 0.5 and c.b < 0.5


	func _sample(x: int, y: int, source: Image) -> float:
		var c := source.get_pixel(x, y)
		return (c.r * 256.0 + c.g) * (255.0 / 16.0) - 16.0


	func height_at(x: float, z: float) -> float:
		var map := Vector2(x,z) + ORIGIN
		return sample_region(map, map / PIXEL - Vector2.ONE * .5)


	func sample_region(map: Vector2, pixel: Vector2) -> float:
		var height := _dry_height(map, pixel)
		if height > 0.0 and height < 24.0 and _wet(map.x - ORIGIN.x, map.y - ORIGIN.y):
			return 0.0
		return height


	func _dry_height(map: Vector2, pixel: Vector2) -> float:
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


static func _soften(image: Image) -> ImageTexture:
	var size := image.get_size()
	var calm := image.duplicate() as Image
	for i in 2:
		calm.resize(size.x / 8, size.y / 8, Image.INTERPOLATE_BILINEAR)
		calm.resize(size.x, size.y, Image.INTERPOLATE_CUBIC)
	return ImageTexture.create_from_image(calm)


func _ready() -> void:
	_landscape()
	Progress.mark(.35)
	_peninsula()
	_city()
	Progress.mark(.95)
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
	# Set this before the landmarks, which copy it: a facade without it turns black in the distance.
	if facades:
		facades.set_shader_parameter("distance_haze", haze)
	if _region:
		_region.sync(_elapsed, wetness, night, 12.0 if hour == null else hour, haze)
	if landmarks:
		landmarks.follow(facades, _elapsed)
	if shore:
		shore.follow(wetness, night, haze)
		life.seek(_elapsed)
		life.set_night(night)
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
	_open_view()


# From above the ceiling of the arcade flight model the ground in the south would end
# right below the jet: its range is a distance, not a width.
func _open_view() -> void:
	for tile in _south:
		tile.visibility_range_end = 0 if _lofty else _static_ranges[tile] * distance_scale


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
	if _lofty != (_aircraft.y > LOFTY):
		_lofty = not _lofty
		_open_view()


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
	_open_port()
	var material := ground
	material.shader = preload("res://scenery/ground.gdshader")
	material.set_shader_parameter("relief", GROUND)
	material.set_shader_parameter("banks", BANKS)
	material.set_shader_parameter("shelter", SHELTER)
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
	Progress.mark(.5)
	preload("res://scenery/buildings/districts/blocks.gd").new().install(self)
	Progress.mark(.6)
	landmarks = preload("res://scenery/sf/landmarks/landmarks.gd").new()
	add_child(landmarks)
	landmarks.setup(self)
	Progress.mark(.7)
	shore = load("res://scenery/sf/shore/coast.gd").new()
	add_child(shore)
	shore.setup(self)
	Progress.mark(.85)
	life = load("res://scenery/sf/life/life.gd").new()
	add_child(life)
	life.setup(self)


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
	material.set_shader_parameter("north", GROUND)
	material.set_shader_parameter("banks", BANKS)
	material.set_shader_parameter("shelter", SHELTER)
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
			_south.append(tile)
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
		_south.append(tile)
		add_child(tile)
