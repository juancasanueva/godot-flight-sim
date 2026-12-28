extends Node3D
## Near-field scenery, positioned in the same east/south frame as the pavement.

const Stands := preload("res://scenery/airport/apron/stands.gd")
const Vehicles := preload("res://scenery/airport/apron/vehicles.gd")
const Buildings := preload("res://scenery/airport/regional/buildings.gd")
const Aircraft := preload("res://scenery/airport/regional/aircraft.gd")
const Circuit := preload("res://scenery/airport/regional/circuit.gd")

const FLIGHT_LINES := [-60.0, 72.0] # Metres from the middle of a naval ramp, towards the runway.

var _ramp := Node3D.new()
var _walls := ShaderMaterial.new()
var _paint := ShaderMaterial.new()
var _stands: Stands
var _gates: ShaderMaterial
var _circuit: Circuit
var _flights: Array[Node3D] = []


func setup(site: Dictionary) -> void:
	var first: Array = site.strips[0]
	var axis: Vector2 = first[0].direction_to(first[1])
	var outward := -axis.orthogonal() * signf(first[5])
	_ramp.name = "Apron"
	_ramp.position = Vector3(site.ramp.x, 4.07, site.ramp.y)
	_ramp.rotation.y = atan2(outward.x, outward.y)
	add_child(_ramp)
	_walls.shader = preload("res://scenery/airport/regional/walls.gdshader")
	_walls.set_shader_parameter("grain", preload("res://scenery/terrain/micro.png"))
	_paint.shader = preload("res://scenery/harbor/paint.gdshader")

	var gates: int = site.get("gates", 10 if site.code == "KOAK" else 0)
	var airline := gates > 0
	var naval: bool = site.get("naval", site.code == "KNGZ")
	var width := 50.0 * gates if airline else (124.0 if naval else 64.0)
	var face: float = -site.size.y * (0.25 if airline else 0.22)
	var buildings := MeshInstance3D.new()
	buildings.name = "Buildings"
	var template: String = "KOAK" if airline else ("KNGZ" if naval else site.code)
	buildings.mesh = Buildings.new().campus(template, site.size, width, face)
	buildings.material_override = _walls
	buildings.visibility_range_end = 6000
	_ramp.add_child(buildings)
	var service := _batch(_ramp, "Service", Vehicles.new().patrol(), 6, 2500)
	for i in 6:
		var x: float = (i - 2.5) * site.size.x * 0.14
		var position_z: float = face + (24 if naval else 6)
		service.set_instance_transform(i, Transform3D(Basis(Vector3.UP, PI / 2), Vector3(x, 0, position_z)))

	var mesh: Mesh
	var fighter: Node3D
	if airline:
		_stands = Stands.new()
		_stands.name = "Parked"
		_ramp.add_child(_stands)
		# The shared SFO gate template includes a 4 m datum.
		_stands.position.y = -4
		_stands.row(Vector2(-width / 2, face), Vector2(width, 0), Vector2.DOWN, gates, range(gates))
		_gate_markings(width, face, gates)
		mesh = _stands.get_child(0).multimesh.mesh
		var buses := _batch(_ramp, "Buses", Vehicles.new().bus(), 4, 3000)
		for i in 4:
			var p := Vector3(-152 + 100 * i, 0, face + 13)
			buses.set_instance_transform(i, Transform3D(Basis(Vector3.UP, PI / 2), p))
	else:
		var strike: Node3D
		if naval:
			strike = Aircraft.fighter("Strike")
			fighter = Aircraft.fighter("Eagle")
			if not fighter:
				fighter = strike
		if not fighter:
			mesh = Aircraft.new().aircraft(naval)
		_park(mesh, naval, site.size.x, strike if strike else fighter, site.get("rows", FLIGHT_LINES))
		if strike and strike != fighter:
			strike.free()

	var strip: Array = site.strips[1] if site.strips.size() > 1 else first
	_circuit = Circuit.new(strip, airline or naval)
	# A two-minute headway keeps arrivals clear of the longer JFK departure roll.
	var count := 5 if site.has("gates") else (4 if airline or naval else 2)
	_spawn(site, mesh, fighter, airline, count)


