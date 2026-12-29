extends "res://tests/gunnery.gd"

class TestPad extends "res://flight/pilot/controller.gd":
	func joy_name(id: int) -> String:
		return "PRODUCTS CH COMBATSTICK USB" if id == 3 else "Gamepad"

func button(code: JoyButton, down: bool, device := 3) -> void:
	var event := InputEventJoypadButton.new()
	event.device = device
	event.button_index = code
	event.pressed = down
	screen.push_input(event, true)

func press(code: JoyButton) -> InputEventJoypadButton:
	var event := InputEventJoypadButton.new()
	event.device = 3
	event.button_index = code
	event.pressed = true
	return event


## Button 7 leans in to the instruments and back, as J does.
func check_lean() -> void:
	game.panel.select_aircraft("Falcon")
	game.instruments = true
	game.move_camera(0)
	button(JOY_BUTTON_START, true, 1)
	button(JOY_BUTTON_START, false, 1)
	check(not game.panel.reading and game.state == game.PAUSED, "Start still pauses on a gamepad")
	button(JOY_BUTTON_GUIDE, true)
	button(JOY_BUTTON_GUIDE, false)
	check(game.state == game.FLYING, "Button 6 resumes")
	button(JOY_BUTTON_GUIDE, true)
	button(JOY_BUTTON_GUIDE, false)
	check(game.state == game.PAUSED, "And pauses")
	button(JOY_BUTTON_GUIDE, true)
	button(JOY_BUTTON_GUIDE, false)
	game.orbit = Vector2(.5, 0)
	button(JOY_BUTTON_START, true)
	button(JOY_BUTTON_START, false)
	game.move_camera(1)
	game.move_camera(1)
	check(game.panel.reading and game.panel.closeness > .9 and game.orbit.length() < .01, "Button 7 leans in")
	button(JOY_BUTTON_START, true)
	button(JOY_BUTTON_START, false)
	game.move_camera(1)
	check(not game.panel.reading and game.panel.closeness < .1, "And leans back")
	check(game.state == game.FLYING, "Without a pause")


