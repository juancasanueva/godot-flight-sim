extends SceneTree
## Exercise the same segment and clock interface as the live cannon and replay.
const RangeScene := preload("res://flight/gunnery/range.gd")
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var course := RangeScene.new()
	root.add_child(course)
	course.reset()
	var entry := RangeScene.ORIGIN
	var deck := preload("res://flight/deck.gd").new(true)
	var clear := true
	for distance in range(0, 19001, 50):
		var point := entry + Vector3.UP * 30 + Vector3.FORWARD * distance
		if deck.nearby(point) or point.z > 19000:
			clear = false
	check(clear and entry.x > 0, "Bay range and runout stay clear of both gear zones")
	var drones := 0
	var distant := 0
	var banshee := ResourceLoader.exists("res://models/range/banshee.glb")
	check(banshee and ResourceLoader.exists("res://models/range/tanks.glb")
		and ResourceLoader.exists("res://models/range/t-22.glb"),
		"A clean checkout includes all three range models")
	for i in [1, 7]:
		var ship := course.targets[i]
		var bounds := ship.mesh.get_aabb()
		check(ship.kind == RangeScene.SHIP and ship.mesh == course.targets[1].mesh
			and ship.mesh.resource_name == "T-22", "Both patrols share the T-22")
		check(bounds.size.z > 96 and bounds.size.z < 99 and bounds.size.x < 12
			and bounds.position.y < -3 and bounds.end.y > 25, "T-22 sits at its model waterline")
		check(ship.fire.position.y >= 3 and ship.fire.position.y <= 5, "T-22 fire starts at deck height")
		for surface in ship.mesh.get_surface_count():
			check(ship.get_active_material(surface).get_shader_parameter("livery") is Texture2D,
				"T-22 parts retain their textures")
		var frame := ship.pose(ship.crossing)
		var bow := frame * Vector3(0, 2, -46)
		check(course.trace(bow + Vector3.BACK * 12, bow + Vector3.FORWARD * 12,
			ship.crossing).get("target_id") == i, "Moving T-22 bow takes hits")
		var clear_water := frame * Vector3(0, 2, -52)
		check(course.trace(clear_water + Vector3.BACK * 12, clear_water + Vector3.FORWARD * 12,
			ship.crossing).is_empty(), "Beyond the bow is clear")
	for drone in course.targets:
		if drone.kind != RangeScene.DRONE:
			continue
		drones += 1
		if entry.z - drone.station.z > 8100:
			distant += 1
		var altitude := drone.station.y
		check(altitude >= 850, "Air targets patrol well above the water")
		if banshee:
			check(drone.mesh.surface_get_array_len(0) > 5000 and drone.mesh == course.targets[2].mesh
				and drone.get_active_material(0).get_shader_parameter("livery") is Texture2D,
				"All drones share the textured Banshee mesh")
		var pass_point := drone.pose(drone.crossing).origin
		check(course.trace(pass_point + Vector3.BACK * 20, pass_point + Vector3.FORWARD * 20,
			drone.crossing).get("target_id") == drone.get_index(), "Each airborne target takes hits")
		for second in 30:
			check(absf(drone.pose(second).origin.y - altitude) <= 10,
				"Drone maintains its air-to-air altitude band")
	check(drones == 15 and course.total() == 22, "Fifteen air and seven surface targets")
	check(distant == 10, "Ten new drone patrols beyond the original 8.1 km group")
	if ResourceLoader.exists("res://models/range/tanks.glb"):
		for i in [4, 5]:
			var tank := course.targets[i]
			var variant := "T-62" if i == 4 else "T-72"
			check(tank.mesh.resource_name == variant and tank.mesh.get_surface_count() >= 5,
				variant + " has separate pontoon, hull, tracks, turret and cannon surfaces")
			for surface in range(1, tank.mesh.get_surface_count()):
				check(tank.get_active_material(surface).get_shader_parameter("livery") is Texture2D,
					variant + " retains its original textures")
			var hull := tank.station + Vector3.UP * 5
			check(course.trace(hull + Vector3.BACK * 20, hull + Vector3.FORWARD * 20, 0).get("target_id") == i,
				variant + " hull takes hits above the deck")
	var start := entry + Vector3.UP * 26
	var end := start + Vector3.FORWARD * 4000
	var hit := course.trace(start, end, 0)
	check(hit.get("surface") == "metal", "Opening strafe must hit the nearest board")
	if not hit.is_empty():
		check(absf(hit.position.z - (entry.z - 1000)) < 2 and hit.normal.z > .99
			and start.lerp(end, hit.fraction).is_equal_approx(hit.position), "Entry point and face")
		check(not course.strike(hit.target_id, 1) and not course.strike(hit.target_id, 1.1)
			and course.strike(hit.target_id, 1.2) and not course.strike(hit.target_id, 1.3),
			"One destruction event per target")
		course.show_time(60)
		var flame := course.find_children("*", "MultiMeshInstance3D", true, false)[0] as Node3D
		check(flame.is_visible_in_tree() and flame.global_position.y > 0,
			"Persistent fire remains above water on the wreck")
		check(course.score(60) == 1 and course.trace(start, end, 60).get("target_id") != hit.target_id,
			"Collapsed board clears the firing lane")
		course.show_time(1.1)
		check(not flame.is_visible_in_tree(), "Rewind removes future fire")
		check(course.score(1.1) == 0 and course.trace(start, end, 1.1) == hit, "Rewind intact board")
		course.show_time(60)
		check(course.score(60) == 1 and flame.is_visible_in_tree(), "Scrubbing cannot consume live damage")
		course.reset()
		check(course.score(60) == 0 and course.trace(start, end, 60) == hit, "Fresh sortie")
	var crossing := entry + Vector3(0, 900, -4140)
	var a := crossing + Vector3.BACK * 20
	var b := crossing + Vector3.FORWARD * 20
	check(not course.trace(a, b, 9).is_empty() and course.trace(a, b, 10).is_empty(),
		"Drone crosses the lane at its recorded time")
	# The tail moves out of the way, and the nose moves into the lane, after
	# these rounds have already passed. An end-of-tick snapshot reverses both.
	var tick := 9.0 - 1.0/60
	# The Banshee has a rounded tail and a shorter, pointed nose.
	var tail := crossing + Vector3(-11.0 if banshee else -11.3, 0, 2)
	var travel := Vector3.FORWARD * 17
	var early := course.trace(tail, tail + travel, tick, 9.0)
	check(early.get("target_id") == 2 and early.fraction > 0 and early.fraction < .04
		and early.position.distance_to(tail + travel * early.fraction) < .002
		and early.normal.z > (.85 if banshee else .99), "Moving tail contact in world space")
	var near := tail + Vector3.LEFT * .7
	check(course.trace(near, near + travel, tick, 9.0).is_empty(), "Clear of the moving tail")
	var nose := crossing + Vector3(11.5 if banshee else 12, 0, 2)
	check(not course.trace(nose, nose + travel, 9.0).is_empty()
		and course.trace(nose, nose + travel, tick, 9.0).is_empty(), "No premature nose hit")
	var high := entry + Vector3(0, 1500, -6740)
	check(course.trace(high + Vector3.BACK * 20, high + Vector3.FORWARD * 20, 16).get("target_id") == 6,
		"Second drone crosses at the higher altitude")
	var turn := 16.0 + PI / (.22 * 2)
	course.strike(6, turn)
	course.strike(6, turn)
	var falling := course.targets[6].pose(turn + 10).origin
	check(course.trace(falling + Vector3.UP * 30, falling + Vector3.DOWN * 30, turn + 10).get("target_id") == 6,
		"Falling drone remains hittable beyond the live orbit")
	check(not course.trace(entry + Vector3(0, 5, -3350), entry + Vector3(0, 5, -3450), 0).is_empty(),
		"Vehicle silhouette takes rounds")
	check(course.trace(entry + Vector3(0, 2, -1850), entry + Vector3(0, 2, -1950), 5.5).get("target_id") == 1,
		"Crossing vessel takes rounds through the hull")
	check(course.trace(entry + Vector3(0, 7, -1850), entry + Vector3(0, 7, -1950), 5.5).is_empty(),
		"Rounds between the funnels pass over the deck")
	armies(course)
	driving(course)
	course.free()
	quit(1 if failed else 0)


