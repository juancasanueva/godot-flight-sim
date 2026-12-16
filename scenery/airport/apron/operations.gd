extends Node3D
## Two staggered passenger transfers and ground traffic on six concourses.
## Local +Z points out across each stand; a parked commuter faces along -Z.

const KIT := preload("res://scenery/airport/apron/kit.glb")
const Vehicles := preload("res://scenery/airport/apron/vehicles.gd")
const LEG := 120.0
const STAND := Vector3(4, 7.6, 40)
const CAR_SLOTS := [2, 4, 7]

class Fleet extends MultiMeshInstance3D:
	var poses: Array[Transform3D] = []

	func place(index: int, pose: Transform3D) -> void:
		poses[index] = pose
		multimesh.set_instance_transform(index, pose)


var _meshes: Dictionary[StringName, Mesh] = {}
var _bridges: Array[Node3D] = []
var _jets: Array[Node3D] = []
var _lanes: Array[Curve3D] = []
var _trains: Array[Array] = []
var _trucks: Array[Node3D] = []
var stands := preload("res://scenery/airport/apron/stands.gd").new()
var _surfaces: Array[ShaderMaterial] = []
var _paint := ShaderMaterial.new()
var _buses: Fleet
var _cars: Fleet
var _tugs: Fleet
var _carts: Fleet
var _vans: Fleet


func setup(field: Node3D) -> void:
	var kit := KIT.instantiate()
	for part: MeshInstance3D in kit.get_children():
		_meshes[part.name] = part.mesh
	kit.free()
	for label in ["Lounges", "Workshops"]:
		_part(self, label, 4.0).visibility_range_end = 2100
	stands.name = "Stands"
	add_child(stands)
	# Match build.py's aerial coordinates. Each row serves one face of a
	# finger. The last two lists give parked and moving bridge indices.
	_concourse(Vector2(275, 461), Vector2(294, 416), -21.5, 126, [3, 4], [2, 5])
	_concourse(Vector2(248, 489), Vector2(193, 460), 20.5, 78, [1, 2, 4, 5, 6, 8], [3, 7])
	_concourse(Vector2(275, 461), Vector2(294, 416), 21.5, 70, [1, 2, 3, 4, 5])
	_concourse(Vector2(248, 489), Vector2(193, 460), -20.5, 78, [1, 2, 3, 4, 6, 7, 8])
	# Leave the inner ring, tower and transverse connector clear.
	for side in [-1, 1]:
		_concourse(Vector2(261, 526), Vector2(232, 579), side * 27, 135,
				[2, 3, 4, 6, 7, 8] if side < 0 else [2, 3, 4, 5, 6, 7, 8])
		_concourse(Vector2(303, 532), Vector2(279, 590), side * 27.5, 240,
				[4, 5, 6, 7, 8] if side < 0 else [4, 5, 7, 8])
		_concourse(Vector2(311, 520), Vector2(337, 533), side * 19, 90,
				[2, 3] if side < 0 else [1, 2, 3])
		_concourse(Vector2(316, 481), Vector2(348, 469), side * 22.5, 70, [1, 2, 3, 4])
	for i in 2:
		var jet: Node3D = field.LINER.instantiate()
		jet.name = "Passenger%d" % i
		add_child(jet)
		_jets.append(jet)
		var train := [_part(self, "Tug", 0)]
		train[0].name = "Tug%d" % i
		for j in 3:
			var cart := _part(self, "Cart", 0)
			cart.name = "Cart%d_%d" % [i, j]
			train.append(cart)
		_trains.append(train)
	_trucks = field.vehicles
	for truck in _trucks:
		_part(truck, "Service", 0)
	_paint.shader = preload("res://scenery/harbor/paint.gdshader")
	_buses = _fleet("Buses", Vehicles.new().bus(), _lanes.size() * 2)
	_cars = _fleet("Cars", Vehicles.new().patrol(), _lanes.size() * CAR_SLOTS.size())
	_buses.material_override = _paint
	_cars.material_override = _paint
	var extra := _lanes.size() - _trains.size()
	_tugs = _fleet("Tugs", _meshes.Tug, extra)
	_carts = _fleet("Carts", _meshes.Cart, extra * 3)
	_vans = _fleet("Trucks", _meshes.Service, extra * 2)