func test() -> void:
	screen.size = Vector2i(1600, 900)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	game.pad = TestPad.new()
	screen.add_child(game)
	game.set_process(false)
	game.set_physics_process(false)
	game.start(game.RANGE, game.FLYING)
	var gun = game.cannon.rounds
	button(JOY_BUTTON_A, true)
	button(JOY_BUTTON_A, false)
	ticks(2)
	check(game.state == game.FLYING and gun.count == 0, "Safe trigger does not pause")
	var elapsed: float = gun.elapsed
	var weapon = game.cannon.Weapon
	for mode in [weapon.GUN, weapon.SHORT, weapon.LONG, weapon.MAVERICK, weapon.SAFE]:
		button(JOY_BUTTON_B, true)
		button(JOY_BUTTON_B, false)
		check(game.cannon.mode == mode and gun.elapsed == elapsed, "Combatstick cycles weapons without restarting")
	button(JOY_BUTTON_B, true, 1)
	button(JOY_BUTTON_B, false, 1)
	check(gun.elapsed == elapsed and game.missions.question.open(), "Gamepad B asks first")
	button(JOY_BUTTON_B, true, 1)
	button(JOY_BUTTON_B, false, 1)
	check(gun.elapsed == 0 and game.state == game.FLYING, "And restarts the route when pressed again")
	key(KEY_Z)
	button(JOY_BUTTON_A, true)
	ticks(8)
	var shots: int = gun.count
	check(shots > 1, "Combatstick trigger holds a burst")
	button(JOY_BUTTON_A, false)
	ticks(5)
	check(gun.count == shots, "Trigger release stops fire")
	space(true)
	button(JOY_BUTTON_A, true)
	button(JOY_BUTTON_A, false)
	ticks(5)
	check(gun.count > shots, "Trigger release leaves Space firing")
	space(false)
	button(JOY_BUTTON_A, true)
	ticks(4)
	game.pad.connection(3, false)
	shots = gun.count
	ticks(5)
	check(gun.count == shots, "Disconnect stops firing")

	game.start(game.RANGE, game.FLYING)
	key(KEY_Z)
	key(KEY_Z)
	game.orbit.y = -.14
	ticks(1)
	button(JOY_BUTTON_A, true)
	button(JOY_BUTTON_A, false)
	check(game.cannon.missiles.shots.is_empty(), "No launch without SHOOT")
	key(KEY_Z)
	ticks(1)
	check(game.cannon.sight.targets.shoot, "Long-range launch cue")
	button(JOY_BUTTON_A, true)
	ticks(12)
	check(game.cannon.missiles.shots.size() == 1, "One missile per trigger pull")
	button(JOY_BUTTON_A, false)

	game.start(game.RANGE, game.FLYING)
	button(JOY_BUTTON_DPAD_UP, true, 1)
	game.move_camera(.1)
	button(JOY_BUTTON_DPAD_UP, false, 1)
	check(game.orbit == Vector2.ZERO, "Gamepad D-pad does not orbit")
	var directions := {
		JOY_BUTTON_DPAD_UP: Vector2.UP, JOY_BUTTON_DPAD_RIGHT: Vector2.LEFT,
		JOY_BUTTON_DPAD_DOWN: Vector2.DOWN, JOY_BUTTON_DPAD_LEFT: Vector2.RIGHT,
	}
	for inside in [false, true]:
		game.instruments = inside
		for code in directions:
			game.move_camera(0)
			var pose: Basis = game.camera.basis
			button(code, true)
			game.move_camera(.1)
			check(game.orbit.dot(directions[code]) > .1 and not pose.is_equal_approx(game.camera.basis),
				"Hat moves the camera: %s cockpit: %s" % [code, inside])
			button(code, false)
			var left: Vector2 = game.orbit
			game.move_camera(1)
			check(not game.dragging, "The hat does not capture the mouse")
			if inside:
				check(game.orbit == left, "The cockpit view stays where the hat left it")
				key(KEY_J)
				game.move_camera(1)
				key(KEY_J)
				game.move_camera(1)
			game.move_camera(1)
			check(game.orbit.length() < .01 and game.panel.closeness == 0, "Recenter; J does it in the cockpit")
	key(KEY_H)
	game.orbit.x = 1
	game.move_camera(1)
	check(game.orbit.x == 1, "The view also stays with the interior hidden")
	key(KEY_J)
	game.move_camera(1)
	game.move_camera(1)
	check(game.orbit.length() < .01, "J still recenters it")
	key(KEY_H)
	button(JOY_BUTTON_DPAD_LEFT, true)
	button(JOY_BUTTON_DPAD_UP, true)
	game.move_camera(.25)
	check(game.orbit.x > .1 and game.orbit.y < -.1, "Diagonal cockpit look")
	button(JOY_BUTTON_DPAD_LEFT, false)
	button(JOY_BUTTON_DPAD_UP, false)
	button(JOY_BUTTON_DPAD_DOWN, true)
	for i in 30:
		game.move_camera(.05)
	check(is_equal_approx(game.orbit.y, 1.13), "Down respects cockpit look limit")
	button(JOY_BUTTON_DPAD_DOWN, false)
	check(game.pad.stick() == Vector3.ZERO and game.pad.power() == 0, "Looking never steers or throttles")
	check_lean()
	game.cinema.replay = true
	game.cinema.hint = ""
	button(JOY_BUTTON_START, true)
	button(JOY_BUTTON_START, false)
	check(game.cinema.replay and game.cinema.hint.is_empty(), "Button 7 exports no film")
	key(KEY_J)
	check(not game.cinema.hint.is_empty(), "J does")
	game.cinema.replay = false
	key(KEY_P)
	var initial: Vector2 = game.cinema.orbit
	button(JOY_BUTTON_DPAD_RIGHT, true)
	game.move_camera(.25)
	button(JOY_BUTTON_DPAD_RIGHT, false)
	check(game.cinema.orbit.x < initial.x, "Hat also orbits in photo mode")
	key(KEY_P)
	game.start(0, game.FLYING)
	key(KEY_M)
	button(JOY_BUTTON_DPAD_DOWN, true)
	button(JOY_BUTTON_DPAD_DOWN, false)
	button(JOY_BUTTON_A, true)
	button(JOY_BUTTON_A, false)
	check(game.route == 1 and game.state == game.FLYING and not game.chart.visible, "Hat selects and trigger launches a route")
	quit(int(failed))
