extends "res://tests/lighting.gd"

func click(p: Vector2) -> void:
	var mouse := InputEventMouseButton.new()
	mouse.button_index = MOUSE_BUTTON_LEFT
	mouse.position = p
	mouse.pressed = true
	game._unhandled_input(mouse)

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	var menu = game.get("settings")
	if not menu:
		push_error("Missing F2 settings")
		quit(1)
		return
	menu.path = "user://test-prefs-%s.json" % Time.get_ticks_usec()
	screen.scaling_3d_scale = 0.7
	screen.add_child(game)
	game.set_physics_process(false)
	check(menu.target == 60 and is_equal_approx(screen.scaling_3d_scale,1.0), "first run applies the 60 FPS target and full ceiling")
	check(game.monitor.enabled == (DisplayServer.get_name() != "headless"), "first run enables GPU timing on a display")
	key(KEY_F2)
	key(KEY_DOWN)
	key(KEY_DOWN)
	key(KEY_LEFT)
	key(KEY_ENTER)
	menu.defaults()
	check(menu.target == 60, "reset enables 60 FPS adaptation")
	menu.restore()
	check(menu.target == 0, "saved Off overrides the default")
	key(KEY_SPACE)
	var pos: Vector3 = game.plane.position
	key(KEY_F2)
	game._physics_process(0.1)
	check(menu.visible and pos == game.plane.position, "settings hold live flight")
	await shot("preferences")
	key(KEY_RIGHT)
	check(game.presentation.quality == 2 and game.life.quality == 2, "live quality preview")
	key(KEY_ESCAPE)
	check(not menu.visible and game.presentation.quality == 1, "cancel restores settings")
	key(KEY_F2)
	key(KEY_DOWN)
	key(KEY_LEFT)
	check(is_equal_approx(screen.scaling_3d_scale,0.9), "manual resolution")
	key(KEY_DOWN)
	key(KEY_RIGHT)
	key(KEY_DOWN)
	key(KEY_RIGHT)
	key(KEY_DOWN)
	key(KEY_LEFT)
	check(menu.target == 60 and menu.metrics and menu.sensitivity < 1, "adaptive, overlay, sensitivity")
	key(KEY_DOWN)
	key(KEY_DOWN)
	key(KEY_RIGHT)
	check(game.weather.day_of_year == 265, "solar calendar preview")
	key(KEY_TAB)
	key(KEY_ENTER)
	key(KEY_D)
	check(menu.bound(KEY_A) == KEY_D and menu.bound(KEY_D) == KEY_A, "swap conflicting bindings")
	key(KEY_DOWN)
	key(KEY_DOWN)
	key(KEY_ENTER)
	key(KEY_Z)
	check(menu.bound(KEY_W) == KEY_Z, "new binding")
	await shot("bindings")
	click(menu.apply_rect().get_center())
	check(not menu.visible and FileAccess.file_exists(menu.path), "click apply")
	menu.defaults()
	menu.restore()
	check(menu.bound(KEY_W) == KEY_Z and menu.metrics and menu.target == 60 and game.weather.day_of_year == 265, "reload preferences")
	var perf = game.monitor
	for i in 12:
		perf.adapt(32.0)
	check(screen.scaling_3d_scale >= 0.59 and screen.scaling_3d_scale < 0.9, "reduce scale within bounds")
	for i in 24:
		perf.adapt(5.0)
	check(is_equal_approx(screen.scaling_3d_scale,0.9), "recover up to requested scale")
	await shot("metrics")
	if DisplayServer.get_name() != "headless":
		print("GPU sample: ", perf.gpu_ms)
	key(KEY_F2)
	key(KEY_TAB)
	click(menu.binding_rect(menu.ACTIONS.keys().find(KEY_I)).get_center())
	key(KEY_U)
	click(menu.apply_rect().get_center())
	key(KEY_I)
	check(not game.instruments, "old binding inactive")
	check(menu.hints("I   Cockpit") == "U   Cockpit", "reference follows the new key")
	key(KEY_U)
	check(game.instruments, "new cockpit binding")
	key(KEY_F1)
	await shot("remapped")
	key(KEY_ESCAPE)
	key(KEY_F2)
	key(KEY_HOME)
	key(KEY_ENTER)
	check(menu.bound(KEY_W) == KEY_W and not menu.metrics and menu.target == 60, "reset defaults")
	await flight_controls(menu)
	DirAccess.remove_absolute(menu.path)
	print("Settings: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func fly(ticks: int, keys := [], hz := 60) -> void:
	for pressed in [true, false]:
		for code in keys:
			var event := InputEventKey.new()
			event.physical_keycode = code
			event.pressed = pressed
			Input.parse_input_event(event)
		Input.flush_buffered_events()
		if pressed:
			for i in ticks:
				game._physics_process(1.0 / hz)

func angles() -> Vector2:
	return Vector2(game.plane.roll,game.plane.pitch)

func flight_controls(menu: Control) -> void:
	# Pre-selector profiles ended at photo resolution.
	var legacy := FileAccess.open(menu.path, FileAccess.WRITE)
	legacy.store_string('{"options":[1,10,1,0,10,1,264,0,0,2]}')
	legacy.close()
	menu.restore()
	check(game.cinema.capture_scale == 2, "Old settings retain photo resolution")
	game.start(3, game.FLYING)
	fly(24, [KEY_RIGHT])
	var bank: float = game.plane.roll
	var heading: float = game.plane.yaw
	fly(60)
	check(bank < -.1 and game.plane.roll == bank and game.plane.yaw < heading, "Right bank holds and keeps turning")
	fly(14, [KEY_DOWN])
	var climb: float = game.plane.pitch
	fly(30)
	check(climb > .05 and game.plane.pitch == climb and game.plane.roll == bank, "Pitch and bank hold independently")
	banked_pitch()
	manual_flight()
	game.start(3, game.FLYING)
	fly(15, [KEY_RIGHT, KEY_UP])
	var held := angles()
	key(KEY_F2)
	var index: int = menu.TITLES.find("Flight controls")
	if index < 0:
		check(false, "Missing Flight controls selector")
		return
	key(KEY_UP)
	check(menu.focus == index and menu.rate_based, "Old settings default to rate-based")
	key(KEY_RIGHT)
	await shot("flight-controls")
	key(KEY_ESCAPE)
	fly(10)
	check(menu.rate_based and held == angles(), "Cancel preserves rate-based flight and attitude")
	key(KEY_F2)
	click(menu.binding_rect(index).get_center())
	key(KEY_ENTER)
	menu.defaults()
	menu.restore()
	check(not menu.rate_based and game.cinema.capture_scale == 2, "Auto-level survives save and reload")
	fly(120)
	check(angles().length() < .01, "Reloaded auto-level releases held attitude")
	game.start(3, game.FLYING)
	fly(15, [KEY_D, KEY_UP])
	check(angles().distance_to(Vector2(-.847018, -.253854)) < .00001, "Original auto-level press response")
	fly(30)
	check(angles().distance_to(Vector2(-.120509, -.114064)) < .00001, "Original auto-level release response")
	key(KEY_F2)
	key(KEY_HOME)
	key(KEY_ENTER)
	menu.restore()
	check(menu.rate_based, "Reset and save restore rate-based flight")

func banked_pitch() -> void:
	game.start(3, game.FLYING)
	fly(15, [KEY_DOWN])
	var level_pull: float = game.plane.pitch
	for bank_key in [KEY_RIGHT, KEY_LEFT]:
		game.start(3, game.FLYING)
		fly(34, [bank_key])
		var bank: float = game.plane.roll
		fly(15)
		# Compare with the same banked turn without pitch input.
		var coasting: float = game.plane.yaw
		fly(15)
		var normal_turn: float = game.plane.yaw - coasting
		for pitch_key in [KEY_DOWN, KEY_UP]:
			game.start(3, game.FLYING)
			fly(34, [bank_key])
			fly(15, [pitch_key])
			var pull := level_pull if pitch_key == KEY_DOWN else -level_pull
			var extra_turn: float = game.plane.yaw - coasting
			check(is_equal_approx(game.plane.pitch, pull * cos(bank)), "Bank reduces vertical pitch")
			check(absf(extra_turn - pull * sin(bank)) < .001, "Pitch turns toward the bank, dive away")
			var held := angles()
			fly(15)
			check(angles() == held and game.plane.roll == bank, "Release holds bank and new pitch")
			check(is_equal_approx(game.plane.yaw - coasting - extra_turn, normal_turn),
				"Release stops extra turn")

func manual_flight() -> void:
	var both := [KEY_RIGHT,KEY_UP]
	var counter := [KEY_LEFT,KEY_DOWN]
	game.start(3, game.FLYING)
	fly(1,both)
	var first := angles()
	fly(14,both)
	var diagonal := angles()
	check(first.x < 0 and first.y < 0 and first.length() * 15 < diagonal.length(), "Gentle onset on both axes")
	fly(30, both + counter)
	check(angles() == diagonal, "Opposing arrows cancel without leveling")
	fly(60)
	check(angles() == diagonal, "Both axes hold after release")
	fly(15,counter)
	check(angles().length() < 0.00001, "Equal opposite input levels both axes")
	game.start(3, game.FLYING)
	fly(30,both,120)
	check(angles().is_equal_approx(diagonal), "Same press at 120 Hz")
	# At full bank most of the pitch input goes into turning, not diving.
	fly(210,both)
	var limits := angles()
	fly(8,both)
	fly(10)
	check(angles() == limits and limits.is_equal_approx(Vector2(-1.36,-.77)), "Both limits hold without overshoot")
	game.pad.axes[JOY_AXIS_LEFT_Y] = .8
	fly(50)
	game.pad.axes.clear()
	fly(180)
	check(angles().x == limits.x and absf(angles().y) < .01, "Pad centers only pitch")
	game.start(3,game.FLYING)
	game.pad.axes[JOY_AXIS_LEFT_X] = -.7
	fly(20, [KEY_RIGHT])
	check(angles().x < 0, "Held key takes priority over pad")
	fly(40)
	check(angles().x > 0, "Active pad retakes control on release")
	game.pad.axes.clear()
	for route in [6,game.RECOVERY]:
		game.start(route,game.FLYING)
		var guide = game.runway if route == 6 else game.deck
		fly(7,both)
		var bank := angles().x
		fly(60,[KEY_S])
		check(guide.assist and absf(angles().x) < .05 * absf(bank), "Assist levels manual bank on route %s" % route)
		fly(8,counter)
		var takeover := angles()
		fly(20)
		check(not guide.assist and takeover == angles(), "Arrows cancel assist and hold on route %s" % route)
