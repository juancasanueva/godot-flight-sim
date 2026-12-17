extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const MODEL := "res://models/local/fulcrum.glb"
const Stores := preload("res://flight/airframe/flanker_stores.gd")


func test() -> void:
	screen.size = Vector2i(1280, 720)
	root.add_child(screen)
	var installed := ResourceLoader.exists(MODEL)
	check(Aircraft.PATHS.get("Fulcrum") == MODEL and Aircraft.LABELS.get("Fulcrum") == "MiG-29"
		and Aircraft.NAMES.get("Fulcrum") == "Fulcrum", "Register the MiG-29 Fulcrum")
	var choices := Aircraft.available()
	check(choices.front() == "Falcon" and choices.has("Fulcrum") == installed,
		"Offer the MiG-29 only when installed and keep the default")
	if not installed:
		check(OS.get_environment("BAY_REQUIRE_FULCRUM") != "1", "Install the local MiG-29")
		print("MiG-29 registry: ", "FAILED" if failed else "OK (optional model absent)")
		quit(1 if failed else 0)
		return

	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	var slot: Rect2 = room._slot(room.choices.find("Fulcrum"))
	check(slot.end.x <= room.size.x - 222 and room._slot(0).position.x >= 240,
		"Selector leaves room for both header corners")
	click(slot.get_center())
	if room.effects.trim.airframe != "Fulcrum":
		push_error("Mouse selects the installed MiG-29")
		quit(1)
		return
	var parked: Node3D = room.effects.get_parent()
	check(room.turbines.rotors.size() == 2 and not room.effects.trim.pilot.visible, "Twin engines, empty seat")
	check(parked.get_node("FulcrumRails").visible and not parked.get_node("FulcrumClosed").visible,
		"Native pylons and open wheel wells")
	for leg in room.effects.trim.gear.get_children():
		var tire: AABB = leg.wheel.global_transform * leg.wheel.get_aabb()
		check(absf(tire.position.y + 2.0) < .002, leg.name + " touches the floor")
	await shot("fulcrum-hangar")
	for code in [KEY_3, KEY_4, KEY_2]:
		key(code)
		room.advance(1.0)
		await shot("fulcrum-view-" + str(code - KEY_0))
	key(KEY_O)
	room.advance(1.0)
	check(room.hinge.get_child_count() == 3, "Raise the canopy, frame and inner trim together")
	await shot("fulcrum-open")
	key(KEY_O)
	var pack := ResourceLoader.exists(Stores.PACK)
	check(room.loadout.available == pack, "Russian stores available with the optional pack")
	if pack:
		for code in [KEY_5, KEY_0, KEY_Q, KEY_W, KEY_E]:
			key(code)
		room.advance(1.0)
		check_stores(parked)
		await shot("fulcrum-loadout")
	key(KEY_SPACE)
	key(KEY_SPACE)
	check(game.state == game.FLYING and game.jet.has_node("FulcrumBody"), "Fly the MiG-29")
	var trim = game.effects.trim
	check(trim.pilot.is_visible_in_tree() and not game.jet.has_node("RearPilot"), "Single pilot in flight")
	check(not trim.gear.visible and game.jet.get_node("FulcrumClosed").visible
		and not trim.gear.get_node("NoseGear/Strut/NoseLamp").is_visible_in_tree(), "Gear and lights stowed")
	check(trim.trail_tip.distance_to(Vector3(5.62, -.182, 5.05)) < .02, "Trails at the aft wingtips")
	check(trim.controls.panels.size() == 4, "Both flaps and ailerons mounted")
	var plume = game.effects.plume
	var outlet: Vector3 = plume.position - Vector3.BACK * plume.mesh.size.z * .5
	check(plume.get_child_count() == 2 and outlet.distance_to(Vector3(-.919,-.433,7.23)) < .02
		and absf(plume.get_child(1).position.x - 1.838) < .02, "Twin nozzles at the exhaust rims")
	if pack:
		check_stores(game.jet)
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("fulcrum-flight")
	print("MiG-29: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func check_stores(jet: Node3D) -> void:
	check(jet.get_node("FulcrumRails").visible, "Keep the original pylons")
	for part in Stores.KIT.parts:
		check(jet.get_node(part).visible == (part in ["R73", "R77", "R27R"]), "Q/W/E selection: " + part)