func set_night(on: bool) -> void:
	stands.finish.set_shader_parameter("night", on)
	for mat in _surfaces:
		mat.set_shader_parameter("night", on)
	_paint.set_shader_parameter("night", float(on))


func _fleet(label: String, mesh: Mesh, count: int) -> Fleet:
	var batch := Fleet.new()
	batch.name = label
	batch.visibility_range_end = 3500
	batch.poses.resize(count)
	batch.multimesh = MultiMesh.new()
	batch.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	batch.multimesh.mesh = mesh
	batch.multimesh.instance_count = count
	add_child(batch)
	return batch


func _part(parent: Node3D, label: String, height: float) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.name = label
	part.mesh = _meshes[label]
	part.position.y = height
	part.visibility_range_end = 3500
	parent.add_child(part)
	return part


func _concourse(a: Vector2, b: Vector2, half_width: float, start: float,
		parked: Array, gates := []) -> void:
	var count := roundi(a.distance_to(b) / 7.0)
	var normal := -a.direction_to(b).orthogonal() * signf(half_width)
	var face := Vector2(6035.21, 18998.73) + a * 7.2457 + normal * absf(half_width)
	var along := (b - a) * 7.2457
	stands.row(face, along, normal, count, parked)
	_apron_strip(face, along, normal, count, start, not gates.is_empty())
	for index: int in gates:
		var point := face + along * ((index + 0.5) / count)
		var bridge := Node3D.new()
		bridge.name = "Bridge%d" % _bridges.size()
		add_child(bridge)
		bridge.position = Vector3(point.x, 0, point.y)
		bridge.rotation.y = atan2(normal.x, normal.y)
		_part(bridge, "Walkway", 8.86).position.z = 7.5
		_part(bridge, "Sleeve", 8.7)
		_part(bridge, "Cab", 8.6)
		_bridges.append(bridge)
	# A rounded service lane under the elevated gate arms. Vehicles sample
	# distances, not equal angles, so trailers follow the tug around bends.
	var path := Curve3D.new()
	var tangent := along.normalized()
	# Stay inside the moving bridge wheels on the two transfer lanes.
	var outer := 12.0 if not gates.is_empty() else 16.0
	for corner: Vector2 in [Vector2(0, 4), Vector2(1, 4), Vector2(1, outer), Vector2(0, outer), Vector2(0, 4)]:
		var p := face + along * corner.x + normal * corner.y
		p += tangent * (start if corner.x == 0 else -35.0)
		var handle := tangent * (outer - 4.0) * (2.0 / 3.0 if corner.y == 4 else -2.0 / 3.0)
		var h := Vector3(handle.x, 0, handle.y)
		path.add_point(Vector3(p.x, 4.1, p.y), -h, h)
	_lanes.append(path)


# Follow the same face and gate pitch as the vehicles and parked aircraft.
# Stop at the terminal ring instead of painting through adjacent concourses.
func _apron_strip(face: Vector2, along: Vector2, normal: Vector2, count: int, start: float, active: bool) -> void:
	var strip := MeshInstance3D.new()
	var shape := PlaneMesh.new()
	var inset := start - 24.0
	shape.size = Vector2(along.length() - inset, 78)
	var material := ShaderMaterial.new()
	material.shader = preload("res://scenery/airport/apron/ramp.gdshader")
	material.set_shader_parameter("grain", preload("res://scenery/terrain/micro.png"))
	material.set_shader_parameter("spacing", along.length() / count)
	material.set_shader_parameter("outer", 12.0 if active else 16.0)
	var direction := signf(normal.cross(along))
	material.set_shader_parameter("origin", -direction * (along.length() + inset) * 0.5)
	_surfaces.append(material)
	shape.material = material
	strip.mesh = shape
	strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(strip)
	var center := face + along.normalized() * (along.length() + inset) * 0.5 + normal * 39
	strip.position = Vector3(center.x, 4.04, center.y)
	strip.rotation.y = atan2(normal.x, normal.y)


