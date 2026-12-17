extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const MODEL := "res://models/local/flagon.glb"


func test() -> void:
	screen.size = Vector2i(1280, 720)
	root.add_child(screen)
	var installed := ResourceLoader.exists(MODEL)
	check(Aircraft.PATHS.get("Flagon") == MODEL and Aircraft.LABELS.get("Flagon") == "Su-15TM"
		and Aircraft.NAMES.get("Flagon") == "Flagon", "Register the Su-15TM Flagon")
	var choices := Aircraft.available()
	check(choices.front() == "Falcon" and choices.has("Flagon") == installed,
		"Offer the Su-15TM only when installed and keep the default")
	if not installed:
		check(OS.get_environment("BAY_REQUIRE_FLAGON") != "1", "Install the local Su-15TM")
		print("Su-15TM registry: ", "FAILED" if failed else "OK (optional model absent)")
		quit(1 if failed else 0)
		return

	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	var slot: Rect2 = room._slot(room.choices.find("Flagon"))
	check(slot.end.x <= room.size.x - 222 and room._slot(0).position.x >= 240,
		"Selector leaves room for both header corners at 1280 px")
	check(room.face.get_string_size("Su-15TM", HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x < slot.size.x,
		"Full designation fits the selector")
	key(KEY_LEFT)
	check(room.effects.trim.airframe == "Flagon", "Left wraps from Falcon to Flagon")
	key(KEY_RIGHT)
	check(room.effects.trim.airframe == "Falcon", "Right returns to the Falcon")
	click(slot.get_center())
	if room.effects.trim.airframe != "Flagon":
		push_error("Mouse selects the installed Su-15TM")
		quit(1)
		return
	var parked: Node3D = room.effects.get_parent()
	check(room.turbines.rotors.size() == 2 and not room.effects.trim.pilot.visible, "Twin engines, empty seat")
	check(not parked.get_node("FlagonClosed").visible, "Open wheel wells")
	for leg in room.effects.trim.gear.get_children():
		var tire: AABB = leg.wheel.global_transform * leg.wheel.get_aabb()
		check(absf(tire.position.y + 2.0) < .002, leg.name + " touches the floor")
	await shot("flagon-hangar")
	for code in [KEY_3, KEY_4, KEY_2]:
		key(code)
		room.advance(1.0)
		await shot("flagon-view-" + str(code - KEY_0))
	key(KEY_O)
	room.advance(1.0)
	check(room.hinge.has_node("FlagonCanopy") and room.hinge.has_node("FlagonFrame")
		and parked.has_node("FlagonDeck"), "Frame and glass lift clear of the fixed windscreen")
	await shot("flagon-open")
	key(KEY_O)
	key(KEY_5)
	room.advance(1.0)
	check(room.loadout.available, "Native stores do not require a separate pack")
	stores(parked, true, true)
	await shot("flagon-loadout")
	key(KEY_0)
	stores(parked, false, false)
	key(KEY_Q)
	stores(parked, true, false)
	key(KEY_SPACE)
	room.advance(2.2)
	key(KEY_SPACE)
	check(game.state == game.FLYING and game.jet.has_node("FlagonBody"), "Fly the Su-15TM")
	stores(game.jet, true, false)
	key(KEY_TAB)
	key(KEY_5)
	key(KEY_W)
	stores(parked, true, true)
	key(KEY_SPACE)
	stores(game.jet, true, true)
	var trim = game.effects.trim
	check(trim.pilot.is_visible_in_tree() and not game.jet.has_node("RearPilot"), "Single pilot in flight")
	check(not trim.gear.visible and game.jet.get_node("FlagonClosed").visible, "Gear stowed")
	trim.pose(.35, 1)
	check(trim.trail_tip.distance_to(Vector3(4.67,-.64,4.52)) < .02 and trim.flash.get_child_count() == 3,
		"Fixed wingtips and single fin beacon")
	var plume = game.effects.plume
	var outlet: Vector3 = plume.position - Vector3.BACK * plume.mesh.size.z * .5
	check(plume.get_child_count() == 2 and outlet.distance_to(Vector3(-.536,-.497,7.69)) < .02
		and absf(plume.get_child(1).position.x - 1.072) < .02, "Twin plumes at the exhaust rims")
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("flagon-flight")
	# Switch aircraft and return before resuming with pods only, then Clean twice.
	for pods_only in [true, false, false]:
		key(KEY_TAB)
		key(KEY_5)
		if pods_only:
			click(room.loadout.slot(room.size, 0).get_center())
		else:
			key(KEY_0)
		key(KEY_LEFT)
		key(KEY_RIGHT)
		stores(room.effects.get_parent(), false, pods_only)
		key(KEY_SPACE)
		stores(game.jet, false, pods_only)
	print("Su-15TM: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func stores(jet: Node3D, missiles: bool, pods: bool) -> void:
	check(jet.get_node("FlagonMissiles").visible == missiles, "Source missile pair")
	check(jet.get_node("FlagonGunPods").visible == pods, "Source gun pods")
