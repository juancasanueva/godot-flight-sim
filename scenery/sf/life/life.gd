extends Node3D
## What moves around San Francisco: cable cars, the historic streetcars of the
## F line, Muni Metro, BART and Caltrain, regattas in the Bay, and the sea
## lions of Pier 39, beside the palms of its avenues. Every pose is a function of the clock alone, so replays
## and photographs find each of them where it was. None of it has contact.

const Geo := preload("res://scenery/sf/geo.gd")
const Kit := preload("res://scenery/paris/life/kit.gd")
const Models := preload("res://models/sf/life.glb")
const PACK := preload("res://scenery/sf/life/rails.res")
const Elevated := preload("res://scenery/nyc/life/elevated.gd")
const Palm := preload("res://scenery/sf/life/palm.gd")
const Yachts := preload("res://scenery/life/models.gd")
const STATION := 12.0
const SIDE := Geo.WIDTH / 4.0

## Models of a train, its length, car spacing, speed, headway and range.
const SERVICES := {
	-1: [["CableCar"], 1, 8.6, 4.2, 420.0, 2600.0],
	0: [["StreetcarGreen", "StreetcarYellow", "StreetcarRed"], 1, 14.2, 8.0, 900.0, 3200.0],
	1: [["MetroCar"], 2, 23.4, 11.0, 1900.0, 4200.0],
	2: [["BartCar"], 8, 21.4, 24.0, 5200.0, 7000.0],
	3: [["CaltrainCar"], 6, 25.2, 25.0, 11000.0, 7000.0],
}
# Fleets of small boats: centre, half length and width of the course, count.
const REGATTAS := [[-122.4350, 37.8180, 1500.0, 520.0, 16], [-122.3420, 37.8480, 1300.0, 700.0, 14],
	[-122.4080, 37.8450, 900.0, 600.0, 9], [-122.3560, 37.7650, 1100.0, 500.0, 10], [-122.4630, 37.8440, 640.0, 420.0, 8]]
const RAFTS := [-122.41155, 37.81075, 12] # K Dock, west of Pier 39.
const SAILS := [Color.WHITE, Color(1.0, 0.97, 0.92), Color(0.93, 0.35, 0.26), Color.WHITE, Color(0.35, 0.55, 0.85), Color(1.0, 0.82, 0.32)]

var paint := ShaderMaterial.new()
## Each train: service, line, head start, its cars and the cab of a BART train.
var trains: Array = []
var lines: Array = PACK.get_meta("lines")
var regattas: Array = []


func setup(bay: Node3D) -> void:
	name = "Life"
	paint.shader = preload("res://scenery/harbor/paint.gdshader")
	var kit := Models.instantiate()
	var parts := {}
	for part: MeshInstance3D in kit.get_children():
		var mesh := Kit.repaint(part.mesh)
		mesh.surface_set_material(0, paint)
		parts[str(part.name)] = mesh
	kit.free()
	for batch in [["beds", "TrackBed", 4200.0], ["spans", "Viaduct", 6000.0], ["piers", "ViaductPier", 5000.0]]:
		var cells: Dictionary = PACK.get_meta(batch[0])
		for key: Vector2i in cells:
			var origin := Geo.BOUNDS.position + Vector2(key) * SIDE
			_batch(bay, cells[key], parts[batch[1]], Vector3(origin.x, 0, origin.y), batch[2])
	for i in lines.size():
		var service: Array = SERVICES[lines[i][0]]
		var length: float = (lines[i][1].size() - 1) * STATION
		if length < service[1] * service[2] * 2.5:
			continue
		var count := maxi(1, roundi(length / service[4]))
		for k in count:
			var consist: Array = service[0]
			var mesh: Mesh = parts[consist[(i + k) % consist.size()]]
			var cars := MultiMeshInstance3D.new()
			cars.multimesh = MultiMesh.new()
			cars.multimesh.transform_format = MultiMesh.TRANSFORM_3D
			cars.multimesh.mesh = mesh
			cars.multimesh.instance_count = service[1]
			cars.custom_aabb = AABB(Vector3.ONE * -120.0, Vector3.ONE * 240.0)
			cars.visible = false
			add_child(cars)
			var nose: MeshInstance3D = null
			if lines[i][0] == 2: # The cab takes the place of the first car.
				nose = MeshInstance3D.new()
				nose.mesh = parts.BartNose
				cars.add_child(nose)
			trains.append([service, lines[i][1], (k + fposmod(i * 0.618, 1.0)) / count, cars, nose])
	_regattas()
	_sea_lions(bay, parts)
	_palms(bay)
	seek(0.0)