func _drive(lane: Curve3D, distance: float) -> Transform3D:
	var length := lane.get_baked_length()
	var point := lane.sample_baked(fposmod(distance, length))
	var ahead := lane.sample_baked(fposmod(distance + 0.8, length))
	return Transform3D(Basis.looking_at(ahead - point), point)


func advance(schedule: float, day: bool) -> void:
	for i in _jets.size():
		var time := fposmod(schedule + 61.0 * i, LEG * 2)
		var outbound := time < LEG
		var leg := fmod(time, LEG)
		var origin := _bridges[i if outbound else i + 2]
		var destination := _bridges[i + 2 if outbound else i]
		_extend(origin, 1.0 - smoothstep(9, 20, leg) if day else 0.0)
		_extend(destination, smoothstep(109, 119, leg) if day else 0.0)
		_jets[i].visible = day
		if day:
			_transfer(_jets[i], origin.transform, destination.transform, leg)
	_traffic(schedule)


func _traffic(schedule: float) -> void:
	for i in _lanes.size():
		var lane := _lanes[i]
		var length := lane.get_baked_length()
		# One pace per lane prevents overtaking. Leave the ninth slot
		# empty so the last cart has room on even the shortest loop.
		var step := length / 9.0
		var distance := fposmod(schedule * (4.1 + i * 0.17) + i * 53, length)
		var extra := i - _trains.size()
		if extra < 0:
			# Preserve the two original 144-second service circuits.
			distance = fposmod(schedule, 144.0) * length / 144.0
			for j in _trains[i].size():
				_trains[i][j].transform = _drive(lane, distance - j * 3.75)
			for j in 2:
				_trucks[2 * i + j].transform = _drive(lane, distance + (j + 1) * length / 3.0)
		else:
			_tugs.place(extra, _drive(lane, distance))
			for j in 3:
				_carts.place(3 * extra + j, _drive(lane, distance - (j + 1) * 3.75))
			for j in 2:
				_vans.place(2 * extra + j, _drive(lane, distance + (j + 1) * length / 3.0))
		_buses.place(2 * i, _drive(lane, distance + step))
		_buses.place(2 * i + 1, _drive(lane, distance + 5 * step))
		for j in CAR_SLOTS.size():
			_cars.place(CAR_SLOTS.size() * i + j, _drive(lane, distance + CAR_SLOTS[j] * step))


func _extend(bridge: Node3D, fraction: float) -> void:
	var reach := lerpf(15.0, 28.0, fraction)
	bridge.get_node("Cab").position.z = reach
	bridge.get_node("Sleeve").position.z = reach - 7.5


func _transfer(jet: Node3D, origin: Transform3D, destination: Transform3D, time: float) -> void:
	var start := origin * STAND
	var finish := destination * STAND
	# First align with the apron edge; aiming directly at the far gate
	# during pushback would force the nose through a very tight turn.
	var direction := origin.basis.x * signf(origin.basis.x.dot(finish - start))
	var staging := start + origin.basis.z * 78 - direction * 39
	var heading: Vector3
	if time < 40:
		# Reverse into a curved pushback. The last tangent is opposite the
		# taxi direction so the nose stays aligned as the gear changes sign.
		var t := smoothstep(22, 40, time)
		var lead := start + origin.basis.z * 48
		var turn := staging + direction * 38
		jet.position = start.bezier_interpolate(lead, turn, staging, t)
		heading = -start.bezier_derivative(lead, turn, staging, t)
	else:
		var t := smoothstep(40, 108, time)
		var lead := staging + direction * 124
		var turn := finish + destination.basis.z * 110
		jet.position = staging.bezier_interpolate(lead, turn, finish, t)
		heading = staging.bezier_derivative(lead, turn, finish, t)
	jet.rotation.y = atan2(-heading.x, -heading.z)
