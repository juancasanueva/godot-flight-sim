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
	# Ask for the poses themselves: a headless multimesh keeps no transforms.
	var running := {}
	var drawn := {}
	for train: Array in life.trains:
		var kind: int = Life.SERVICES.find_key(train[0])
		running[kind] = running.get(kind, 0) + 1
		var line: PackedVector3Array = train[1]
		for now in [20.0, 500.0, 7300.0]:
			var ahead := Vector3.INF
			for c: int in train[0][1]:
				var pose := Life.car_pose(train, c, now)
				if pose.basis.x == Vector3.ZERO:
					ahead = Vector3.INF
					continue # Still beyond the end of its line.
				drawn[kind] = drawn.get(kind, 0) + 1
				var p := pose.origin
				var away := INF
				for i in range(1, line.size()):
					away = minf(away, Geometry3D.get_closest_point_to_segment(p, line[i - 1], line[i]).distance_to(p))
				check(away < 3.5, "A car of service %d left its track by %.1f m" % [kind, away])
				check(p.y > bay.height_at(p.x, p.z) - 1.5, "A car of service %d is buried at %s" % [kind, p])
				if ahead != Vector3.INF:
					var gap := ahead.distance_to(p)
					check(gap > train[0][2] * 0.75 and gap < train[0][2] + 1.0, # Chords shorten on a curve.
							 "Cars of service %d stand %.1f m apart" % [kind, gap])
				ahead = p
	life.seek(500.0)
	var cabs := 0
	for train: Array in life.trains:
		if train[4] and train[4].visible:
			cabs += 1
			var at: Vector3 = train[3].position + train[4].position
			check(at.distance_to(Life.car_pose(train, 0, 500.0).origin) < 0.1, "The cab leads its train")
	check(cabs >= 10, "%d BART cabs" % cabs)
	for service in Life.SERVICES:
		check(running.get(service, 0) >= 10, "Service %d runs %d trains" % [service, running.get(service, 0)])
		check(drawn.get(service, 0) >= running.get(service, 0), "Service %d draws only %d cars" % [service, drawn.get(service, 0)])
	# The famous corners.
	for spot in [["Hyde Street", -1, -122.4198, 37.8030], ["California Street", -1, -122.4100, 37.7918], ["Embarcadero", 0, -122.4000, 37.8019]]:
		var at := Geo.project(spot[2], spot[3])
		var near := INF
		for line: Array in life.lines:
			if line[0] == spot[1]:
				for p: Vector3 in line[1]:
					near = minf(near, Vector2(p.x, p.z).distance_to(at))
		check(near < 40.0, "%s has its track: %.0f m away" % [spot[0], near])
	var boats := 0
	var berths := {}
	for regatta: Array in life.regattas:
		boats += regatta[1].multimesh.instance_count
		for k: int in regatta[0][4]:
			for now in range(0, 7200, 60):
				var p := Life.boat_pose(regatta, k, now).origin
				if now == 0:
					berths[p.round()] = true
				check(bay.height_at(p.x, p.z) == 0.0, "Boat %d of regatta %d runs aground at %s" % [k, regatta[2], Geo.lon_lat(Vector2(p.x, p.z))])
	check(boats == 57 and berths.size() == boats, "%d boats in %d places" % [boats, berths.size()])
	var home := Geo.project(Life.RAFTS[0], Life.RAFTS[1])
	check(bay.height_at(home.x, home.y) == 0.0, "The sea lions' rafts float")
	var palms: PackedVector3Array = Life.PACK.get_meta("palms")
	check(palms.size() > 500, "%d palms" % palms.size())
	for p in palms:
		check(bay.height_at(p.x, p.z) > 0.5 and absf(bay.height_at(p.x, p.z) - p.y) < 1.5, "A palm stands on the ground at %s" % p)
	# Replays and photographs seek back and forth.
	var before := []
	for train: Array in life.trains:
		before.append(train[3].position)
	life.seek(9000.0)
	var moved := 0
	for i in life.trains.size():
		moved += int(life.trains[i][3].position.distance_to(before[i]) > 1.0)
	check(moved > life.trains.size() * 0.9, "Only %d trains run" % moved)
	life.seek(500.0)
	for i in life.trains.size():
		check(life.trains[i][3].position.is_equal_approx(before[i]), "The same clock gives the same scene")
	print("SF life: ", "FAILED" if failed else "ok", " ", running, ", ", palms.size(), " palms")
	quit(int(failed))
