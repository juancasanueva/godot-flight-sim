extends RefCounted
## Worker-local road samples. Only mount() creates rendering resources.

const SAMPLES := 17
const MAX_CARS := 192
const MAX_LAMPS := 512
const MAX_JUNCTIONS := 128

static var _car: ArrayMesh
static var _quad: QuadMesh

var _arms: Dictionary[Vector2, int] = {}
var _lamps := PackedVector3Array()
var _junctions := PackedVector3Array()
var _distance := 0.0
var _path := PackedVector3Array()
var _lengths := PackedFloat32Array()
var _radius := 0.0
var _rows := PackedColorArray()
var _cars := PackedColorArray()
var _bounds := AABB()

var _lights: MultiMeshInstance3D
var _fleet: MultiMeshInstance3D
var _paint: ShaderMaterial
var _glow: ShaderMaterial

var _car_limit: int
var _spacing: Vector2


func _init(car_limit := MAX_CARS, spacing := Vector2(48, 78)) -> void:
	_car_limit = car_limit
	_spacing = spacing


func begin_path() -> void:
	_finish_route()
	_distance = 0.0


func record(p: Vector2, q: Vector2, radius: float, hp: float, hq: float) -> void:
	var length := p.distance_to(q)
	if radius < 2.0 or length < 0.001:
		return
	_arm(p, hp)
	_arm(q, hq)
	# Match the alternating pools in architecture.gdshader, continuing the
	# spacing across short segments and bends rather than restarting per quad.
	var offset := fposmod(10.0 - _distance, 38.0)
	if offset < length and _lamps.size() < MAX_LAMPS:
		var side := 1.0 if fposmod(_distance + offset, 76.0) < 38.0 else -1.0
		var point := p.lerp(q, offset / length) + p.direction_to(q).orthogonal() * side * (radius - 0.6)
		_lamps.append(Vector3(point.x, lerpf(hp, hq, offset / length) + 6.0, point.y))
	_distance += length

	if radius < 2.5 or _cars.size() >= _car_limit:
		return
	var start := Vector3(p.x, hp + 0.05, p.y)
	# A path may leave the clipped tile and return elsewhere. Never connect
	# those points with a straight line through intervening buildings.
	if not _path.is_empty() and not _path[-1].is_equal_approx(start):
		_finish_route()
	if _path.is_empty():
		_radius = radius
		_path.append(start)
		_lengths.append(0.0)
	_path.append(Vector3(q.x, hq + 0.05, q.y))
	_lengths.append(_lengths[-1] + length)
	if _lengths[-1] >= 200.0:
		_finish_route()


func _arm(p: Vector2, height: float) -> void:
	if _junctions.size() >= MAX_JUNCTIONS:
		return
	_arms[p] = _arms.get(p, 0) + 1
	# A shared MVT node needs at least three arms: a bend is not a junction.
	if _arms[p] == 3:
		_junctions.append(Vector3(p.x, height + 2.0, p.y))


func _finish_route() -> void:
	if _path.is_empty():
		return
	var length := _lengths[-1]
	if length >= 40.0 and _cars.size() < _car_limit:
		# The motorway shader samples at constant speed. Resample by metres,
		# not by vertex index (the source may have very uneven spacing).
		var row := _rows.size() / SAMPLES
		var j := 1
		for i in SAMPLES:
			var along := length * i / (SAMPLES - 1)
			while j < _path.size() - 1 and _lengths[j] < along:
				j += 1
			var fraction := inverse_lerp(_lengths[j - 1], _lengths[j], along)
			var p := _path[j - 1].lerp(_path[j], fraction)
			_bounds = AABB(p, Vector3.ZERO) if _rows.is_empty() else _bounds.expand(p)
			_rows.append(Color(p.x, p.y, p.z))
		var rng := RandomNumberGenerator.new()
		rng.seed = hash(_path[0])
		var speed := 23.0 if _radius >= 6.0 else (14.0 if _radius >= 4.0 else 9.0)
		var count := maxi(1, floori(length / (_spacing.x if _radius >= 4.0 else _spacing.y)))
		for direction: float in [1.0, -1.0]:
			var rate := direction * speed * rng.randf_range(0.85, 1.05) / length
			var lane := direction * minf(1.7, _radius * 0.5)
			var phase := rng.randf()
			for i in count:
				if _cars.size() < _car_limit:
					_cars.append(Color(row, (phase + i) / count, rate, lane))
	_path.clear()
	_lengths.clear()


