extends Node3D
## Two staggered transfers between the northwest concourses. Local +Z points
## out across each stand; a parked commuter faces the terminal along -Z.

const KIT := preload("res://scenery/airport/apron/kit.glb")
const LEG := 120.0
const STAND := Vector3(4, 7.6, 40)

var _meshes: Dictionary[StringName, Mesh] = {}
var _bridges: Array[Node3D] = []
var _jets: Array[Node3D] = []
var _lanes: Array[Curve3D] = []
var _trains: Array[Array] = []
var _trucks: Array[Node3D] = []


func setup(field: Node3D) -> void:
	var kit := KIT.instantiate()
	for part: MeshInstance3D in kit.get_children():
		_meshes[part.name] = part.mesh
	kit.free()
	for label in ["Lounges", "Workshops"]:
		_part(self, label, 4.0).visibility_range_end = 2100
	# Match apron() and active_gates in build.py; coordinates are in the
	# same 800-unit reference aerial, not latitude and longitude.
	_concourse(Vector2(275, 461), Vector2(294, 416), -21.5, 7, [2, 5])
	_concourse(Vector2(248, 489), Vector2(193, 460), 20.5, 9, [3, 7])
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


func _part(parent: Node3D, label: String, height: float) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.name = label
	part.mesh = _meshes[label]
	part.position.y = height
	part.visibility_range_end = 3500
	parent.add_child(part)
	return part


func _concourse(a: Vector2, b: Vector2, half_width: float, count: int, gates: Array) -> void:
	var normal := -a.direction_to(b).orthogonal() * signf(half_width)
	var face := Vector2(6035.21, 18998.73) + a * 7.2457 + normal * absf(half_width)
	var along := (b - a) * 7.2457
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
	# Leave the tower foundation and terminal ring outside the turnaround.
	var start := 126.0 if half_width < 0 else 78.0
	for corner: Vector2 in [Vector2(0, 4), Vector2(1, 4), Vector2(1, 12), Vector2(0, 12), Vector2(0, 4)]:
		var p := face + along * corner.x + normal * corner.y
		p += tangent * (start if corner.x == 0 else -35.0)
		var handle := tangent * (5.33 if corner.y == 4 else -5.33)
		var h := Vector3(handle.x, 0, handle.y)
		path.add_point(Vector3(p.x, 4.1, p.y), -h, h)
	_lanes.append(path)


func _drive(body: Node3D, lane: Curve3D, distance: float) -> void:
	var length := lane.get_baked_length()
	body.position = lane.sample_baked(fposmod(distance, length))
	var ahead := lane.sample_baked(fposmod(distance + 0.8, length))
	body.rotation.y = atan2(body.position.x - ahead.x, body.position.z - ahead.z)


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
		var lane := _lanes[i]
		var distance := fposmod(schedule, 144.0) * lane.get_baked_length() / 144.0
		for j in _trains[i].size():
			_drive(_trains[i][j], lane, distance - j * 3.75)
		for j in 2:
			_drive(_trucks[2 * i + j], lane, distance + (j + 1) * lane.get_baked_length() / 3.0)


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
