extends "res://tests/lighting.gd"

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var spawn: Transform3D = game.jet.transform
	key(KEY_TAB)
	var hangar = game.get("hangar")
	if hangar == null or not hangar.visible:
		push_error("Tab opens the inspection hangar")
		quit(1)
		return
	await shot("hangar")
	var before: Vector3 = hangar.camera.position
	var drag := InputEventMouseMotion.new()
	drag.button_mask = MOUSE_BUTTON_MASK_LEFT
	drag.relative = Vector2(220,0)
	game._unhandled_input(drag)
	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	wheel.pressed = true
	game._unhandled_input(wheel)
	hangar.advance(0.5)
	check(hangar.camera.position.distance_to(before) > 3 and hangar.camera.position.length() < before.length(),
		"orbit and zoom the local camera")
	key(KEY_2)
	hangar.advance(1.0)
	await shot("inspection")
	check(not hangar.effects.trim.pilot.is_visible_in_tree() and not hangar.effects.trim.helmet.is_visible_in_tree(),
		"Hangar cockpit is empty")
	check(hangar.camera.position.z < -2 and game.route == 0, "canopy preset, no route change")
	key(KEY_SPACE)
	hangar.advance(2.4)
	await shot("startup")
	check(hangar.starting and game.jet.transform == spawn, "startup keeps live position")
	key(KEY_ESCAPE)
	check(not hangar.visible and not screen.disable_3d and game.state == game.READY, "cancel to menu")
	key(KEY_TAB)
	key(KEY_SPACE)
	key(KEY_SPACE)
	check(game.state == game.FLYING and not hangar.visible, "skip intro")
	check(game.effects.trim.pilot.is_visible_in_tree() and game.effects.trim.helmet.is_visible_in_tree(),
		"Flight cockpit keeps its pilot and helmet")
	game.start(0)
	key(KEY_TAB)
	key(KEY_SPACE)
	hangar.advance(7.0)
	check(game.state == game.FLYING and not hangar.visible, "timed launch")
	key(KEY_G)
	game.move_camera(0.1)
	var anchor: Vector3 = game.camera.position
	game.move_camera(0.1)
	check(anchor == game.camera.position, "first flyby uses tripod")
	for i in 2:
		var cut := InputEventKey.new()
		cut.keycode = KEY_G
		cut.shift_pressed = true
		cut.pressed = true
		game._unhandled_input(cut)
		game.move_camera(0.1)
		var start: Vector3 = game.camera.position
		game.move_camera(1)
		check(game.cinema.tracking and game.camera.position.distance_to(start) > 1, "moving shot %d" % i)
		await shot("reel%d" % i)
	key(KEY_G)
	game.plane.speed = 325
	game.move_camera(.1)
	check(game.camera_surge > 0.1, "inertia on acceleration")
	key(KEY_ESCAPE)
	key(KEY_TAB)
	key(KEY_SPACE)
	check(game.state == game.FLYING and game.plane.position == spawn.origin, "resume without intro")
	key(KEY_P)
	key(KEY_TAB)
	check(game.cinema.drone and not hangar.visible, "photo drone still owns Tab")
	print("Showroom: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
