extends "res://tests/controls.gd"

func move(delta: Vector2) -> void:
	var event := InputEventMouseMotion.new()
	event.relative = delta
	screen.push_input(event, true)

func button(which: MouseButton, pressed: bool) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = which
	event.pressed = pressed
	screen.push_input(event, true)

func fly(frames: int) -> void:
	for i in frames:
		game._physics_process(1.0 / 60)
	game._process(1.0 / 60)

func hold(code: Key, frames: int) -> void:
	for pressed in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = code
		event.pressed = pressed
		Input.parse_input_event(event)
		Input.flush_buffered_events()
		if pressed:
			fly(frames)

func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_process(false)
	game.set_physics_process(false)
	var menu = game.settings
	menu.path = "user://mouse-aim-test.json"
	menu.defaults()
	key(KEY_F2)
	var sensitivity: int = menu.TITLES.find("Mouse sensitivity")
	if sensitivity < 0:
		push_error("Missing mouse sensitivity setting")
		quit(1)
		return
	var controls: int = menu.TITLES.find("Flight controls")
	for i in 2:
		click(menu.binding_rect(controls).end - Vector2(10,10))
	click(menu.binding_rect(sensitivity).end - Vector2(10,10))
	key(KEY_ENTER)
	menu.defaults()
	menu.restore()
	check(menu.CONTROL_MODES[menu.values[controls]] == "Mouse Stick" and is_equal_approx(menu.mouse_sensitivity, 1.1),
		"Mouse Stick and sensitivity survive save and reload")
	game.start(3, game.FLYING)
	fly(1)
	await process_frame
	await process_frame
	var aim = game.mouse_aim
	check(aim.visible, "Steering circle visible in flight")
	var heading: float = game.plane.yaw
	var origin := Vector2(screen.size) * .5
	check(aim.pointer.is_equal_approx(origin), "Start at screen center")
	move(Vector2(230, -85))
	var goal := origin + Vector2(253, -93.5)
	check(aim.pointer.distance_to(goal) < 1, "Pointer follows sensitivity")
	fly(18)
	check(game.plane.roll < -.05 and game.plane.pitch > .01 and game.plane.yaw < heading,
		"Pointing upper right banks, climbs and turns right")
	fly(240)
	var height: float = game.plane.position.y
	heading = game.plane.yaw
	fly(60)
	check(aim.pointer.distance_to(goal) < 1, "Pointer stays fixed while turning")
	check(game.plane.yaw < heading - .05 and game.plane.position.y > height + 5,
		"A stationary offset keeps turning and climbing")
	button(MOUSE_BUTTON_RIGHT, true)
	move(Vector2(-150, 100))
	button(MOUSE_BUTTON_RIGHT, false)
	check(aim.pointer.distance_to(goal) < 1 and game.orbit != Vector2.ZERO, "Free look never steers")
	key(KEY_Z)
	button(MOUSE_BUTTON_LEFT, true)
	fly(3)
	button(MOUSE_BUTTON_LEFT, false)
	check(game.cannon.rounds.count > 0, "Mouse Stick preserves left-click fire")
	key(KEY_F2)
	move(Vector2(200, 200))
	check(aim.pointer.distance_to(goal) < 1, "Settings motion never steers")
	click(menu.binding_rect(controls).end - Vector2(10,10))
	key(KEY_ESCAPE)
	check(aim.pointer.distance_to(goal) < 1, "Cancel keeps the current stick position")
	move(Vector2(-226, 82))
	fly(240)
	heading = game.plane.yaw
	fly(60)
	check(absf(game.plane.roll) < .001 and absf(game.plane.pitch) < .001
		and absf(game.plane.yaw - heading) < .001, "Near center levels out and stops turning")
	move(Vector2(50, 0))
	fly(90)
	var gentle: float = absf(game.plane.roll)
	move(Vector2(200, 0))
	fly(90)
	check(gentle > .01 and -game.plane.roll > 2 * gentle, "Larger offsets bank more steeply")
	hold(KEY_LEFT, 24)
	check(game.plane.roll > 0, "Keyboard overrides mouse")
	fly(1)
	check(aim.pointer.is_equal_approx(origin), "Keyboard clears the previous mouse command")
	move(Vector2(200, 0))
	key(KEY_R)
	fly(1)
	check(aim.pointer.is_equal_approx(origin), "Retry centers steering")
	move(Vector2(-5000, 5000))
	fly(45)
	check(game.plane.roll > 0 and game.plane.roll < PI/2 and game.plane.pitch < 0,
		"Extreme lower-left aim stays upright")
	key(KEY_I)
	fly(1)
	await process_frame
	check(aim.visible and not game.hud.visible, "Cockpit has its own pointer")
	key(KEY_ESCAPE)
	await process_frame
	check(not aim.visible, "Pause releases the cursor")
	key(KEY_ENTER)
	key(KEY_R)
	button(MOUSE_BUTTON_RIGHT, true)
	move(Vector2(430, 0))
	fly(1)
	button(MOUSE_BUTTON_RIGHT, false)
	move(Vector2(1, 0))
	check(aim.pointer.distance_to(origin) < 2, "Leaving free look does not swing steering to the camera")
	for route in [6, game.RECOVERY]:
		game.start(route, game.FLYING)
		move(Vector2(180, -80))
		hold(KEY_S, 12)
		fly(12)
		check(game.runway.assist or game.deck.assist, "Braking engages landing assist on route %d" % route)
		move(Vector2(140, 0))
		fly(1)
		check(not game.runway.assist and not game.deck.assist, "Steering resumes manual approach")
	game.start(3, game.FLYING)
	move(Vector2(300, 0))
	key(KEY_F2)
	click(menu.binding_rect(controls).end - Vector2(10,10))
	key(KEY_ENTER)
	menu.defaults()
	menu.restore()
	check(menu.CONTROL_MODES[menu.values[controls]] == "Mouse Aim", "Mouse Aim is a separate saved choice")
	fly(30)
	check(absf(game.plane.roll) < .001, "Changing modes clears the previous steering input")
	var initial: Vector2 = aim.pointer
	move(Vector2(230, -85))
	check(aim.pointer.distance_to(initial + Vector2(253, -93.5)) < 1, "Mouse Aim uses the same sensitivity")
	# A cockpit view turned away for good must not take the steering with it.
	var held: Vector3 = aim.direction
	key(KEY_I)
	game.orbit.x = 1.5
	game.move_camera(1)
	check(game.orbit.x == 1.5, "Cockpit view stays turned")
	move(Vector2(40, 0))
	check(held.signed_angle_to(aim.direction, Vector3.UP) < -.01, "The mouse still steers with the aim out of view")
	aim.direction = held
	key(KEY_I)
	game.move_camera(1)
	var ray: Vector3 = game.camera.project_ray_normal(aim.pointer)
	fly(18)
	check(game.plane.roll < -.05 and game.plane.pitch > .01, "Mouse Aim banks and climbs")
	fly(300)
	check(game.plane.attitude().z.dot(-ray) > .9999 and absf(game.plane.roll) < .02,
		"Mouse Aim settles on the selected direction and rolls level")
	key(KEY_F2)
	click(menu.binding_rect(controls).position + Vector2(10,10))
	key(KEY_ENTER)
	fly(1)
	check(aim.pointer.is_equal_approx(origin), "Switching back to Mouse Stick starts centered")
	print("Mouse controls: ", "FAILED" if failed else "OK")
	quit(int(failed))
