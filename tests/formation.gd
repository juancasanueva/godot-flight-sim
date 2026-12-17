extends "res://tests/lighting.gd"


func change_pattern() -> void:
	var event := InputEventKey.new()
	event.keycode = KEY_COMMA
	event.shift_pressed = true
	event.pressed = true
	game._unhandled_input(event)


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_COMMA)
	key(KEY_SPACE)
	var lead: Transform3D = game.jet.transform
	key(KEY_COMMA)
	if not game.get("formation") or not game.cinema.tracking:
		push_error("Comma during flight should bring two wingmen into a wide tracking shot")
		quit(1)
		return
	var group = game.formation
	var pair = group.wingmen
	check(pair.jets.size() == 2 and game.jet.transform == lead, "Join without moving the player")
	var dt := 1.0 / 60
	for i in 150:
		game._physics_process(dt)
	var live: Transform3D = pair.jets[0].transform
	for i in 4:
		game.move_camera(.1)
		check(group.shot == i and game.cinema.tracking, "Formation shot %d" % i)
		for jet in [game.jet, pair.jets[0], pair.jets[1]]:
			check(game.camera.is_position_in_frustum(jet.position), "Framing the entire group")
		await shot("formation-%d" % i)
		key(KEY_PERIOD)
	check(not game.cinema.tracking and pair.jets.size() == 2, "Back to normal flight with escorts")
	key(KEY_PERIOD)
	change_pattern()
	check(pair.pattern == 1, "Change formation independently of the camera")
	key(KEY_P)
	key(KEY_COMMA)
	game._physics_process(.4)
	check(pair.jets[0].transform == live and game.cinema.photo, "Photo mode freezes and owns input")
	key(KEY_P)
	key(KEY_L)
	key(KEY_HOME)
	game._process(dt)
	check(game.cinema.replay and pair.jets[0].position.distance_to(live.origin) > 200,
		"Replay rewinds the wingmen with the player")
	var first: Vector3 = pair.jets[0].position
	game.cinema.seek(dt)
	game._process(0)
	var second: Vector3 = pair.jets[0].position
	game.cinema.seek(dt * .5)
	game._process(0)
	check(first.distance_to(second) > 1 and pair.jets[0].position.distance_to(first.lerp(second, .5)) < .01,
		"Slow-motion replay interpolates escorts between physics samples")
	key(KEY_ESCAPE)
	check(pair.jets[0].transform == live and not game.cinema.tracking, "Replay restores live formation")
	for code in [KEY_G, KEY_X, KEY_I, KEY_V, KEY_C]:
		key(KEY_PERIOD)
		key(code)
		check(group.shot == -1 and pair.jets.size() == 2, "Other cameras keep wingmen in flight")
		if code == KEY_G:
			check(game.cinema.tracking and game.cinema.station == 0, "Flyby takes over")
		if code == KEY_X:
			check(game.cinema.station == 1, "Spotter takes over")
	key(KEY_PERIOD)
	key(KEY_ESCAPE)
	game._physics_process(.4)
	check(pair.jets[0].transform == live, "Pause freezes the formation")
	key(KEY_SPACE)
	key(KEY_COMMA)
	check(pair.jets.is_empty() and not game.cinema.tracking, "Dismiss the pair and leave tracking")
	game._physics_process(dt)
	key(KEY_L)
	key(KEY_HOME)
	game._process(dt)
	check(pair.jets.size() == 2 and pair.visible, "Scrub back to the recorded formation")
	key(KEY_ESCAPE)
	check(pair.jets.is_empty(), "Resume solo without replay ghosts")
	key(KEY_COMMA)
	key(KEY_R)
	check(pair.jets.is_empty() and not game.cinema.tracking, "A new sortie starts solo")
	key(KEY_6)
	key(KEY_COMMA)
	check(pair.jets.is_empty() and not game.cinema.tracking, "Do not spawn wingmen on the runway")
	key(KEY_1)
	key(KEY_COMMA)
	game.plane.position.y = 25.0
	game._physics_process(dt)
	check(game.state == game.FLYING and pair.jets.is_empty() and not game.cinema.tracking,
		"Wingmen clear the approach without interrupting flight")
	key(KEY_R)
	key(KEY_COMMA)
	game.plane.position.y = .3
	game._physics_process(dt)
	check(game.state == game.CRASH and pair.jets.is_empty(), "Crash releases the formation camera and jets")
	quit(1 if failed else 0)