func mount(tile: Node3D, distance_scale := 1.0) -> void:
	_finish_route()
	_arms.clear()
	if not _lamps.is_empty() or not _junctions.is_empty():
		_mount_lamps(tile)
		_lamps.clear()
		_junctions.clear()
	if not _cars.is_empty():
		_mount_traffic(tile)
		set_distance_scale(distance_scale)
		_rows.clear()
		_cars.clear()


func set_distance_scale(scale: float) -> void:
	if _fleet:
		_fleet.visibility_range_end = 4000.0 * scale


func set_traffic_distance(distance: float) -> void:
	if not _fleet:
		return
	var cars := _fleet.multimesh
	var far_count := mini(cars.instance_count, MAX_CARS)
	cars.visible_instance_count = roundi(lerpf(cars.instance_count, far_count, smoothstep(1000, 3400, distance)))


func _batch(tile: Node3D, label: String, mesh: Mesh, count: int, material: ShaderMaterial) -> MultiMeshInstance3D:
	var batch := MultiMeshInstance3D.new()
	batch.name = label
	batch.multimesh = MultiMesh.new()
	batch.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	batch.multimesh.use_custom_data = true
	batch.multimesh.mesh = mesh
	batch.multimesh.instance_count = count
	batch.material_override = material
	batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tile.add_child(batch)
	return batch


func _mount_lamps(tile: Node3D) -> void:
	if not _quad:
		_quad = QuadMesh.new()
	_glow = ShaderMaterial.new()
	_glow.shader = preload("res://scenery/world/lamps.gdshader")
	var count := _lamps.size() + _junctions.size()
	_lights = _batch(tile, "Streetlights", _quad, count, _glow)
	_lights.extra_cull_margin = 80.0
	_lights.visible = false
	for i in count:
		var junction := i >= _lamps.size()
		var p := _junctions[i - _lamps.size()] if junction else _lamps[i]
		_lights.multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, p))
		_lights.multimesh.set_instance_custom_data(i, Color(float(junction), 0, 0))


func _mount_traffic(tile: Node3D) -> void:
	if not _car:
		_car = preload("res://scenery/harbor/models.gd").new().car()
	var rows := _rows.size() / SAMPLES
	var atlas := Image.create_from_data(SAMPLES, rows, false, Image.FORMAT_RGBAF, _rows.to_byte_array())
	_paint = ShaderMaterial.new()
	_paint.shader = preload("res://scenery/terrain/motorway.gdshader")
	_paint.set_shader_parameter("routes", ImageTexture.create_from_image(atlas))
	_fleet = _batch(tile, "Traffic", _car, _cars.size(), _paint)
	_fleet.custom_aabb = _bounds.grow(5.0)
	if _cars.size() > MAX_CARS:
		# A shorter visible prefix at distance must still cover the whole
		# district, not just the first few streets in source order.
		var rng := RandomNumberGenerator.new()
		rng.seed = _cars.size()
		for i in range(_cars.size() - 1, 0, -1):
			var j := rng.randi_range(0, i)
			var tmp := _cars[i]
			_cars[i] = _cars[j]
			_cars[j] = tmp
	for i in _cars.size():
		var lane := _cars[i]
		lane.r = (lane.r + 0.5) / rows
		_fleet.multimesh.set_instance_transform(i, Transform3D.IDENTITY)
		_fleet.multimesh.set_instance_custom_data(i, lane)


func sync(elapsed: float, night: float) -> void:
	if _paint:
		_paint.set_shader_parameter("elapsed", elapsed)
		_paint.set_shader_parameter("night", night)
	if _glow:
		_lights.visible = night > 0.0
		_glow.set_shader_parameter("night", night)
