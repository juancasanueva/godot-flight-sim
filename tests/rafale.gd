extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")


func test() -> void:
	if "Rafale" not in Aircraft.available():
		screen.free()
		push_error("Missing Dassault Rafale M")
		quit(1)
		return
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://rafale-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	check_aircraft_selector(room)
	if "Typhoon" in room.choices:
		click(room._slot(room.choices.find("Typhoon")).get_center())
		key(KEY_5)
	click(room._slot(room.choices.find("Rafale")).get_center())
	var parked: Node3D = room.effects.get_parent()
	check(parked.has_node("RafaleBody") and room.loadout.available and room.loadout.selected == room.loadout.kit.full, "It carries its own weapons")
	key(KEY_5)
	if room.view != room.loadout.VIEW:
		key(KEY_5)
	check(room.view == room.loadout.VIEW, "5 opens the loadout")
	room.advance(1)
	await shot("rafale")
	key(KEY_2)
	key(KEY_O)
	room.advance(1)
	check(room.hinge.has_node("RafaleCanopy") and room.hinge.has_node("RafaleFrame") and room.hinge.has_node("RafaleRearGlass")
		and parked.has_node("RafaleWindscreen") and room.hinge.rotation.z < -.45 and room.hinge.position.x > .4, "Canopy hinged on the starboard sill")
	await shot("canopy")
	key(KEY_O)
	key(KEY_3)
	room.advance(1)
	await shot("gear")
	key(KEY_4)
	game.set_process(false)
	key(KEY_SPACE)
	room.advance(2.2)
	check(room.turbines.rotors.size() == 2 and room.effects.trim.pilot.visible, "Startup of both engines")
	await shot("engine")
	key(KEY_SPACE)
	game.set_process(true)
	check(game.state == game.FLYING and game.jet.has_node("RafaleBody"), "Fly Rafale M")
	var trim = game.effects.trim
	check(trim.twin and trim.helmet.is_visible_in_tree() and game.jet.get_node("RafaleClosed").visible,
		"Single pilot, two exhausts and retracted gear")
	var body := game.jet.get_node("RafaleBody") as MeshInstance3D
	check(body.get_active_material(1) == body.mesh.surface_get_material(1),
		"Beacon lenses retain their original glass")
	trim.pose(.35, .7, 220, 0)
	for part in ["PortElevon", "StarboardElevon", "PortCanard", "StarboardCanard", "Rudder"]:
		check(body.has_node(part) and not body.get_node(part).basis.is_equal_approx(Basis.IDENTITY),
			"Rigid control: " + part)
	key(KEY_Z)
	key(KEY_SPACE)
	check(game.cinema.hint == "Guns armed" and game.cannon.armed and game.cannon.rounds.ammo > 0, "Armed in flight")
	game.plane.throttle = 1.0
	await shot("flight")
	key(KEY_I)
	check(game.panel.dashboard.name == "Rafale" and game.panel.dashboard.has_node("LevelDisplay"), "Cockpit of its own")
	key(KEY_I)
	check_gear(trim)
	check_deck()
	check_mission_swaps()
	DirAccess.remove_absolute(game.fleet.path)
	print("Rafale flight: ", "FAILED" if failed else "OK")
	quit(int(failed))


## The doors in front of the legs open for them and shut again; the main legs fold forward.
func check_gear(trim: Node3D) -> void:
	var port: Node3D = trim.gear.get_node("PortGear")
	var bays: Array = trim.shutters.keys()
	check(bays.size() == 3, "Three doors that shut again")
	for step in [[0.0, false, false], [.5, true, true], [1.0, true, false]]:
		trim.extension = step[0]
		trim.update(0, step[0] > 0, 0, false)
		check(bays.all(func(door): return door.visible == step[1] and (absf(door.rotation.z) > 1.0) == step[2]), "Doors of the gear at %.1f" % step[0])
		check(game.jet.get_node("RafaleClosed").visible != step[1], "Closed belly at %.1f" % step[0])
	check(port.rotation.is_zero_approx(), "The leg stands")
	trim.extension = .55
	trim.update(0, true, 0, false)
	check((port.transform * port.wheel.position).z < port.position.z - .2, "The wheel comes from the front")
	trim.extension = 0.0
	trim.update(0, false, 0, false)


## The tail hook: up on a runway and on the catapult, down behind the ship and in the wires.
func check_deck() -> void:
	var hook: Node3D = game.effects.trim.tail_hook
	for step in [[game.LAUNCH, false], [game.RECOVERY, true]]:
		game.start(step[0], game.FLYING)
		game._process(.016)
		check((hook.rotation.x > .8) == step[1] and (hook.rotation.x < .01) != step[1], "%s: hook at %.2f" % [game.start_name(step[0]), hook.rotation.x])
	var tip: Vector3 = hook.global_transform * hook.get_aabb().get_endpoint(1)
	var tire: MeshInstance3D = game.effects.trim.gear.get_node("PortGear/Wheel")
	check(tip.y < game.jet.global_position.y - 1.2 and tip.y > (tire.global_transform * tire.get_aabb()).position.y, "It ends above the deck")
	for i in 2400:
		var before: Vector3 = game.plane.position
		if not game.deck.drive(game.plane, 1.0 / 60, Vector3.ZERO, -1):
			game.runway.step(game.plane, 1.0 / 60, Vector3.ZERO, -1)
		game.deck.contact(game.plane, before)
		if game.deck.landed or game.deck.hard_contact:
			break
	game._process(.016)
	check(game.deck.landed and hook.rotation.x > .8, "Down in the wire: %s, %.2f" % [game.deck.status(), hook.rotation.x])
	game.start(game.RANGE, game.FLYING)
	game._process(.016)
	check(is_zero_approx(hook.rotation.x), "And up again")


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
		select_model("Rafale")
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
		check(start.distance_to(game.plane.position) > 1, "Rafale flies")
		select_model("Falcon")
		check(gun.mode == modes[i] and gun.armed and gun.fitted(), "Restore mission weapon")
	game.start(game.RANGE, game.FLYING)
	key(KEY_Z)
	key(KEY_SPACE)
	game._physics_process(.016)
	check(gun.rounds.count > 0, "Falcon fires after switching back")
	select_model("Rafale")
	check(gun.rounds.count == 0 and not gun.armed, "Clear Falcon fire")
	key(KEY_6)
	game._process(.016)
	check(not game.jet.get_node("RafaleClosed").visible, "Gear extended on runway")
	key(KEY_1)
	game._process(.016)
	check(game.jet.get_node("RafaleClosed").visible, "Gear retracted in flight")
