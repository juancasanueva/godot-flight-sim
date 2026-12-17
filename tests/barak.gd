extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const MODEL := "res://models/local/barak.glb"


func check_gear(barak, falcon) -> void:
	for leg in barak.gear.get_children():
		var tire: AABB = leg.wheel.global_transform * leg.wheel.get_aabb()
		check(absf(tire.position.y + 2.0) < .002, leg.name + " touches the floor")
		if not falcon.local_body:
			continue
		var source = falcon.gear.get_node(NodePath(leg.name))
		check(leg.transform.is_equal_approx(source.transform), "Falcon pivot: " + leg.name)
		for part in [leg.strut, leg.wheel, leg.door]:
			var donor = source.door if part == leg.door else source.get_node(NodePath(part.name))
			var id := str(leg.name, "/", part.name)
			check(part != donor and part.mesh == donor.mesh, "Independent Falcon gear: " + id)
			check(part.transform.is_equal_approx(donor.transform), "Falcon alignment: " + id)
		if leg.name == "NoseGear":
			check(leg.door.has_node("FalconLamps"), "Keep the Falcon landing lights on the nose door")


func test() -> void:
	screen.size = Vector2i(1280,720)
	root.add_child(screen)
	var installed := ResourceLoader.exists(MODEL)
	check(Aircraft.PATHS.get("Barak") == MODEL and Aircraft.NAMES.get("Barak") == "Barak II",
		"Register the local F-16C Barak II separately")
	var choices := Aircraft.available()
	check(choices.front() == "Falcon" and choices.has("Barak") == installed,
		"Keep Falcon as default and offer Barak only when installed")
	if not installed:
		check(OS.get_environment("BAY_REQUIRE_BARAK") != "1", "Install the local Barak II")
		print("Barak II registry: ", "FAILED" if failed else "OK (optional model absent)")
		quit(1 if failed else 0)
		return

	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	var last: Rect2 = room._slot(room.choices.find("Barak"))
	check(last.end.x <= room.size.x - 222 and room._slot(0).position.x >= 240,
		"Selector leaves room for both header corners at 1280 px")
	for model in ["Barak", "Falcon"]:
		click(room._slot(room.choices.find(model)).get_center())
		check(room.effects.trim.airframe == model, "Mouse selects " + model)
	for i in room.choices.size() - room.choices.find("Barak"):
		key(KEY_LEFT)
	if room.effects.trim.airframe != "Barak":
		push_error("Select the Barak II from the Falcon")
		quit(1)
		return
	check(room.loadout.available and room.effects.livery_name(0) == "Barak II", "Donor loadout and paint")
	check(room.turbines.rotors.size() == 1 and not room.effects.trim.pilot.visible, "Single engine, empty seat")
	game.effects.trim.update(1.0, true, 0.0, false)
	check_gear(room.effects.trim, game.effects.trim)
	game.effects.trim.update(1.0, false, 0.0, false)
	check(room.effects.trim.gear.visible, "Flight gear does not retract the parked gear")
	await shot("barak-hangar")
	key(KEY_3)
	room.advance(1.0)
	await shot("barak-gear")
	key(KEY_2)
	key(KEY_O)
	room.advance(1.0)
	check(room.hinge.get_child_count() == 3, "Bubble, arch and inner trim lift together")
	await shot("barak-open")
	key(KEY_O)
	key(KEY_5)
	room.advance(1.0)
	await shot("barak-loadout")
	key(KEY_0)
	key(KEY_W)
	key(KEY_SPACE)
	key(KEY_SPACE)
	check(game.state == game.FLYING and game.jet.has_node("BarakBody"), "Launch the selected Barak")
	check(game.jet.get_node("BarakOuter").visible and not game.jet.get_node("BarakTip").visible
		and not game.jet.get_node("BarakTanks").visible and not game.jet.get_node("BarakCenter").visible,
		"Flight carries only the selected donor missiles")
	var trim = game.effects.trim
	check(trim.pilot.is_visible_in_tree() and not game.jet.has_node("RearPilot"), "Single pilot in flight")
	check(not trim.gear.visible and not trim.twin, "Stowed gear and one nozzle")
	var body := game.jet.get_node("BarakBody") as Node3D
	check(trim.controls.panels.size() == 5, "Two flaperons, two stabilators and one rudder")
	for panel in ["PortFlaperon", "StarboardFlaperon", "PortStabilator", "StarboardStabilator", "Rudder"]:
		check(body.get_node_or_null(panel) in trim.controls.panels, "Mounted control: " + panel)
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("barak-flight")
	print("Barak II: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