func _spawn(site: Dictionary, mesh: Mesh, fighter: Node3D, airline: bool, count: int) -> void:
	for i in count:
		var flight: Node3D = Aircraft.Eagle.new() if fighter else MeshInstance3D.new()
		flight.name = "Traffic" if i == 0 else "Traffic%d" % i
		add_child(flight)
		if fighter:
			flight.setup(fighter.duplicate(0))
		else:
			flight.mesh = mesh
			flight.visibility_range_end = 15000 if site.has("gates") else 6000
			flight.material_override = _stands.finish if airline else _paint
			if airline:
				flight.set_instance_shader_parameter("airline", Stands.PAINT[i % Stands.PAINT.size()])
		_flights.append(flight)
	if fighter:
		fighter.free()
	advance(0, true)


func _gate_markings(width: float, face: float, gates: int) -> void:
	var ground := MeshInstance3D.new()
	var surface := PlaneMesh.new()
	surface.size = Vector2(width, 78)
	_gates = ShaderMaterial.new()
	_gates.shader = preload("res://scenery/airport/apron/ramp.gdshader")
	_gates.set_shader_parameter("grain", preload("res://scenery/terrain/micro.png"))
	_gates.set_shader_parameter("spacing", width / gates)
	_gates.set_shader_parameter("origin", width * 0.5)
	_gates.set_shader_parameter("outer", 16.0)
	surface.material = _gates
	ground.mesh = surface
	ground.position = Vector3(0, 0.04, face + 39)
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ramp.add_child(ground)


func _park(mesh: Mesh, naval: bool, width: float, fighter: Node3D, rows: Array) -> void:
	var parked := Node3D.new()
	parked.name = "Parked"
	_ramp.add_child(parked)
	var count := 14 if naval else 18
	var total := count * (2 if naval else 1)
	var lines := _batch(_ramp, "StandLines", Buildings.new().stand(naval), total, 2600)
	var poses: Array[Transform3D] = []
	for i in total:
		var x := (i % count - (count - 1) / 2.0) * width * 0.88 / count
		var z: float = rows[i / count] if naval else -8.0
		var yaw := PI + (0.32 if i % 2 else -0.32)
		poses.append(Transform3D(Basis(Vector3.UP, yaw), Vector3(x, 0, z)))
		lines.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(x, 0.04, z)))
	if fighter:
		_park_eagles(parked, fighter, poses)
	else:
		var planes := _batch(parked, "Fighters" if naval else "Trainers", mesh, total, 4000)
		for i in total:
			planes.set_instance_transform(i, poses[i])


func _park_eagles(parked: Node3D, model: Node3D, poses: Array[Transform3D]) -> void:
	# One batch per imported part preserves the original materials and LODs
	# without putting 28 independent flight rigs on the apron.
	for part: MeshInstance3D in model.get_children():
		if part.name in [&"Pilot", &"Helmet", &"RearPilot", &"RearHelmet"]:
			continue
		var body := part.name.ends_with("Body")
		var label := "Fighters" if body else String(part.name)
		var planes := _batch(parked, label, part.mesh, poses.size(), 4000, false)
		if body:
			parked.move_child(parked.get_node("Fighters"), 0)
		var local := part.transform.translated(Aircraft.GROUND_OFFSET)
		for i in poses.size():
			planes.set_instance_transform(i, poses[i] * local)


func _batch(parent: Node3D, label: String, mesh: Mesh, count: int, distance: float, painted := true) -> MultiMesh:
	var batch := MultiMeshInstance3D.new()
	batch.name = label
	if painted:
		batch.material_override = _paint
	batch.visibility_range_end = distance
	batch.multimesh = MultiMesh.new()
	batch.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	batch.multimesh.mesh = mesh
	batch.multimesh.instance_count = count
	parent.add_child(batch)
	return batch.multimesh


func advance(schedule: float, day: bool) -> void:
	for i in _flights.size():
		var jet := _flights[i]
		jet.visible = day
		if day:
			jet.transform = _circuit.pose(schedule + 60.0 + i * 600.0 / _flights.size())
			if jet is Aircraft.Eagle:
				jet.update_gear()


func set_night(on: bool) -> void:
	_walls.set_shader_parameter("night", on)
	_paint.set_shader_parameter("night", float(on))
	if _stands:
		_stands.finish.set_shader_parameter("night", on)
	if _gates:
		_gates.set_shader_parameter("night", on)