func _batch(bay: Node3D, rows: PackedFloat32Array, mesh: Mesh, at: Vector3, reach: float) -> void:
	var group := MultiMeshInstance3D.new()
	group.multimesh = MultiMesh.new()
	group.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	group.multimesh.mesh = mesh
	group.multimesh.instance_count = rows.size() / 12
	group.multimesh.buffer = rows
	group.position = at
	group.visibility_range_end = reach
	group.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(group)
	bay.register_scenery(group)


func _regattas() -> void:
	for i in REGATTAS.size():
		var course: Array = REGATTAS[i]
		var boats := MultiMeshInstance3D.new()
		boats.multimesh = MultiMesh.new()
		boats.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		boats.multimesh.use_colors = true
		boats.multimesh.mesh = Yachts.new().cutter(Color.WHITE)
		boats.multimesh.instance_count = course[4]
		for k: int in course[4]:
			boats.multimesh.set_instance_color(k, SAILS[(i * 5 + k * 7) % SAILS.size()])
		boats.material_override = paint
		var at := Geo.project(course[0], course[1])
		boats.position = Vector3(at.x, 0, at.y)
		boats.custom_aabb = AABB(Vector3(-course[2], -4, -course[2]) * 1.2, Vector3(course[2] * 2.0, 30, course[2] * 2.0) * 1.2)
		boats.visibility_range_end = 9000.0
		boats.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(boats)
		regattas.append([course, boats, i])


func _sea_lions(bay: Node3D, parts: Dictionary) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 39
	var home := Geo.project(RAFTS[0], RAFTS[1])
	var axis := Vector2.from_angle(deg_to_rad(66.0))
	var rafts := PackedFloat32Array()
	var lions := PackedFloat32Array()
	for i: int in RAFTS[2]:
		var at := axis * (i % 6 - 2.5) * 4.6 + axis.orthogonal() * (i / 6 - 0.5) * 6.2
		_put(rafts, Vector3(at.x, 0, at.y), Basis(Vector3.UP, -axis.angle()))
		for k in rng.randi_range(4, 8):
			var spot := at + axis * rng.randf_range(-1.5, 1.5) + axis.orthogonal() * rng.randf_range(-1.1, 1.1)
			_put(lions, Vector3(spot.x, 0.42, spot.y), Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.8, 1.25)))
	_batch(bay, rafts, parts.Raft, Vector3(home.x, 0, home.y), 2500.0)
	_batch(bay, lions, parts.SeaLion, Vector3(home.x, 0, home.y), 1400.0)


# Stout date palms, a cell at a time: close, middling and far away.
func _palms(bay: Node3D) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1998
	var cells := {}
	for p: Vector3 in PACK.get_meta("palms"):
		cells.get_or_add(Vector2i((Vector2(p.x, p.z) / SIDE).floor()), []).append(p)
	var bark := ShaderMaterial.new()
	bark.shader = preload("res://scenery/sf/life/palm.gdshader")
	var levels := [Palm.mesh(0, bark), Palm.mesh(1, bark), Palm.mesh(2, bark)]
	for cell: Vector2i in cells:
		var origin := Vector3((cell.x + 0.5) * SIDE, 0, (cell.y + 0.5) * SIDE)
		var rows := PackedFloat32Array()
		for p: Vector3 in cells[cell]:
			var size := rng.randf_range(0.85, 1.15)
			_put(rows, p - origin, Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(1.0, rng.randf_range(0.85, 1.25), 1.0) * size))
		for level in 3:
			var batch := MultiMeshInstance3D.new()
			batch.multimesh = MultiMesh.new()
			batch.multimesh.transform_format = MultiMesh.TRANSFORM_3D
			batch.multimesh.mesh = levels[level]
			batch.multimesh.instance_count = cells[cell].size()
			batch.multimesh.buffer = rows
			batch.position = origin
			batch.visibility_range_begin = [0.0, 500.0, 1300.0][level]
			batch.visibility_range_end = [500.0, 1300.0, 4200.0][level]
			batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if level == 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(batch)
			if level == 2:
				bay.register_scenery(batch)


