extends "res://tests/lighting.gd"


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	if not room.get("boarding"):
		push_error("Hangar must fit ground equipment")
		quit(1)
		return
	var parked: Transform3D = game.jet.transform
	for i in room.choices.size():
		var jet: String = room.effects.trim.airframe
		var rotor: Node3D = room.turbines.rotors[0]
		var rest := rotor.transform
		check(room.boarding.ladder.is_visible_in_tree() and room.maintenance.worker.is_visible_in_tree(),
			jet + ": staffed and chocked on arrival")
		await shot(jet + "-parked")
		key(KEY_G)
		room.advance(.65)
		check(room.service_amount > 0 and room.service_amount < 1, "Progressive withdrawal")
		room.advance(1.2)
		check(not room.boarding.ladder.is_visible_in_tree() and not room.boarding.chocks.is_visible_in_tree(),
			"Ground equipment clear of jet")
		key(KEY_G)
		room.advance(2)
		check(room.boarding.ladder.is_visible_in_tree(), "Restore equipment")
		key(KEY_SPACE)
		var pilot: Node3D = room.effects.trim.pilot
		check(room.effects.trim.helmet.is_visible_in_tree(), jet + ": pilot visible immediately on startup")
		if pilot.has_node("RearPilot"):
			check(pilot.get_node("RearPilot/RearHelmet").is_visible_in_tree(), jet + ": rear seat occupied")
		room.advance(1.3)
		check(room.starting and rotor.transform.is_equal_approx(rest), "Rotors stopped during clearance")
		room.advance(.8)
		check(room.service_amount == 0 and not room.boarding.chocks.is_visible_in_tree(), "Clear before power")
		check(not rotor.transform.is_equal_approx(rest), jet + ": turbine starts turning")
		check(pilot.is_visible_in_tree(), jet + ": crew remains visible during spool-up")
		var aim: Vector3 = room.camera.position.direction_to(room.turbines.center)
		check(aim.dot(-room.camera.basis.z) > .99, "Startup shot follows the engine")
		await shot(jet + "-spin")
		check(game.jet.transform == parked, "Only the preview starts up")
		key(KEY_ESCAPE)
		key(KEY_TAB)
		check(not pilot.is_visible_in_tree(), jet + ": empty cockpit on next visit")
		check(not room.starting and room.service_amount == 1 and rotor.transform.is_equal_approx(rest),
			"Cancel restores a parked, powered-down jet")
		key(KEY_RIGHT)
	quit(1 if failed else 0)
