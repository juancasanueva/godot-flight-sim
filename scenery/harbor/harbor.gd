extends Node3D
## Decorative only. Positions are metres from the Gate; all speeds are metres per second.

const Models := preload("res://scenery/harbor/models.gd")

var traffic := MultiMesh.new()
var commute := 1.0
var elapsed := 0.0
var road_time := 0.0
var start_z := PackedFloat32Array()
var fleet: Node3D
var paint := ShaderMaterial.new()
var freight := ShaderMaterial.new()
var spray := ShaderMaterial.new()
var wash := ShaderMaterial.new()
var ocean: ShaderMaterial
var climate: Node3D
var poses := PackedVector4Array()
var cars: Array[Transform3D] = []
var routes: Array[Route] = []
# Share of the open sea's swell that reaches these waters.
var exposure := 1.0


# Two parallel shipping lanes connected by constant-speed half circles.
class Route:
	var center: Vector2
	var straight: float
	var radius: float
	var distance: float
	var speed: float

	func _init(mid: Vector2, length: float, turn: float, start: float, rate: float) -> void:
		center = mid
		straight = length
		radius = turn
		distance = start
		speed = rate

	func advance(delta: float) -> Transform3D:
		var half := straight + PI * radius
		distance = fposmod(distance + speed * delta, 2.0 * half)
		return sample(0)

	func sample(age: float) -> Transform3D:
		var half := straight + PI * radius
		var at := fposmod(distance - speed * age, 2.0 * half)
		var d := fmod(at, half)
		var turn := maxf(0, d - straight) / radius
		var point := Vector2(minf(d, straight) - straight * 0.5, 0)
		point += Vector2(sin(turn), cos(turn)) * radius
		if at >= half:
			point = -point
			turn += PI
		point += center
		return Transform3D(Basis(Vector3.UP, turn - PI / 2), Vector3(point.x, 0, point.y))


func setup(bay: Node3D, weather: Node3D) -> void:
	climate = weather
	ocean = weather.ocean
	_shore(bay)
	paint.shader = preload("res://scenery/harbor/paint.gdshader")
	spray.shader = preload("res://scenery/harbor/wake.gdshader")
	spray.set_shader_parameter("field", weather.ocean.get_shader_parameter("field"))
	wash.shader = preload("res://scenery/harbor/trail.gdshader")
	wash.set_shader_parameter("field", ocean.get_shader_parameter("field"))

	fleet = Node3D.new()
	fleet.name = "Fleet"
	add_child(fleet)
	freight.shader = preload("res://scenery/harbor/freighter.gdshader")
	_populate_fleet()
	# A replay can capture the new weather before the next simulation tick.
	weather.sea_state_changed.connect(func(): seek(elapsed, road_time))
	poses.resize(routes.size())
	_process(0.0)


func _populate_fleet() -> void:
	var ships := preload("res://models/freighters.glb").instantiate()
	var catamaran := preload("res://models/ferry.glb").instantiate()
	var ferry: Mesh = catamaran.get_node("Tideline").mesh
	catamaran.free()
	var lanes := _lanes()
	_launch("Cargo_1", ships.get_node("MarinStar").mesh, lanes[0], freight)
	_launch("Cargo_2", ships.get_node("PointReyes").mesh, lanes[1], freight)
	ships.free()
	for i in 4:
		_launch("Ferry_%d" % (i+1), ferry, lanes[i+2])
	var yachts := preload("res://scenery/life/models.gd")
	for i in 4:
		var sail := yachts.new().cutter([Color.CORAL, Color.DEEP_SKY_BLUE, Color.GOLD, Color.RED][i])
		_launch("Sail_%d" % (i+1), sail, lanes[6+i])


func _shore(bay: Node3D) -> void:
	ocean.set_shader_parameter("south", bay.SOUTH)
	ocean.set_shader_parameter("skyline", preload("res://scenery/harbor/skyline.gd").profile(bay))
	ocean.set_shader_parameter("relief", bay.RELIEF)
	ocean.set_shader_parameter("gate", bay.GATE)
	ocean.set_shader_parameter("havens", bay.HAVENS)
	ocean.set_shader_parameter("fine_start", bay.FINE_START)
	ocean.set_shader_parameter("fine_size", bay.FINE_SIZE)
	ocean.set_shader_parameter("feather", bay.FEATHER)
	ocean.set_shader_parameter("span", bay.SPAN)
	ocean.set_shader_parameter("gate_uv", bay.GATE_UV)
	_road(bay)


func _lanes() -> Array[Route]:
	var channel := Vector2(2200, 155)
	var lanes: Array[Route] = [
		Route.new(channel, 6800, 310, 1810, 7.5),
		Route.new(channel, 6800, 310, 13950, 7.5),
		Route.new(channel, 6800, 145, 7710, 14),
		Route.new(channel, 6800, 145, 870, 14),
		Route.new(Vector2(3870,-2040), 5200, 440, 940, 14),
		Route.new(Vector2(7500,240), 1850, 380, 1280, 14),
	]
	for i in 4:
		lanes.append(Route.new(Vector2(2220,174), 2580, 218, 640+i*1604, 5.3))
	return lanes