static func _put(rows: PackedFloat32Array, at: Vector3, frame: Basis) -> void:
	rows.append_array(PackedFloat32Array([frame.x.x, frame.y.x, frame.z.x, at.x,
			frame.x.y, frame.y.y, frame.z.y, at.y, frame.x.z, frame.y.z, frame.z.z, at.z]))


func seek(seconds: float) -> void:
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	var eye := camera.global_position if camera else Vector3.ZERO
	for train: Array in trains:
		var service: Array = train[0]
		var cars: MultiMeshInstance3D = train[3]
		var middle := Elevated.along(train[1], _head(train, seconds) - service[1] * service[2] * 0.5)
		cars.visible = camera == null or middle.distance_squared_to(eye) < service[5] * service[5]
		if not cars.visible:
			continue
		cars.position = middle
		for c: int in service[1]:
			var pose := car_pose(train, c, seconds)
			if pose.basis.x != Vector3.ZERO:
				pose.origin -= middle
			if c == 0 and train[4]:
				train[4].transform = pose
				train[4].visible = pose.basis.x != Vector3.ZERO
				pose = Transform3D(Basis.IDENTITY.scaled(Vector3.ZERO), Vector3.ZERO)
			cars.multimesh.set_instance_transform(c, pose)
	for regatta: Array in regattas:
		var course: Array = regatta[0]
		var boats: MultiMeshInstance3D = regatta[1]
		if camera and boats.global_position.distance_to(eye) > 11000.0:
			continue
		for k: int in course[4]:
			boats.multimesh.set_instance_transform(k, _sail(course, regatta[2] * 31 + k, seconds))


# Metres of line behind the front of a train, which enters at one end of its
# line and leaves whole at the other.
static func _head(train: Array, seconds: float) -> float:
	var service: Array = train[0]
	var run: float = (train[1].size() - 1) * STATION + service[1] * service[2]
	return fposmod(train[2] * run + seconds * service[3], run)


## Where a car stands in the world. Beyond the ends of its line it has no size.
static func car_pose(train: Array, index: int, seconds: float) -> Transform3D:
	var line: PackedVector3Array = train[1]
	var car: float = train[0][2]
	var front := _head(train, seconds) - index * car
	var back := front - car + 0.9
	var a := Elevated.along(line, front)
	var b := Elevated.along(line, back)
	if back > 0.0 and front < (line.size() - 1) * STATION and a.distance_squared_to(b) > 1.0:
		return Transform3D(Basis.looking_at(a - b), (a + b) * 0.5)
	return Transform3D(Basis.IDENTITY.scaled(Vector3.ZERO), Vector3.ZERO)


## Where a boat of a regatta sails in the world.
static func boat_pose(regatta: Array, index: int, seconds: float) -> Transform3D:
	var pose := _sail(regatta[0], regatta[2] * 31 + index, seconds)
	pose.origin += regatta[1].position
	return pose


# Beating up one side of a long oval and running down the other, heeling.
static func _sail(course: Array, seed_value: int, seconds: float) -> Transform3D:
	var lane := 0.45 + 0.55 * fposmod(seed_value * 0.618, 1.0)
	var pace: float = 4.6 / (course[2] * lane)
	var at: float = fposmod(seed_value * 0.377, 1.0) * TAU + seconds * pace
	var place := func(t: float) -> Vector2:
		return Vector2(cos(t) * course[2] * lane, sin(t) * course[3] * lane + 34.0 * sin(t * 9.0 + seed_value))
	var here: Vector2 = place.call(at)
	var way: Vector2 = (place.call(at + 0.004) - here).normalized()
	var heel := 0.20 + 0.05 * sin(seconds * 0.7 + seed_value)
	var frame := Basis(Vector3.UP, atan2(-way.x, -way.y)) * Basis(Vector3.BACK, heel * signf(sin(at * 9.0 + seed_value)))
	return Transform3D(frame.scaled(Vector3.ONE * (0.55 + 0.35 * lane)), Vector3(here.x, 0.15 * sin(seconds * 0.9 + seed_value), here.y))


func set_night(amount: float) -> void:
	paint.set_shader_parameter("night", amount)
