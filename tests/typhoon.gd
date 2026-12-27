extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Stores := preload("res://flight/airframe/typhoon_stores.gd")


func test() -> void:
	if "Typhoon" not in Aircraft.available():
		push_error("Missing Eurofighter Typhoon")
		quit(1)
		return
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://typhoon-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	check_aircraft_selector(room)
	click(room._slot(room.choices.find("Typhoon")).get_center())
	var parked: Node3D = room.effects.get_parent()
	check(parked.has_node("TyphoonBody") and room.loadout.available, "Typhoon with compatible stores")
	for i in [3, 9]:
		var rail := parked.get_node(Stores.KIT.parts[i]) as Node3D
		for label in ["AIM-120", "GBU-12"]:
			var store := rail.get_node(label) as MeshInstance3D
			var bounds := (rail.transform * store.transform) * store.get_aabb()
			check(bounds.end.z < 1.24, label + " tail clears the deployed main gear")
		# The GBU-24 fins fit alongside the strut until 1.50 m aft in rail space.
		var bomb := rail.get_node("GBU-24") as MeshInstance3D
		check((bomb.transform * bomb.get_aabb()).end.z < 1.50, "GBU-24 fins clear the main strut")
	check(parked.has_node("TyphoonPylon7/GBU-12/Adapter"), "Centre bomb clears the belly on a shoe")
	await shot("typhoon")
	key(KEY_2)
	key(KEY_O)
	room.advance(1)
	check(room.hinge.has_node("TyphoonCanopy") and room.hinge.has_node("TyphoonFrame")
		and parked.has_node("TyphoonWindscreen") and room.hinge.rotation.x > .45, "Rear hinge")
	await shot("canopy")
	key(KEY_O)
	key(KEY_5)
	room.advance(1)
	var kit = room.loadout
	for i in 13:
		var rect: Rect2 = kit.slot(room.size, Stores.FIRST_PYLON + i)
		click(rect.get_center())
		check(kit.station == i, "Select station %d" % (i + 1))
		key(KEY_C)
		check(Stores.choice(kit.selected, i) == 0, "Empty individual station")
		for code in Stores.STATIONS[i]:
			click(kit.slot(room.size, code).get_center())
			check(Stores.choice(kit.selected, i) == code, "Choose compatible art by mouse")
		var root_node: Node3D = parked.get_node(Stores.KIT.parts[i])
		if i < 4 or i > 8:
			check(absf(rad_to_deg(root_node.rotation.x) + 5) < .01, "Follow rail incidence")
	key(KEY_R)
	click(kit.slot(room.size, Stores.FIRST_PYLON + 2).get_center())
	key(KEY_X)
	check(Stores.choice(kit.selected, 2) == Stores.GBU24, "Single heavy bomb")
	await shot("loadout")
	var mask: int = kit.selected
	key(KEY_5)
	game.set_process(false)
	key(KEY_SPACE)
	room.advance(2.2)
	check(room.turbines.rotors.size() == 2 and room.effects.trim.pilot.visible, "Twin startup")
	key(KEY_SPACE)
	game.set_process(true)
	check(game.state == game.FLYING and game.jet.has_node("TyphoonBody"), "Fly Typhoon")
	var saved = game.Fleet.new()
	saved.path = game.fleet.path
	saved.restore(game)
	check(saved.loadout().masks.get("Typhoon") == mask, "Restore the mixed loadout")
	var trim = game.effects.trim
	check(trim.twin and trim.helmet.is_visible_in_tree() and game.jet.get_node("TyphoonClosed").visible,
		"Single pilot, twin exhausts and retracted gear")
	for i in 13:
		var pylon := game.jet.get_node(Stores.KIT.parts[i]) as Node3D
		for store in pylon.get_children():
			check(store.is_visible_in_tree() == (store.get_meta("store_code") == Stores.choice(mask, i)),
				"Carry selected artwork into flight")
	trim.pose(.35, .7, 220, 0)
	var body: Node3D = game.jet.get_node("TyphoonBody")
	for part in ["PortCanard", "StarboardCanard", "PortElevon", "StarboardElevon", "Rudder", "Brake"]:
		check(body.has_node(part) and not body.get_node(part).basis.is_equal_approx(Basis.IDENTITY),
			"Rigid control: " + part)
	trim.pose(0, 0, 220, 1)
	check(body.get_node("Brake").transform.is_equal_approx(Transform3D.IDENTITY), "Brake closes flush")
	game.plane.throttle = 1.0
	await shot("flight")
	key(KEY_I)
	check(game.panel.dashboard.name == "Typhoon" and game.panel.dashboard.has_node("Panel"), "Eurofighter cockpit of its own")
	await shot("cockpit")
	DirAccess.remove_absolute(game.fleet.path)
	print("Typhoon flight: ", "FAILED" if failed else "OK")
	quit(int(failed))
