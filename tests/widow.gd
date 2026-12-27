extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const MODEL := "res://models/local/widow.glb"


func test() -> void:
	screen.size = Vector2i(1280, 720)
	root.add_child(screen)
	var installed := ResourceLoader.exists(MODEL)
	var choices := Aircraft.available()
	check(Aircraft.PATHS.get("Widow") == MODEL and Aircraft.LABELS.get("Widow") == "YF-23"
		and Aircraft.NAMES.get("Widow") == "Black Widow II", "Register the YF-23 Black Widow II")
	check(choices.front() == "Falcon" and choices.has("Widow") == installed,
		"Keep the default and only offer the installed YF-23")
	if not installed or failed:
		check(OS.get_environment("BAY_REQUIRE_WIDOW") != "1", "Install the local YF-23")
		print("YF-23 registry: ", "FAILED" if failed else "OK (optional model absent)")
		quit(1 if failed else 0)
		return

	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://widow-flight-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	check_aircraft_selector(room)
	click(room._slot(room.choices.find("Widow")).get_center())
	if room.effects.trim.airframe != "Widow":
		push_error("Mouse selects the installed YF-23")
		quit(1)
		return
	var parked: Node3D = room.effects.get_parent()
	key(KEY_5)
	check(room.view == 0 and not room.loadout.available, "Clean YF-23 has no loadout view")
	check(not room.effects.trim.pilot.visible and not parked.get_node("WidowClosed").visible,
		"Empty cockpit and open wheel wells")
	for leg in room.effects.trim.gear.get_children():
		var tire: AABB = leg.wheel.global_transform * leg.wheel.get_aabb()
		check(absf(tire.position.y + 2.0) < .002, leg.name + " touches the floor")
	await shot("widow-hangar")
	key(KEY_3)
	room.advance(1.0)
	await shot("widow-gear")
	key(KEY_4)
	room.advance(1.0)
	await shot("widow-exhaust")
	key(KEY_2)
	var bubble := room.hinge.get_node("WidowCanopy") as MeshInstance3D
	var front := bubble.get_aabb().position
	var closed := bubble.to_global(front)
	var windscreen := parked.get_node("WidowWindscreen") as MeshInstance3D
	var fixed := windscreen.global_transform
	key(KEY_O)
	room.advance(1.0)
	check(room.hinge.has_node("WidowFrame") and parked.has_node("WidowDeck")
		and bubble.to_global(front).y > closed.y + .8 and windscreen.global_transform.is_equal_approx(fixed),
		"Rear hinge lifts the glass and frame behind the fixed windscreen")
	await shot("widow-open")
	key(KEY_U)
	key(KEY_G)
	room.advance(2.0)
	check(room.effects.trim.helmet.is_visible_in_tree(), "Seat the pilot")
	await shot("widow-seat")
	game.set_process(false)
	key(KEY_SPACE)
	room.advance(2.2)
	check(room.turbines.rotors.size() == 2 and bubble.to_global(front).is_equal_approx(closed),
		"Close the canopy and start both engines")
	await shot("widow-start")
	key(KEY_SPACE)
	game.set_process(true)
	check(game.state == game.FLYING and game.jet.has_node("WidowBody"), "Fly the YF-23")
	var trim = game.effects.trim
	check(trim.pilot.is_visible_in_tree() and not trim.pilot.has_node("RearPilot"), "Single pilot in flight")
	check(not trim.gear.visible and game.jet.get_node("WidowClosed").visible, "Gear stowed")
	check(trim.trail_tip.distance_to(Vector3(6.634,.277,2.4)) < .02 and trim.flash.get_child_count() == 4,
		"Fixed wingtip trails and twin fin beacons")
	var plume = game.effects.plume
	var outlet: Vector3 = plume.position - Vector3.BACK * plume.mesh.size.z * .5
	check(trim.twin and plume.get_child_count() == 2 and plume.mesh.size.x > 2 * plume.mesh.size.y
		and outlet.distance_to(Vector3(-1.208,.48,7.55)) < .02
		and is_equal_approx(plume.get_child(1).position.x, -2 * outlet.x), "Flat plumes above both troughs")
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("widow-flight")
	key(KEY_H)
	key(KEY_I)
	check(game.panel.dashboard.name == "Widow" and game.panel.dashboard.has_node("CentreDisplay"), "Cockpit of the YF-23")
	await shot("widow-cockpit")
	key(KEY_I)
	key(KEY_TAB)
	for i in choices.size() - choices.find("Widow"):
		key(KEY_RIGHT)
	key(KEY_ENTER)
	check(game.effects.trim.airframe == "Falcon" and not game.jet.has_node("WidowBody"),
		"Wrap back to the default jet")
	DirAccess.remove_absolute(game.fleet.path)
	print("YF-23: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
