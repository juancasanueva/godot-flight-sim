extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const MODEL := "res://models/local/kurnass.glb"


func test() -> void:
	screen.size = Vector2i(1280, 720)
	root.add_child(screen)
	var installed := ResourceLoader.exists(MODEL)
	var choices := Aircraft.available()
	check(Aircraft.PATHS.get("Kurnass") == MODEL and Aircraft.LABELS.get("Kurnass") == "F-4E"
		and Aircraft.NAMES.get("Kurnass") == "Kurnass", "Register the F-4E Kurnass")
	check(choices.front() == "Falcon" and choices.count("Kurnass") == int(installed),
		"Keep the default and only offer the installed F-4E")
	if not installed:
		check(OS.get_environment("BAY_REQUIRE_KURNASS") != "1", "Install the local F-4E")
	if not installed or failed:
		print("F-4E registry: ", "FAILED" if failed else "OK (optional model absent)")
		quit(1 if failed else 0)
		return

	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://kurnass-flight-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	check_aircraft_selector(room)
	click(room._slot(room.choices.find("Kurnass")).get_center())
	if room.effects.trim.airframe != "Kurnass":
		push_error("Mouse selects the installed F-4E")
		quit(1)
		return
	var parked: Node3D = room.effects.get_parent()
	check(not room.effects.trim.pilot.visible and not parked.get_node("KurnassClosed").visible,
		"Empty cockpit and open wheel wells")
	for leg in room.effects.trim.gear.get_children():
		var tire: AABB = leg.wheel.global_transform * leg.wheel.get_aabb()
		check(leg.wheel.is_visible_in_tree() and leg.door.visible and absf(tire.position.y + 2.0) < .002,
			leg.name + " touches the floor with door open")
	await shot("kurnass-hangar")
	key(KEY_3)
	room.advance(1.0)
	await shot("kurnass-gear")
	key(KEY_4)
	room.advance(1.0)
	await shot("kurnass-exhaust")
	key(KEY_2)
	room.advance(1.0)
	var glass := room.hinge.get_node("KurnassCanopy") as MeshInstance3D
	var rear := parked.get_node("RearCanopyHinge/KurnassRearCanopy") as MeshInstance3D
	var windscreen := parked.get_node("KurnassWindscreen") as MeshInstance3D
	var fixed := windscreen.global_transform
	var front_closed := glass.to_global(glass.get_aabb().position)
	var rear_closed := rear.to_global(rear.get_aabb().position)
	key(KEY_O)
	room.advance(1.0)
	check(room.hinge.has_node("KurnassFrame") and rear.get_parent().has_node("KurnassRearFrame")
		and glass.to_global(glass.get_aabb().position).y > front_closed.y + .5
		and rear.to_global(rear.get_aabb().position).y > rear_closed.y + .5
		and windscreen.global_transform.is_equal_approx(fixed), "Two hinged hoods, one fixed windscreen")
	await shot("kurnass-open")
	key(KEY_U)
	key(KEY_G)
	room.advance(2.0)
	check(crew_visible(room.effects.trim), "Both seats occupied in the hangar")
	await shot("kurnass-seat")
	game.set_process(false)
	key(KEY_SPACE)
	room.advance(2.2)
	check(room.turbines.rotors.size() == 2 and glass.to_global(glass.get_aabb().position).is_equal_approx(front_closed)
		and rear.to_global(rear.get_aabb().position).is_equal_approx(rear_closed),
		"Close both canopies and start both engines")
	await shot("kurnass-start")
	key(KEY_SPACE)
	game.set_process(true)
	check(game.state == game.FLYING and game.jet.has_node("KurnassBody"), "Fly the F-4E")
	var trim = game.effects.trim
	check(crew_visible(trim), "Two crew in flight")
	check(not trim.gear.visible and game.jet.get_node("KurnassClosed").visible, "Gear stowed")
	check(trim.trail_tip.distance_to(Vector3(5.9,.4,3.83)) < .02 and trim.flash.get_child_count() == 3,
		"Wingtip trails and a single fin beacon")
	var plume = game.effects.plume
	var outlet: Vector3 = plume.position - Vector3.BACK * plume.mesh.size.z * .5
	check(trim.twin and plume.get_child_count() == 2 and outlet.distance_to(Vector3(-.634,.18,4.92)) < .02
		and is_equal_approx(plume.get_child(1).position.x, -2 * outlet.x), "Plumes at both exhaust rims")
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("kurnass-flight")
	key(KEY_H)
	key(KEY_I)
	check(game.panel.dashboard.name == "Kurnass" and game.panel.dashboard.has_node("Panel"), "F-4E analog cockpit")
	await shot("kurnass-cockpit")
	DirAccess.remove_absolute(game.fleet.path)
	print("F-4E: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func crew_visible(trim: Node3D) -> bool:
	return trim.helmet.is_visible_in_tree() and trim.pilot.get_node("RearPilot/RearHelmet").is_visible_in_tree()