func soldier(at: Vector3) -> RangeScene.Target:
	var out := RangeScene.Target.new()
	out.kind = RangeScene.TANK
	out.fire.free() # As the armies of the campaign do: their fires are lit elsewhere.
	out.glow.free()
	out.armor = 1
	out.mesh = BoxMesh.new()
	out.mesh.size = Vector3(4, 3, 8)
	out.hull = out.mesh.generate_triangle_mesh()
	out.station = at
	out.position = at
	return out


## Targets that join while the others stay: found where they stand, and by a seeker only
## when they are enemies within its sight.
func armies(course: RangeScene) -> void:
	course.reset()
	var known := course.total()
	check(not course.crowded(), "The plain range names every target")
	var leader := RangeScene.Target.new()
	leader.kind = RangeScene.TANK
	leader.mesh = BoxMesh.new()
	leader.mesh.size = Vector3(4, 3, 8)
	leader.station = RangeScene.ORIGIN + Vector3(0, 900, 0)
	var flight: Array[RangeScene.Target] = [leader]
	course.deploy(flight)
	var place := RangeScene.ORIGIN + Vector3(6000, 5, 3000)
	var first := soldier(place)
	var id := course.enroll(first, true)
	check(id == 1 and course.targets[id] == first and course.total() == 2, "It gets the next number")
	check(course.crowded(), "With an army on it the names are thinned")
	var over := Vector3.UP * 20
	check(course.trace(place + over, place - over, 1).get("target_id") == id, "Hit where it stands")
	check(course.trace(place + over + Vector3.RIGHT * 9, place - over + Vector3.RIGHT * 9, 1).is_empty(), "Not beside it")
	var there := flight[0].station
	check(course.trace(there + over, there - over, 1).get("target_id") == 0, "Whoever came before is hit as well")
	var before := first.station
	first.station += Vector3(700, 0, 0)
	course.settle(id, before)
	check(course.trace(place + over, place - over, 1).is_empty(), "Gone from there")
	check(course.trace(first.station + over, first.station - over, 1).get("target_id") == id, "Hit where it has moved to")
	check(course.strike(id, 2) and course.fresh == [id], "Its loss is news")
	var eye := Camera3D.new()
	root.add_child(eye)
	eye.make_current()
	eye.position = place + Vector3(0, 50, 3000)
	eye.look_at(place)
	var other := soldier(place)
	var next := course.enroll(other, true)
	var lock := preload("res://flight/gunnery/target_lock.gd").new()
	var store := preload("res://flight/gunnery/missiles.gd").Profile.new("AGM65", "AGM-65", 6, .15, [RangeScene.TANK])
	for row in [[INF, false, true], [2900.0, false, false], [3100.0, false, true], [INF, true, false]]:
		other.sight = row[0]
		other.friend = row[1]
		lock.clear()
		lock.update(course, eye, eye.position, 3, root.get_visible_rect().size, 1, store)
		check((lock.locked == next) == row[2], "Sight %.0f m, friend %s: %s" % [row[0], row[1], "seen" if row[2] else "not seen"])
	course.dismiss(next)
	check(not other.visible, "Dismissed")
	eye.free()
	course.reset()
	check(course.total() == known and not course.crowded() and course.fresh.is_empty(), "A fresh range without them")
	var lane := RangeScene.ORIGIN + Vector3.UP * 26
	check(course.trace(lane + Vector3.FORWARD * 990, lane + Vector3.FORWARD * 1010, 1).get("surface") == "metal", "With all its boards")


## Shells hit a vehicle where it is, not only where it is going.
func driving(course: RangeScene) -> void:
	course.reset()
	var nobody: Array[RangeScene.Target] = []
	course.deploy(nobody)
	var truck := preload("res://flight/campaign/sortie/stand.gd").new()
	truck.fit("Tank", Transform3D(Basis.IDENTITY, Vector3(390, 0, 100)), 1)
	var id := course.enroll(truck, true)
	var before := truck.station
	truck.drive(Transform3D(Basis.IDENTITY, Vector3(550, 0, 100)), 1, 14.5)
	truck.station = truck.rest.origin
	course.settle(id, before)
	for t in [1.5, 5.0, 9.0, 12.0, 15.0]:
		var p := truck.pose(t).origin
		check(course.trace(p + Vector3.UP * 20, p + Vector3.DOWN * 2, t).get("target_id") == id, "Hit on its way at x = %.0f" % p.x)
	course.dismiss(id)
	var last := truck.pose(20).origin
	check(course.trace(last + Vector3.UP * 20, last + Vector3.DOWN * 2, 20).is_empty(), "Nothing hits what has left")
