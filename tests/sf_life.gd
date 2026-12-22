extends SceneTree
## The Bay's trains, regattas, sea lions and palms: on their tracks, on the
## water or on dry land, and a function of the clock alone.

const Bay := preload("res://scenery/bay.gd")
const Geo := preload("res://scenery/sf/geo.gd")
const Life := preload("res://scenery/sf/life/life.gd")

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _initialize() -> void:
	var bay := Bay.new()
	root.add_child(bay)
	await process_frame
	var life: Life = bay.life
	check(life != null, "The Bay has its life")
	life.seek(500.0)
	var running := {}
	var poses := []
	for train: Array in life.trains:
		var kind: int = Life.SERVICES.find_key(train[0])
		running[kind] = running.get(kind, 0) + 1
		var cars: MultiMeshInstance3D = train[3]
		var line: PackedVector3Array = train[1]
		for c in cars.multimesh.instance_count:
			var pose := cars.multimesh.get_instance_transform(c)
			poses.append(cars.position + pose.origin)
			if pose.basis.determinant() < 0.5:
				continue # Still beyond the end of its line.
			var p := cars.position + pose.origin
			var away := INF
			for i in range(1, line.size()):
				away = minf(away, Geometry3D.get_closest_point_to_segment(p, line[i - 1], line[i]).distance_to(p))
			check(away < 2.5, "A car of service %d left its track by %.1f m" % [kind, away])
			check(p.y > bay.height_at(p.x, p.z) - 1.5, "A car of service %d is buried at %s" % [kind, p])
	for service in Life.SERVICES:
		check(running.get(service, 0) >= 10, "Service %d runs %d trains" % [service, running.get(service, 0)])
	# The famous corners.
	for spot in [["Hyde Street", -1, -122.4198, 37.8030], ["California Street", -1, -122.4100, 37.7918], ["Embarcadero", 0, -122.4000, 37.8019]]:
		var at := Geo.project(spot[2], spot[3])
		var near := INF
		for line: Array in life.lines:
			if line[0] == spot[1]:
				for p: Vector3 in line[1]:
					near = minf(near, Vector2(p.x, p.z).distance_to(at))
		check(near < 40.0, "%s has its track: %.0f m away" % [spot[0], near])
	var fleet := []
	for regatta: Array in life.regattas:
		var boats: MultiMeshInstance3D = regatta[1]
		for k in boats.multimesh.instance_count:
			var p := boats.position + boats.multimesh.get_instance_transform(k).origin
			fleet.append(p)
			check(bay.height_at(p.x, p.z) == 0.0, "Boat %d of regatta %d sails on water at %s" % [k, regatta[2], Geo.lon_lat(Vector2(p.x, p.z))])
	check(fleet.size() == 57, "Fleet of %d" % fleet.size())
	for hour in 12:
		life.seek(hour * 611.0)
		for regatta: Array in life.regattas:
			for k in regatta[1].multimesh.instance_count:
				var p: Vector3 = regatta[1].position + regatta[1].multimesh.get_instance_transform(k).origin
				check(bay.height_at(p.x, p.z) == 0.0, "Boat %d of regatta %d runs aground at %s" % [k, regatta[2], Geo.lon_lat(Vector2(p.x, p.z))])
	var home := Geo.project(Life.RAFTS[0], Life.RAFTS[1])
	check(bay.height_at(home.x, home.y) == 0.0, "The sea lions' rafts float")
	var palms: PackedVector3Array = Life.PACK.get_meta("palms")
	check(palms.size() > 500, "%d palms" % palms.size())
	for p in palms:
		check(bay.height_at(p.x, p.z) > 0.5 and absf(bay.height_at(p.x, p.z) - p.y) < 1.5, "A palm stands on the ground at %s" % p)
	# Replays and photographs seek back and forth.
	life.seek(9000.0)
	life.seek(500.0)
	var index := 0
	var same := true
	for train: Array in life.trains:
		for c in train[3].multimesh.instance_count:
			same = same and poses[index].is_equal_approx(train[3].position + train[3].multimesh.get_instance_transform(c).origin)
			index += 1
	index = 0
	for regatta: Array in life.regattas:
		for k in regatta[1].multimesh.instance_count:
			same = same and fleet[index].is_equal_approx(regatta[1].position + regatta[1].multimesh.get_instance_transform(k).origin)
			index += 1
	check(same, "The same clock gives the same scene")
	print("SF life: ", "FAILED" if failed else "ok", " ", running, ", ", palms.size(), " palms")
	quit(int(failed))
