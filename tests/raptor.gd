extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const MODEL := "res://models/local/raptor.glb"


func test() -> void:
	screen.size = Vector2i(1280, 720)
	root.add_child(screen)
	var installed := ResourceLoader.exists(MODEL)
	var choices := Aircraft.available()
	check(Aircraft.PATHS.get("Raptor") == MODEL and Aircraft.LABELS.get("Raptor") == "F-22"
		and Aircraft.NAMES.get("Raptor") == "Raptor", "Register the F-22 Raptor")
	check(choices.front() == "Falcon" and choices.has("Raptor") == installed,
		"Keep the default and only offer the installed Raptor")
	if not installed:
		check(OS.get_environment("BAY_REQUIRE_RAPTOR") != "1", "Install the local F-22")
		print("F-22 registry: ", "FAILED" if failed else "OK (optional model absent)")
		quit(1 if failed else 0)
		return

	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://raptor-flight-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	check_aircraft_selector(room)
	check(room.choices.find("Raptor") > room.choices.find("Warthog"), "Raptor follows the A-10")
	click(room._slot(room.choices.find("Raptor")).get_center())
	if room.effects.trim.airframe != "Raptor":
		push_error("Mouse selects the installed F-22")
		quit(1)
		return
	var parked: Node3D = room.effects.get_parent()
	check(not room.effects.trim.pilot.visible, "Empty cockpit")
	check(not parked.get_node("RaptorClosed").visible, "Open wheel wells")
	for leg in room.effects.trim.gear.get_children():
		var tire: AABB = leg.wheel.global_transform * leg.wheel.get_aabb()
		check(absf(tire.position.y + 2.0) < .002, leg.name + " touches the floor")
	await shot("raptor-hangar")
	for code in [KEY_3, KEY_4, KEY_2]:
		key(code)
		room.advance(1.0)
		await shot("raptor-view-" + str(code - KEY_0))
	key(KEY_O)
	room.advance(1.0)
	check(room.hinge.has_node("RaptorCanopy") and room.hinge.has_node("RaptorFrame")
		and parked.has_node("RaptorDeck"), "Frame and bubble lift off the fixed cockpit")
	await shot("raptor-open")
	key(KEY_SPACE)
	room.advance(2.2)
	check(room.turbines.rotors.size() == 2 and is_zero_approx(room.hinge.rotation.x),
		"Close the canopy and start both engines")
	await shot("raptor-start")
	key(KEY_SPACE)
	check(game.state == game.FLYING and game.jet.has_node("RaptorBody"), "Fly the F-22")
	var trim = game.effects.trim
	check(trim.pilot.is_visible_in_tree() and not game.jet.has_node("RearPilot"), "Single pilot in flight")
	check(not trim.gear.visible and game.jet.get_node("RaptorClosed").visible, "Gear stowed")
	check(trim.trail_tip.distance_to(Vector3(6.75,-.04,4.23)) < .02 and trim.flash.get_child_count() == 4,
		"Fixed wingtips and twin fin beacons")
	check(trim.finish.get_shader_parameter("toe_brake"), "Use canted rudders instead of brake panels")
	var plume = game.effects.plume
	var outlet: Vector3 = plume.position - Vector3.BACK * plume.mesh.size.z * .5
	check(plume.get_child_count() == 2 and outlet.distance_to(Vector3(-.641,.043,7.21)) < .02
		and absf(plume.get_child(1).position.x - 1.282) < .02, "Twin exhausts at the jaw tips")
	check(plume.mesh.size.x > 2.5 * plume.mesh.size.y, "Plume follows the flat outlets")
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("raptor-flight")
	key(KEY_H)
	key(KEY_I)
	check(game.panel.dashboard.name == "Raptor" and game.panel.dashboard.has_node("Panel"), "F-22 cockpit of its own")
	await shot("raptor-cockpit")
	key(KEY_I)
	check_transitions(choices)
	DirAccess.remove_absolute(game.fleet.path)
	print("F-22: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func check_transitions(choices: Array[String]) -> void:
	# Walk backward from the Raptor through the fleet, then wrap back to it.
	var room = game.hangar
	for i in choices.size():
		key(KEY_TAB)
		key(KEY_LEFT)
		var expected := choices[posmod(choices.find("Raptor") - i - 1, choices.size())]
		var preview = room.effects
		check(preview.trim.airframe == expected, expected + ": keyboard preview")
		if expected == "Raptor":
			key(KEY_5)
			check(not room.loadout.available and room.view == 0, "Clean F-22 has no loadout view")
		key(KEY_ENTER)
		var live = game.effects
		check(not room.visible and game.state == game.FLYING, expected + ": resume flight")
		check(live != preview and live.trim.airframe == expected, expected + ": independent live model")
		check(live.plume.mesh.size == preview.plume.mesh.size, expected + ": matching exhaust dimensions")
		check(live.plume.visible and not preview.plume.visible, expected + ": only live plume visible")
		for rim in live.nozzles.rims:
			check(rim.get_shader_parameter("flat_nozzle") == (expected in ["Raptor", "Widow"]),
				expected + ": flat nozzles only on the F-22 and YF-23")
			check((rim.get_shader_parameter("recessed_nozzle") == true) == (expected == "Widow"),
				expected + ": recessed exhausts only on the YF-23")
		var start: Vector3 = game.plane.position
		for step in 10:
			game._physics_process(.016)
			game._process(.016)
		check(game.plane.position.distance_to(start) > 1 and game.jet.position == game.plane.position,
			expected + ": live exterior follows flight")
