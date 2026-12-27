extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")


func test() -> void:
	if "Mirage" not in Aircraft.available():
		screen.free()
		push_error("Missing Dassault Mirage 2000")
		quit(1)
		return
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://mirage-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	check_aircraft_selector(room)
	if "Typhoon" in room.choices:
		click(room._slot(room.choices.find("Typhoon")).get_center())
		key(KEY_5)
	click(room._slot(room.choices.find("Mirage")).get_center())
	var parked: Node3D = room.effects.get_parent()
	check(parked.has_node("MirageBody") and room.loadout.available and room.loadout.selected == room.loadout.kit.full, "It carries its own weapons")
	key(KEY_5)
	if room.view != room.loadout.VIEW:
		key(KEY_5)
	check(room.view == room.loadout.VIEW, "5 opens the loadout")
	room.advance(1)
	await shot("mirage")
	key(KEY_2)
	key(KEY_O)
	room.advance(1)
	check(room.hinge.has_node("MirageCanopy") and room.hinge.has_node("MirageFrame")
		and parked.has_node("MirageWindscreen") and room.hinge.rotation.x > .45, "Rear-hinged canopy")
	await shot("canopy")
	key(KEY_O)
	key(KEY_3)
	room.advance(1)
	await shot("gear")
	key(KEY_4)
	game.set_process(false)
	key(KEY_SPACE)
	room.advance(2.2)
	check(room.turbines.rotors.size() == 1 and room.effects.trim.pilot.visible, "Single engine startup")
	await shot("engine")
	key(KEY_SPACE)
	game.set_process(true)
	check(game.state == game.FLYING and game.jet.has_node("MirageBody"), "Fly Mirage 2000")
	var trim = game.effects.trim
	check(not trim.twin and trim.helmet.is_visible_in_tree() and game.jet.get_node("MirageClosed").visible,
		"Single pilot, single exhaust and retracted gear")
	var body := game.jet.get_node("MirageBody") as MeshInstance3D
	check(body.get_active_material(1) == body.mesh.surface_get_material(1),
		"Beacon lenses retain their original glass")
	trim.pose(.35, .7, 220, 0)
	for part in ["PortElevon", "StarboardElevon", "Rudder"]:
		check(body.has_node(part) and not body.get_node(part).basis.is_equal_approx(Basis.IDENTITY),
			"Rigid control: " + part)
	key(KEY_Z)
	key(KEY_SPACE)
	check(game.cinema.hint == "Guns armed" and game.cannon.armed and game.cannon.rounds.ammo > 0, "Armed in flight")
	game.plane.throttle = 1.0
	await shot("flight")
	key(KEY_I)
	check(game.panel.dashboard.name == "Mirage" and game.panel.dashboard.has_node("Panel"), "Mirage cockpit")
	await shot("cockpit")
	key(KEY_I)
	check_mission_swaps()
	DirAccess.remove_absolute(game.fleet.path)
	print("Mirage flight: ", "FAILED" if failed else "OK")
	quit(int(failed))


func select_model(model: String) -> void:
	key(KEY_TAB)
	var room = game.hangar
	click(room._slot(room.choices.find(model)).get_center())
	key(KEY_TAB)
	check(game.effects.trim.airframe == model, "Fly " + model)


func check_mission_swaps() -> void:
	var gun = game.cannon
	select_model("Falcon")
	var modes := [gun.Weapon.LONG, gun.Weapon.MAVERICK, gun.Weapon.LONG]
	var missions := [0, 1, game.missions.Board.DUEL]
	for i in missions.size():
		game.missions.launch(missions[i])
		check(gun.mode == modes[i], "Falcon mission start")
		select_model("Mirage")
		check(game.missions.id == missions[i] and gun.mode == modes[i], "It takes over the mission with its weapon")
		key(KEY_R)
		check(game.missions.id == missions[i] and gun.mode == modes[i], "And has it again after a retry")
		var start: Vector3 = game.plane.position
		while gun.mode != gun.Weapon.GUN:
			key(KEY_Z)
		var full: int = gun.rounds.ammo
		key(KEY_SPACE)
		for n in 6:
			game._physics_process(.016)
			game._process(.016)
		check(gun.sight.visible and gun.rounds.count > 0 and gun.rounds.ammo == full - gun.rounds.count, "It fires its guns in the mission")
		check(start.distance_to(game.plane.position) > 1, "Mirage flies")
		select_model("Falcon")
		check(gun.mode == modes[i] and gun.armed and gun.fitted(), "Restore mission weapon")
	game.start(game.RANGE, game.FLYING)
	key(KEY_Z)
	key(KEY_SPACE)
	game._physics_process(.016)
	check(gun.rounds.count > 0, "Falcon fires after switching back")
	select_model("Mirage")
	check(gun.rounds.count == 0 and not gun.armed, "Clear Falcon fire")
	key(KEY_6)
	game._process(.016)
	check(not game.jet.get_node("MirageClosed").visible, "Gear extended on runway")
	key(KEY_1)
	game._process(.016)
	check(game.jet.get_node("MirageClosed").visible, "Gear retracted in flight")
