extends Node3D
## The elevated railways on their steel viaducts, laid out by the survey
## (scenery/nyc/city/rails.gd), and the trains that run along them.

const Rails := preload("res://scenery/nyc/city/rails.gd")
const Geo := preload("res://scenery/nyc/geo.gd")
const PACK := "res://scenery/nyc/terrain/rails.res"
const CARS := 8
const CAR := 18.4
const SPEED := 15.0
const HEADWAY := 3400.0 # Metres between trains on one track.
const SIGHT := 6000.0

## Each train: its line, head start and cars.
var trains: Array = []
var lines: Array


func setup(_bay: Node3D, parts: Dictionary) -> void:
	name = "Elevated"
	if not ResourceLoader.exists(PACK):
		return
	var pack: Resource = load(PACK)
	lines = pack.get_meta("lines")
	var spans: Dictionary = pack.get_meta("spans")
	var legs: Dictionary = pack.get_meta("legs")
	for batch in [["Spans", spans, parts.TrackSpan, 5200.0], ["Legs", legs, parts.TrackLeg, 3600.0]]:
		for key: Vector2i in batch[1]:
			_batch("%s_%d_%d" % [batch[0], key.x, key.y], key, batch[1][key], batch[2], batch[3])
	for i in lines.size():
		var length: float = (lines[i].size() - 1) * Rails.STATION
		if length < 1500.0:
			continue
		var count := maxi(1, roundi(length / HEADWAY))
		for k in count:
			var cars := MultiMeshInstance3D.new()
			cars.multimesh = MultiMesh.new()
			cars.multimesh.transform_format = MultiMesh.TRANSFORM_3D
			cars.multimesh.mesh = parts.SubwayCar
			cars.multimesh.instance_count = CARS
			cars.custom_aabb = AABB(Vector3.ONE * -160.0, Vector3.ONE * 320.0)
			cars.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			cars.visible = false
			add_child(cars)
			trains.append([i, (k + fposmod(i * 0.618, 1.0)) / count, cars])


func _batch(label: String, key: Vector2i, rows: PackedFloat32Array, mesh: Mesh, reach: float) -> void:
	var group := MultiMeshInstance3D.new()
	group.name = label
	group.multimesh = MultiMesh.new()
	group.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	group.multimesh.mesh = mesh
	group.multimesh.instance_count = rows.size() / 12
	group.multimesh.buffer = rows
	var origin := Geo.BOUNDS.position + Vector2(key) * Rails.SIDE
	group.position = Vector3(origin.x, 0, origin.y)
	group.visibility_range_end = reach
	group.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(group)


## Rail level under a point of a line, held at its ends.
static func along(line: PackedVector3Array, metres: float) -> Vector3:
	var at := clampf(metres / Rails.STATION, 0.0, line.size() - 1.0)
	var i := mini(int(at), line.size() - 2)
	return line[i].lerp(line[i + 1], at - i)


func seek(seconds: float) -> void:
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	var eye := camera.global_position if camera else Vector3.ZERO
	for train: Array in trains:
		var line: PackedVector3Array = lines[train[0]]
		var length: float = (line.size() - 1) * Rails.STATION
		# A train leaves the tunnel at one portal and enters the other whole.
		var run := length + CARS * CAR
		var head := fposmod(train[1] * run + seconds * SPEED, run)
		var cars: MultiMeshInstance3D = train[2]
		var middle := along(line, head - CARS * CAR * 0.5)
		cars.visible = camera == null or middle.distance_squared_to(eye) < SIGHT * SIGHT
		if not cars.visible:
			continue
		cars.position = middle
		for c in CARS:
			var front := head - c * CAR
			var back := front - CAR + 1.0
			var a := along(line, front)
			var b := along(line, back)
			var pose := Transform3D(Basis.IDENTITY.scaled(Vector3.ZERO), Vector3.ZERO)
			if back > 0.0 and front < length and a.distance_squared_to(b) > 1.0:
				pose = Transform3D(Basis.looking_at(a - b), (a + b) * 0.5 - middle)
			cars.multimesh.set_instance_transform(c, pose)
