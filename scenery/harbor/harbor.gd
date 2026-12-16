extends Node3D
## Decorative only. Positions are metres from the Gate; all speeds are metres per second.

const Models := preload("res://scenery/harbor/models.gd")

var traffic := MultiMesh.new()
var fleet := Node3D.new()
var paint := ShaderMaterial.new()
var spray := ShaderMaterial.new()
var cars: Array[Transform3D] = []
var routes: Array[Route] = []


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
		var d := fmod(distance, half)
		var turn := maxf(0, d - straight) / radius
		var point := Vector2(minf(d, straight) - straight * 0.5, 0)
		point += Vector2(sin(turn), cos(turn)) * radius
		if distance >= half:
			point = -point
			turn += PI
		point += center
		return Transform3D(Basis(Vector3.UP, turn - PI / 2), Vector3(point.x, 0, point.y))


func setup(bay: Node3D, weather: Node3D) -> void:
	weather.ocean.set_shader_parameter("relief", bay.RELIEF)
	weather.ocean.set_shader_parameter("gate", bay.GATE)
	weather.ocean.set_shader_parameter("fine_start", bay.FINE_START)
	weather.ocean.set_shader_parameter("fine_size", bay.FINE_SIZE)
	weather.ocean.set_shader_parameter("feather", bay.FEATHER)
	weather.ocean.set_shader_parameter("span", bay.SPAN)
	weather.ocean.set_shader_parameter("gate_uv", bay.GATE_UV)
	paint.shader = preload("res://scenery/harbor/paint.gdshader")
	spray.shader = preload("res://scenery/harbor/wake.gdshader")
	spray.set_shader_parameter("field", weather.ocean.get_shader_parameter("field"))
	_road()

	fleet.name = "Fleet"
	add_child(fleet)
	var cargo := Models.new().cargo()
	var ferry := Models.new().ferry()
	var channel := Vector2(2200, 155)
	_launch("Cargo_1", cargo, Route.new(channel, 6800, 310, 1810, 7.5))
	_launch("Cargo_2", cargo, Route.new(channel, 6800, 310, 13950, 7.5))
	_launch("Ferry_1", ferry, Route.new(channel, 6800, 145, 7710, 14))
	_launch("Ferry_2", ferry, Route.new(channel, 6800, 145, 870, 14))
	_launch("Ferry_3", ferry, Route.new(Vector2(3870,-2040), 5200, 440, 940, 14))
	_launch("Ferry_4", ferry, Route.new(Vector2(7500,240), 1850, 380, 1280, 14))
	_process(0.0)


func _launch(label: String, mesh: Mesh, route: Route) -> void:
	routes.append(route)
	var hull := MeshInstance3D.new()
	hull.name = label
	hull.mesh = mesh
	hull.material_override = paint
	hull.visibility_range_end = 14500
	fleet.add_child(hull)
	var size := mesh.get_aabb().size
	var plane := PlaneMesh.new()
	plane.size = Vector2(size.x * 10, size.z * 3.8)
	plane.subdivide_depth = 64
	plane.subdivide_width = 28
	plane.material = spray
	var wake := MeshInstance3D.new()
	wake.name = "Wake"
	wake.mesh = plane
	wake.position.z = plane.size.y * 0.5 - size.z * 0.5
	wake.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hull.add_child(wake)


func _road() -> void:
	var road := MultiMeshInstance3D.new()
	road.name = "Traffic"
	road.rotation.y = 0.10
	road.visibility_range_end = 5200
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
			for i in 32:
				var p := Vector3(side * lane, 73.08, -1400 + (i + rng.randf_range(0.16, 0.84)) * 96)
				p.z = wrapf(p.z + phase, -1400, 1700)
				cars.append(Transform3D(Basis(Vector3.UP, PI if side < 0 else 0.0), p))
	traffic.instance_count = cars.size()
	for i in cars.size():
		traffic.set_instance_color(i, colors[rng.randi() % colors.size()])


func set_night(enabled: bool) -> void:
	paint.set_shader_parameter("night", float(enabled))
	spray.set_shader_parameter("night", float(enabled))


func _process(delta: float) -> void:
	for i in cars.size():
		var p := cars[i].origin
		var velocity := -signf(p.x) * (25.0 - absf(p.x) * 0.86)
		p.z = wrapf(p.z + delta * velocity, -1400, 1700)
		cars[i].origin = p
		traffic.set_instance_transform(i, cars[i])
	for i in routes.size():
		fleet.get_child(i).transform = routes[i].advance(delta)
