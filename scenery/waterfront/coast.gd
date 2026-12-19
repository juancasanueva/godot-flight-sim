extends Node3D
## Static landmarks with name-preserving, per-mesh collision proxies from Blender.
## Road geometry is baked once. Only the traffic clock changes each frame.

const ROADS := preload("res://scenery/waterfront/roads.res")
const COLORS := [Color.WHITE, Color.WHITE_SMOKE, Color(0.8, 0.06, 0.03),
		Color(0.07, 0.18, 0.32), Color(0.18, 0.19, 0.22), Color(0.51, 0.59, 0.64)]

var paint := ShaderMaterial.new()
var traffic := ShaderMaterial.new()
var elapsed := 0.0
var junctions := 0
var obstacles: Array[Array] = []


func setup(bay: Node3D) -> void:
	bay.ground.set_shader_parameter("strait", preload("res://scenery/waterfront/strait.jpg"))
	bay.ground.set_shader_parameter("port", preload("res://scenery/waterfront/port.jpg"))
	paint.shader = preload("res://scenery/harbor/paint.gdshader")
	var shore := preload("res://scenery/waterfront/landmarks.glb").instantiate()
	add_child(shore)
	var sectors := {}
	for part: MeshInstance3D in shore.get_children():
		part.material_override = paint
		part.visibility_range_end = 16000 if part.name.ends_with("Span") else 8400
		bay.register_scenery(part)
		var metadata: Dictionary = part.get_meta("extras", {})
		var boxes := []
		for row in JSON.parse_string(metadata.get("solids", "[]")):
			var center := Vector3(row[0], row[2], row[1])
			var pose := Transform3D(Basis(Vector3.UP, -row[6]), center)
			var size := Vector3(row[3], row[5], row[4])
			boxes.append([pose.inverse(), AABB(-0.5 * size, size).grow(1.5)])
			if row[7] != 0:
				_bridge_lanes(sectors, pose, size, row[7])
		if not boxes.is_empty():
			obstacles.append([(part.transform * part.get_aabb()).grow(2), boxes])
	_streets(bay, sectors)


func contact(p: Vector3) -> bool:
	for group in obstacles:
		if group[0].has_point(p):
			for box in group[1]:
				if box[1].has_point(box[0] * p):
					return true
	return false


func set_night(enabled: bool) -> void:
	traffic.set_shader_parameter("night", float(enabled))
	paint.set_shader_parameter("night", float(enabled))


func set_hour(hour: float) -> float:
	var daylight := smoothstep(4, 7, hour) * (1.0 - smoothstep(19, 23, hour))
	var peak := 1.0 - smoothstep(0.5, 2.5, minf(absf(hour-8), absf(hour-17.5)))
	var density := 0.26 + 0.44*daylight + 0.30*peak
	traffic.set_shader_parameter("density", density)
	return density


func _process(delta: float) -> void:
	elapsed += delta
	traffic.set_shader_parameter("elapsed", elapsed)


func _bridge_lanes(sectors: Dictionary, pose: Transform3D, size: Vector3, direction: float) -> void:
	var axis := Vector2(pose.basis.x.x, pose.basis.x.z)
	var center := Vector2(pose.origin.x, pose.origin.z)
	var half := axis * size.x * 0.5 * direction
	var height := pose.origin.y + size.y * 0.5 + 0.17
	for lane in [-1, 1]:
		var offset: Vector2 = axis.orthogonal() * (lane * 2.0)
		_lane(sectors, center + offset - half, center + offset + half, 24 + lane, height)


func _lane(sectors: Dictionary, a: Vector2, b: Vector2, speed: float,
		height := 0.0, phase := -1.0) -> void:
	var key := Vector2i(((a + b) / 4000).floor())
	if not sectors.has(key):
		sectors[key] = []
	sectors[key].append([a, b, speed, height, phase])


func _signal(a: Vector2, b: Vector2) -> float:
	# All approaches to the same centerline endpoint share one timer.
	var axis := b-a
	var shift := 16 if absf(axis.y) > absf(axis.x) else 0
	junctions += 1
	return float((hash(b.round()) + shift) % 32)


func _capacity(lane: Array) -> int:
	var length: float = lane[0].distance_to(lane[1])
	# Signals can release five vehicles within one 16-second green.
	return ceili(length / 38.0) if lane[4] < 0 else mini(5, ceili(length / 51.0))


func _streets(bay: Node3D, sectors: Dictionary) -> void:
	traffic.shader = preload("res://scenery/waterfront/traffic.gdshader")
	for parameter in ["relief", "gate", "fine_start", "fine_size", "feather", "span", "gate_uv"]:
		traffic.set_shader_parameter(parameter, bay.ground.get_shader_parameter(parameter))
	var roads: PackedVector2Array = ROADS.get_meta("roads")
	for i in range(0, roads.size(), 3):
		var a := roads[i]
		var b := roads[i+1]
		var offset := -a.direction_to(b).orthogonal() * 2.0
		_lane(sectors, a + offset, b + offset, roads[i+2].x, 0, _signal(a,b))
		if roads[i+2].y > 0:
			_lane(sectors, b - offset, a - offset, roads[i+2].x, 0, _signal(b,a))
	var streets := Node3D.new()
	streets.name = "Traffic"
	add_child(streets)
	var car := preload("res://scenery/harbor/models.gd").new().car()
	var rng := RandomNumberGenerator.new()
	rng.seed = 1989
	for lanes: Array in sectors.values():
		var count := 0
		var bounds := AABB(Vector3(lanes[0][0].x, 0, lanes[0][0].y), Vector3.UP * 350)
		for lane in lanes:
			count += _capacity(lane)
			for p: Vector2 in [lane[0], lane[1]]:
				bounds = bounds.expand(Vector3(p.x, 0, p.y))
		var cars := MultiMesh.new()
		cars.transform_format = MultiMesh.TRANSFORM_3D
		cars.use_custom_data = true
		cars.use_colors = true
		cars.mesh = car
		cars.instance_count = count
		var index := 0
		for lane in lanes:
			var a: Vector2 = lane[0]
			var b: Vector2 = lane[1]
			var length := a.distance_to(b)
			var n := _capacity(lane)
			var pose := Transform3D(Basis(Vector3.UP, -a.angle_to_point(b) - PI / 2),
					Vector3(a.x, lane[3], a.y))
			var phase := rng.randf()
			for i in n:
				var start := (phase + i + rng.randf_range(-0.24, 0.24)) * length / n
				if lane[4] >= 0:
					start = i + phase * 0.5
				cars.set_instance_transform(index, pose)
				cars.set_instance_custom_data(index, Color(length, lane[2], start, lane[4]))
				cars.set_instance_color(index, COLORS[rng.randi() % COLORS.size()])
				index += 1
		var batch := MultiMeshInstance3D.new()
		batch.multimesh = cars
		batch.material_override = traffic
		batch.custom_aabb = bounds.grow(5)
		batch.visibility_range_end = 3150
		bay.register_scenery(batch)
		batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		streets.add_child(batch)
