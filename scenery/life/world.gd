extends Node3D
## Presentation only: no obstacles, flight controls or mission state.
const Models := preload("res://scenery/life/models.gd")
var helicopters: Array[Node3D] = []
var flocks: Array[MultiMeshInstance3D] = []
var elapsed := 0.0
var scene: Node3D
var last_hour := -1.0
var quality := 1
const ORBITS := [
	[Vector3(1000,258,-440),1760.0],
	[Vector3(5970,428,2130),2310.0],
	[Vector3(10110,223,21050),1330.0],
]
const COLONIES := [
	Vector3(-734,114,10),Vector3(1234,29,640),Vector3(4630,76,-905),
	Vector3(5660,48,873),Vector3(8490,104,2860),Vector3(11020,53,22930),
]

func setup(game: Node3D) -> void:
	name = "BayLife"
	scene = game
	var body := Models.new().helicopter()
	var rotor := Models.new().rotor()
	for orbit in ORBITS:
		var craft := _part(self, body, Vector3.ZERO)
		_part(craft, rotor, Vector3(0,2.23,0))
		var tail := _part(craft, rotor, Vector3(0.22,1.94,8.6))
		tail.scale *= 0.17
		tail.rotation.z = PI/2
		helicopters.append(craft)
	var gull := Models.new().gull()
	var shader := ShaderMaterial.new()
	shader.shader = preload("res://scenery/life/flock.gdshader")
	var rng := RandomNumberGenerator.new()
	rng.seed = 123
	for home in COLONIES:
		var flock := MultiMeshInstance3D.new()
		flock.material_override = shader
		var birds := MultiMesh.new()
		birds.transform_format = MultiMesh.TRANSFORM_3D
		birds.mesh = gull
		birds.instance_count = 23
		for i in birds.instance_count:
			var offset := Vector3(rng.randf_range(-39,39), rng.randf_range(-5,5), i*3)
			birds.set_instance_transform(i, Transform3D(Basis.IDENTITY, offset))
		flock.multimesh = birds
		add_child(flock)
		flocks.append(flock)
	set_quality(quality)
	update(0)

func _part(parent: Node3D, shape: Mesh, p: Vector3) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = shape
	part.material_override = scene.harbor.paint
	part.position = p
	part.visibility_range_end = 5300
	parent.add_child(part)
	return part

func set_quality(index: int) -> void:
	quality = clampi(index,0,2)
	if not scene:
		return
	scene.weather.ocean.set_shader_parameter("quality", quality)
	for flock in flocks:
		flock.visibility_range_end = [650,1300,2200][quality]

func update(dt: float) -> void:
	elapsed += dt
	var hour: float = scene.weather.hour
	if hour != last_hour:
		scene.airport.set_hour(hour, scene.weather.cycling)
		var traffic: float = scene.coast.set_hour(hour)
		scene.harbor.commute = lerpf(1.13,0.73,traffic)
		scene.bay.facades.set_shader_parameter("hour", hour)
		last_hour = hour
	for i in helicopters.size():
		var craft := helicopters[i]
		var radius: float = ORBITS[i][1]
		var theta := elapsed * 52.0/radius + i*2.7 + 3.1
		craft.position = ORBITS[i][0] + Vector3(cos(theta)*radius, 17*sin(theta*2), sin(theta)*radius)
		craft.rotation = Vector3(-0.066, PI-theta, -0.15)
		craft.get_child(0).rotation.y = elapsed * 23
		craft.get_child(1).rotation.x = elapsed * 48
	for i in flocks.size():
		var flock := flocks[i]
		flock.visible = scene.weather.condition != 2 and scene.weather.night_amount < 0.9
		var theta := i + elapsed * 0.121
		flock.position = COLONIES[i] + Vector3(128*cos(theta),8*sin(theta*3),128*sin(theta))
		flock.rotation = Vector3(0,PI-theta,-0.34)