func _launch(label: String, mesh: Mesh, route: Route, coating := paint) -> void:
	routes.append(route)
	var hull := MeshInstance3D.new()
	hull.name = label
	hull.mesh = mesh
	hull.material_override = coating
	hull.visibility_range_end = 14500
	fleet.add_child(hull)
	var size := mesh.get_aabb().size
	var plane := PlaneMesh.new()
	plane.size = Vector2(size.x * 5.2, size.z * 1.8)
	plane.subdivide_depth = 64
	plane.subdivide_width = 28
	plane.material = spray
	var wake := MeshInstance3D.new()
	wake.name = "Wake"
	wake.mesh = plane
	wake.position.z = plane.size.y * 0.5 - size.z * 0.5
	wake.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hull.add_child(wake)
	preload("res://scenery/harbor/trail.gd").new().setup(hull, wash, route)


func _road(bay: Node3D) -> void:
	var road := MultiMeshInstance3D.new()
	road.name = "Traffic"
	road.rotation.y = 0.10
	road.visibility_range_end = 5200
	bay.register_scenery(road)
	road.material_override = paint
	road.multimesh = traffic
	add_child(road)
	traffic.transform_format = MultiMesh.TRANSFORM_3D
	traffic.use_colors = true
	traffic.mesh = Models.new().car()
	var rng := RandomNumberGenerator.new()
	rng.seed = 190
	var colors := [Color.WHITE, Color(0.9,0.12,0.07), Color(0.08,0.19,0.42),
			Color(0.18,0.18,0.21), Color(0.61,0.66,0.7)]
	for side in [-1, 1]:
		for lane in [2.28, 5.75, 9.05]:
			var phase := rng.randf_range(0, 100)
			for i in 50:
				var p := Vector3(side * lane, 73.08, -1400 + (i + rng.randf_range(0.16, 0.84)) * 62)
				p.z = wrapf(p.z + phase, -1400, 1700)
				start_z.append(p.z)
				cars.append(Transform3D(Basis(Vector3.UP, PI if side < 0 else 0.0), p))
	traffic.instance_count = cars.size()
	for i in cars.size():
		traffic.set_instance_color(i, colors[rng.randi() % colors.size()])


func set_night(enabled: bool) -> void:
	paint.set_shader_parameter("night", float(enabled))
	freight.set_shader_parameter("night", float(enabled))
	spray.set_shader_parameter("night", float(enabled))
	wash.set_shader_parameter("night", float(enabled))


func _process(delta: float) -> void:
	seek(elapsed + delta,road_time + delta*commute)

func seek(seconds: float, road: float) -> void:
	var delta := seconds-elapsed
	elapsed = seconds
	road_time = road
	var storm: float = climate.storm
	# Wave vector, phase and height. Share the exact two trains with the
	# shaders so a manual time seek also restores pitch, roll and wakes.
	var pacific := Vector4(0.072, 0.019, seconds * 0.87, (0.43 + 0.51 * storm) * exposure)
	var crossing := Vector4(0.037, -0.096, seconds * 1.1, (0.18 + 0.32 * storm) * exposure)
	for surface in [ocean, spray, wash]:
		surface.set_shader_parameter("sea_time", seconds)
		surface.set_shader_parameter("storm", storm)
		surface.set_shader_parameter("pacific", pacific)
		surface.set_shader_parameter("crossing", crossing)
	for i in cars.size():
		var p := cars[i].origin
		var velocity := -signf(p.x) * (25.0 - absf(p.x) * 0.86)
		p.z = wrapf(start_z[i] + road_time * velocity, -1400, 1700)
		cars[i].origin = p
		traffic.set_instance_transform(i, cars[i])
	for i in routes.size():
		var vessel := fleet.get_child(i)
		var pose := routes[i].advance(delta)
		vessel.transform = _afloat(pose, vessel.mesh.get_aabb().size.z, pacific, crossing)
		vessel.get_node("Trail").record(routes[i],delta)
		poses[i] = Vector4(pose.origin.x, pose.origin.z, pose.basis.z.x, pose.basis.z.z)
	ocean.set_shader_parameter("vessels", poses)


func _afloat(pose: Transform3D, length: float, pacific: Vector4, crossing: Vector4) -> Transform3D:
	# Long hulls span several crests; damp their response to short seas.
	var response := 1.0 / (1.0 + pow(length / 65.0, 2))
	var normal := Vector3.UP
	for wave: Vector4 in [pacific, crossing]:
		var axis := Vector3(wave.x, 0, wave.y)
		var phase := pose.origin.dot(axis) - wave.z
		var height := sin(phase)
		pose.origin.y += response * wave.w * (height + 0.2 * (height * height - 0.5))
		normal -= axis * (response * wave.w * cos(phase) * (1.0 + 0.4 * height))
	pose.basis = Basis.looking_at(-pose.basis.z.slide(normal.normalized()), normal)
	return pose
