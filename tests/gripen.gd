extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Stores := preload("res://flight/airframe/gripen_stores.gd")


func test() -> void:
	if not "Gripen" in Aircraft.available():
		push_error("Gripen not selectable")
		quit(1)
		return
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://gripen-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	check_aircraft_selector(room)
	var kit = room.loadout
	if "Warthog" in room.choices:
		click(room._slot(room.choices.find("Warthog")).get_center())
		if kit.available:
			key(KEY_5)
			click(kit.slot(room.size, Stores.Warthog.FIRST_PYLON + 10).get_center())
			check(kit.station == 10, "Last A-10 station")
			key(KEY_5)
	click(room._slot(room.choices.find("Gripen")).get_center())
	var parked: Node3D = room.effects.get_parent()
	check(parked.has_node("GripenBody") and room.loadout.available, "Gripen with editable stations")
	check(kit.station in range(8), "Gripen selection stays in bounds after switching")
	await shot("gripen")
	key(KEY_2)
	key(KEY_O)
	room.advance(1)
	check(room.hinge.has_node("GripenCanopy") and room.hinge.has_node("GripenFrame")
		and parked.has_node("GripenWindscreen") and absf(room.hinge.rotation.z) > 1, "Side-hinged canopy")
	await shot("canopy")
	key(KEY_O)
	key(KEY_5)
	room.advance(1)
	for station in 8:
		click(kit.slot(room.size, Stores.FIRST_PYLON + station).get_center())
		for code in range(Stores.EMPTY, Stores.POD + 1):
			var before: int = kit.selected
			key(Stores.KIT.shortcuts[code])
			if code not in kit.kit.options[station]:
				check(kit.selected == before, "Reject incompatible shortcut")
				continue
			check(Stores.choice(kit.selected, station) == code, "Choose by keyboard")
			key(KEY_C)
			click(kit.slot(room.size, code).get_center())
			check(Stores.choice(kit.selected, station) == code, "Choose by mouse")
	key(KEY_R)
	click(kit.slot(room.size, Stores.FIRST_PYLON + 2).get_center())
	key(KEY_H)
	check(Stores.choice(kit.selected, 2) == Stores.AGM88, "Inner station accepts HARM")
	await shot("loadout")
	click(kit.slot(room.size, Stores.FIRST_PYLON + 3).get_center())
	key(KEY_X)
	check(Stores.choice(kit.selected, 3) == Stores.GBU24, "Centre station accepts GBU-24")
	await shot("centre")
	var mask: int = kit.selected
	key(KEY_5)
	game.set_process(false)
	key(KEY_SPACE)
	room.advance(2.2)
	check(room.turbines.rotors.size() == 1 and room.effects.trim.pilot.visible, "Single engine startup")
	key(KEY_SPACE)
	game.set_process(true)
	check(game.state == game.FLYING and game.jet.has_node("GripenBody"), "Fly selected Gripen")
	var saved = game.Fleet.new()
	saved.path = game.fleet.path
	saved.restore(game)
	check(saved.loadout().masks.get("Gripen") == mask, "Restore mixed Gripen stations after startup")
	var trim = game.effects.trim
	check(not trim.twin and trim.helmet.is_visible_in_tree() and game.jet.get_node("GripenClosed").visible,
		"One pilot, one engine, gear stowed")
	for i in 8:
		var pylon := game.jet.get_node(Stores.KIT.parts[i]) as Node3D
		for store in pylon.get_children():
			check(store.is_visible_in_tree() == (store.get_meta("store_code") == Stores.choice(mask, i)),
				"Hangar loadout carried into flight: " + str(i))
	var body := game.jet.get_node("GripenBody") as MeshInstance3D
	trim.controls.pose(.6, 0, 220, .45, .2)
	for name in ["PortCanard", "StarboardCanard", "PortElevon", "StarboardElevon", "Rudder"]:
		check(body.has_node(name) and not body.get_node(name).basis.is_equal_approx(Basis.IDENTITY),
			"Articulated " + name)
	game.plane.throttle = 1.0
	await shot("flight")
	key(KEY_I)
	check(game.panel.dashboard.name == "Gripen" and game.panel.dashboard.has_node("Panel"), "Gripen cockpit of its own")
	await shot("cockpit")
	DirAccess.remove_absolute(game.fleet.path)
	print("Gripen flight: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
