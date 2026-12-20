extends Node3D
## Presentation only: no obstacles, flight controls or mission state.
const Models := preload("res://scenery/life/models.gd")
const Wildfire := preload("res://scenery/life/wildfire.gd")
var wildfires: Array[Wildfire] = []
var _fire_time := 0.0
var helicopters: Array[Node3D] = []
var flocks: Array[MultiMeshInstance3D] = []
var flights := Node3D.new()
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

var orbits := ORBITS
var colonies := COLONIES
var fire_sites := Wildfire.SITES

func setup(game: Node3D) -> void:
	name = "BayLife"
	scene = game
	flights.name = "CivilFlights"
	add_child(flights)
	var regional := preload("res://models/regional.glb").instantiate()
	for route in ["Marin", "Peninsula"]:
		var flight := _part(flights, regional.get_node("Regional"))
		flight.name = route
		flight.visibility_range_end = 14500
	regional.free()
	var rescue := preload("res://models/helicopter.glb").instantiate()
	for orbit in orbits:
		var craft := _part(self, rescue.get_node("Body"))
		_part(craft, rescue.get_node("MainRotor"))
		_part(craft, rescue.get_node("TailRotor"))
		helicopters.append(craft)
	rescue.free()
	var gull := Models.new().gull()
	var shader := ShaderMaterial.new()
	shader.shader = preload("res://scenery/life/flock.gdshader")
	var rng := RandomNumberGenerator.new()
	rng.seed = 123
	for home in colonies:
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
	for site in fire_sites:
		var fire := Wildfire.new()
		add_child(fire)
		fire.setup(game.bay, game.weather, site, fire_sites[site])
		wildfires.append(fire)
	set_quality(quality)
	update(0)

func _part(parent: Node3D, source: MeshInstance3D) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.name = source.name
	part.mesh = source.mesh
	part.material_override = scene.harbor.paint
	part.set_instance_shader_parameter("aircraft_normals", true)
	part.transform = source.transform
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
	for fire in wildfires:
		fire.set_quality(quality)

func update(dt: float) -> void:
	elapsed += dt
	# Photo mode freezes motion, not the photographer's weather and light controls.
	if not scene.cinema.photo or scene.cinema.replay:
		_fire_time = elapsed
	for fire in wildfires:
		fire.update(scene.weather, _fire_time)
	_circuit(flights.get_child(0), Vector3(2600, 730, 2500), 4600, -2.35, 108)
	_circuit(flights.get_child(1), Vector3(7900, 1380, 11200), 8100, -1.6, -142)
	var hour: float = scene.weather.hour
	if hour != last_hour:
		scene.airport.set_hour(hour, scene.weather.cycling)
		var traffic: float = scene.coast.set_hour(hour)
		scene.harbor.commute = lerpf(1.13,0.73,traffic)
		scene.bay.facades.set_shader_parameter("hour", hour)
		last_hour = hour
	for i in helicopters.size():
		var craft := helicopters[i]
		var radius: float = orbits[i][1]
		var theta := elapsed * 52.0/radius + i*2.7 + 3.1
		craft.position = orbits[i][0] + Vector3(cos(theta)*radius, 17*sin(theta*2), sin(theta)*radius)
		craft.rotation = Vector3(-0.066, PI-theta, -0.15)
		craft.get_child(0).rotation.y = elapsed * 23
		craft.get_child(1).rotation.x = elapsed * 48
	for i in flocks.size():
		var flock := flocks[i]
		flock.visible = scene.weather.condition != 2 and scene.weather.night_amount < 0.9
		var theta := i + elapsed * 0.121
		flock.position = colonies[i] + Vector3(128*cos(theta),8*sin(theta*3),128*sin(theta))
		flock.rotation = Vector3(0,PI-theta,-0.34)


func _circuit(plane: Node3D, center: Vector3, radius: float, phase: float, speed: float) -> void:
	# Analytic paths keep bank, heading and climb continuous on replay.
	var angle := phase + elapsed * speed / radius
	var radial := Vector3(cos(angle), 0, sin(angle))
	var tangent := Vector3(-radial.z, 170.0 * cos(angle*2.0) / radius, radial.x)
	plane.position = center + radius * radial + Vector3.UP * 85.0 * sin(angle*2.0)
	plane.basis = Basis.looking_at(tangent * signf(speed), Vector3.UP)
	plane.rotate_object_local(Vector3.FORWARD, atan(speed * absf(speed) / (radius * 9.81)))
