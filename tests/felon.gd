extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const MODEL := "res://models/local/felon.glb"
const LENS := ^"FelonBody/PortFinRudder/FelonTailLens"


func test() -> void:
	screen.size = Vector2i(1280, 720)
	root.add_child(screen)
	var installed := ResourceLoader.exists(MODEL)
	var choices := Aircraft.available()
	check(Aircraft.PATHS.get("Felon") == MODEL and Aircraft.LABELS.get("Felon") == "Su-57"
		and Aircraft.NAMES.get("Felon") == "Felon", "Register the Su-57 Felon")
	check(choices.front() == "Falcon" and choices.has("Felon") == installed,
		"Keep the default and only offer the installed Felon")
	if not installed:
		check(OS.get_environment("BAY_REQUIRE_FELON") != "1", "Install the local Su-57")
		print("Su-57 registry: ", "FAILED" if failed else "OK (optional model absent)")
		quit(1 if failed else 0)
		return

	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://felon-flight-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	check_aircraft_selector(room)
	click(room._slot(room.choices.find("Felon")).get_center())
	if room.effects.trim.airframe != "Felon":
		push_error("Mouse selects the installed Su-57")
		quit(1)
		return
	var parked: Node3D = room.effects.get_parent()
	key(KEY_5)
	check(room.view == 0 and not room.loadout.available, "Clean Felon has no loadout view")
	check(not room.effects.trim.pilot.visible and not parked.get_node("FelonClosed").visible,
		"Empty cockpit and open wheel wells")
	for leg in room.effects.trim.gear.get_children():
		var tire: AABB = leg.wheel.global_transform * leg.wheel.get_aabb()
		check(absf(tire.position.y + 2.0) < .002, leg.name + " touches the floor")
	await shot("felon-hangar")
	key(KEY_3)
	room.advance(1.0)
	await shot("felon-gear")
	key(KEY_4)
	room.advance(1.0)
	await shot("felon-exhaust")
	key(KEY_2)
	key(KEY_O)
	room.advance(1.0)
	check(room.hinge.has_node("FelonCanopy") and room.hinge.has_node("FelonFrame")
		and is_equal_approx(room.hinge.rotation.x, .51), "Lift the bubble and rear frame together")
	check(parked.has_node("FelonDeck") and parked.get_node("FelonWindscreen").material_override
		== room.effects.trim.glass, "Front glass remains on the fuselage")
	await shot("felon-open")
	key(KEY_U)
	key(KEY_G)
	room.advance(2.0)
	check(room.effects.trim.helmet.is_visible_in_tree(), "Seat the pilot")
	await shot("felon-seat")
	# Hold the ignition shot even if rendering the first frame takes several seconds.
	game.set_process(false)
	key(KEY_SPACE)
	room.advance(2.2)
	check(room.turbines.rotors.size() == 2 and is_zero_approx(room.hinge.rotation.x),
		"Close the canopy and start both engines")
	await shot("felon-start")
	key(KEY_SPACE)
	game.set_process(true)
	check(game.state == game.FLYING and game.jet.has_node("FelonBody"), "Fly the Su-57")
	var trim = game.effects.trim
	check(trim.pilot.is_visible_in_tree() and not trim.pilot.has_node("RearPilot"), "Single pilot in flight")
	check(not trim.gear.visible and game.jet.get_node("FelonClosed").visible, "Gear stowed")
	check(trim.trail_tip.distance_to(Vector3(7.085,.335,5.021)) < .02 and trim.flash.get_child_count() == 4,
		"Fixed wingtips and twin fin beacons")
	var plume = game.effects.plume
	var outlet: Vector3 = plume.position - Vector3.BACK * plume.mesh.size.z * .5
	check(plume.get_child_count() == 2 and outlet.distance_to(Vector3(-1.473,.338,8.446)) < .02
		and absf(plume.get_child(1).position.x - 2.946) < .02
		and plume.mesh.size.x == plume.mesh.size.y, "Round plumes at both exhaust lips")
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("felon-flight")
	key(KEY_H)
	key(KEY_I)
	check(game.panel.dashboard.name == "Felon" and game.panel.dashboard.has_node("WideDisplay"), "Su-57 modelled cockpit")
	await shot("felon-cockpit")
	key(KEY_I)
	var preview_lens := parked.get_node(LENS) as Node3D
	var live_lens := game.jet.get_node(LENS) as Node3D
	var before := preview_lens.global_transform
	trim.pose(0, 0, 160, 1)
	var rest := live_lens.global_transform
	trim.pose(0, 0, 160, 0)
	check(not live_lens.global_transform.is_equal_approx(rest), "Lens moves with the live fin")
	check(preview_lens.global_transform.is_equal_approx(before), "Braking leaves the preview unchanged")
	key(KEY_TAB)
	for i in room.choices.size() - room.choices.find("Felon"):
		key(KEY_RIGHT)
	key(KEY_ENTER)
	check(game.effects.trim.airframe == "Falcon" and not game.jet.has_node("FelonBody"),
		"Return to the default jet")
	DirAccess.remove_absolute(game.fleet.path)
	print("Su-57: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
