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
	if menu.TITLES.size() != 15:
		check(false, "Missing Scenery draw distance in Flight & graphics")
		quit(1)
		return
	draw_distance(menu)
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
	check(menu.bound(KEY_Z) == KEY_W, "Throttle and gun toggle swap without sharing a shortcut")
	# Pre-target profiles could already have reassigned lighting and used Z or U.
	var old_profile = JSON.parse_string(FileAccess.get_file_as_string(menu.path))
	old_profile.erase("key_layout")
	old_profile.keys.erase(str(KEY_Z))
	old_profile.keys.erase(str(KEY_U))
	old_profile.keys[str(KEY_T)] = KEY_F3
	old_profile.keys[str(KEY_B)] = KEY_U
	var file := FileAccess.open(menu.path, FileAccess.WRITE)
	file.store_string(JSON.stringify(old_profile))
	file.close()
	menu.defaults()
	menu.restore()
	check(menu.bound(KEY_W) == KEY_Z and menu.bound(KEY_A) == KEY_D and menu.bound(KEY_Z) != KEY_Z,
		"Legacy bindings survive an occupied gun shortcut")
	check(menu.bound(KEY_B) == KEY_U and menu.bound(KEY_U) != KEY_U,
		"An existing weather shortcut survives the lighting swap")
	check(menu.bound(KEY_U) == KEY_F3 and menu.bound(KEY_T) == KEY_T,
		"A custom lighting shortcut stays with lighting, leaving T for target cycling")
	old_profile.keys[str(KEY_U)] = KEY_F4
	old_profile.keys[str(KEY_B)] = KEY_B
	file = FileAccess.open(menu.path, FileAccess.WRITE)
	file.store_string(JSON.stringify(old_profile))
	file.close()
	menu.defaults()
	menu.restore()
	check(menu.bound(KEY_U) == KEY_F3 and menu.bound(KEY_T) == KEY_F4,
		"Custom lighting and target keys retain their actions after the default swap")
	check(menu.save(), "Save the updated keyboard layout")
	menu.defaults()
	menu.restore()
	check(menu.bound(KEY_U) == KEY_F3 and menu.bound(KEY_T) == KEY_F4,
		"Reloading does not swap the two actions a second time")
	key(menu.bound(KEY_Z))
	game._process(0)
	check(game.cannon.sight.visible, "Remapped key arms the cannon")
	for i in 4:
		key(menu.bound(KEY_Z))
	game._process(0)
	check(not game.cannon.sight.visible, "Remapped key disarms the cannon")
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

func draw_distance(menu: Control) -> void:
	var index: int = menu.DRAW_DISTANCE
	var legacy_options: Array = menu.values.slice(0, index)
	var bay = game.bay
	var freeway = bay.find_child("CityFreeway", true, false)
	var tower = bay.find_child("CoitTower", true, false)
	var cars = bay.find_child("FreewayTraffic", true, false)
	var traffic := game.coast.get_node("Traffic").get_child(0) as MultiMeshInstance3D
	var street: MultiMeshInstance3D
	var shell: MeshInstance3D
	for node in bay.get_children():
		if node.get_meta("district", "") == "StreetFar":
			street = node
		if node is MeshInstance3D and not shell and node.visibility_range_end > 0.0:
			shell = node
	var base := shell.visibility_range_end
	check(index == 13 and menu.TITLES[index] == "Scenery draw distance", "Append after World scenery")
	check(bay.distance_scale == 1.0, "Default distance")
	key(KEY_F2)
	key(KEY_UP)
	check(menu.focus == menu.FLIGHT_MODEL and menu.row(menu.focus).end.y < 735, "Last row clears the hint")
	key(KEY_UP)
	check(menu.focus == index, "Draw distance is above it")
	key(KEY_LEFT)
	check(menu.values[index] == 3 and bay.distance_scale == 1.0, "No extra downloads before Apply")
	key(KEY_ESCAPE)
	check(menu.values[index] == 0, "Cancel pending distance")
	for scale in [1.5, 2.0, 3.0, 1.0]:
		key(KEY_F2)
		var row: Rect2 = menu.binding_rect(index)
		click(row.end - Vector2(30, row.size.y * 0.5))
		key(KEY_ENTER)
		bay._process(0.0)
		check(bay.distance_scale == scale and game.presentation.quality == 1, "Apply independently of preset")
		check(freeway.visibility_range_end == 10500 * scale and tower.visibility_range_end == 30000 * scale,
			"Extend roads and landmarks without drift")
		check(cars.visibility_range_end == 3700 * scale, "Freeway traffic scaling")
		check(bay._region._distance_scale == scale and bay._pages._distance_scale == scale, "Live scenery update")
		check(street.visibility_range_begin == 2400 and street.visibility_range_end == 5400 * scale, "Keep street LOD handoff")
		check(shell.visibility_range_end == base * scale and traffic.visibility_range_end == 3150 * scale,
			"Extend city and waterfront ranges without compounding")
		var before := FileAccess.get_file_as_string(menu.path)
		key(KEY_F2)
		key(KEY_HOME)
		key(KEY_ESCAPE)
		check(FileAccess.get_file_as_string(menu.path) == before and bay.distance_scale == scale, "Cancel reset")
		menu.values[index] = 0
		menu.restore()
		check(bay.distance_scale == scale, "Restore saved distance")
	key(KEY_F2)
	key(KEY_UP)
	key(KEY_UP)
	key(KEY_LEFT)
	key(KEY_UP)
	key(KEY_RIGHT)
	key(KEY_ENTER)
	bay._process(0.0)
	check(bay.stream != null and not bay.stream.source.online and bay.stream._distance_scale == 3.0,
		"Apply Cache only and Extreme together")
	key(KEY_F2)
	key(KEY_RIGHT)
	key(KEY_ENTER)
	check(bay.distance_scale == 3.0, "Changing quality preserves distance")
	key(KEY_F2)
	key(KEY_HOME)
	key(KEY_ENTER)
	check(bay.distance_scale == 1.0 and bay.stream == null, "Reset to Normal and Bay only")
	var profile = JSON.parse_string(FileAccess.get_file_as_string(menu.path))
	for invalid in [4, -1, "Extended", null]:
		profile.options[index] = invalid
		var file := FileAccess.open(menu.path, FileAccess.WRITE)
		var content := JSON.stringify(profile)
		file.store_string(content)
		file.close()
		menu.restore()
		check(FileAccess.get_file_as_string(menu.path) == content and bay.distance_scale == 1.0,
			"Reject unknown distance without rewriting the profile")
	# Profiles written before draw distance ended with the world mode.
	var old := FileAccess.open(menu.path, FileAccess.WRITE)
	old.store_string(JSON.stringify({"options":legacy_options}))
	old.close()
	menu.values[index] = 3
	menu.restore()
	check(menu.values[index] == 0 and bay.distance_scale == 1.0 and menu.target == 0, "Legacy profile keeps existing reach")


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

func stick_axis(axis: JoyAxis, value: float) -> void:
	var event := InputEventJoypadMotion.new()
	event.device = 2
	event.axis = axis
	event.axis_value = value
	game._unhandled_input(event)

func flight_controls(menu: Control) -> void:
	# Pre-selector profiles ended at photo resolution.
	var legacy := FileAccess.open(menu.path, FileAccess.WRITE)
	legacy.store_string('{"options":[1,10,1,0,10,1,264,0,0,2]}')
	legacy.close()
	menu.restore()
	check(game.cinema.capture_scale == 2, "Old settings retain photo resolution")
	game.start(3, game.FLYING)
	fly(24, [KEY_RIGHT])
	fly(16)
	var bank: float = game.plane.roll
	var heading: float = game.plane.yaw
	fly(60)
	check(bank < -.1 and game.plane.roll == bank and game.plane.yaw < heading, "Right bank holds and keeps turning")
	fly(14, [KEY_DOWN])
	fly(16)
	var climb: float = game.plane.pitch
	fly(30)
	check(climb > .05 and game.plane.pitch == climb and absf(game.plane.roll - bank) < .01, "Pitch and bank hold after a pull")
	banked_pitch()
	manual_flight()
	aerobatics()
	game.start(3, game.FLYING)
	fly(15, [KEY_RIGHT, KEY_UP])
	fly(16)
	var held := angles()
	key(KEY_F2)
	var index: int = menu.TITLES.find("Flight controls")
	if index < 0:
		check(false, "Missing Flight controls selector")
		return
	for i in menu.TITLES.size() - index:
		key(KEY_UP)
	check(menu.focus == index and menu.rate_based, "Old settings default to rate-based")
	key(KEY_RIGHT)
	await shot("flight-controls")
	key(KEY_ESCAPE)
	fly(10)
	check(menu.rate_based and held == angles(), "Cancel preserves rate-based flight and attitude")
	key(KEY_F2)
	click(menu.binding_rect(index).end - Vector2(10,10))
	key(KEY_ENTER)
	menu.defaults()
	menu.restore()
	check(not menu.rate_based and not menu.mouse_controls and game.cinema.capture_scale == 2, "Auto-level survives save and reload")
	fly(120)
	check(angles().length() < .01, "Reloaded auto-level releases held attitude")
	game.start(3, game.FLYING)
	fly(15, [KEY_D, KEY_UP])
	check(angles().distance_to(Vector2(-.847018, -.253854)) < .00001, "Original auto-level press response")
	fly(30)
	check(angles().distance_to(Vector2(-.120509, -.114064)) < .00001, "Original auto-level release response")
	game.start(3, game.FLYING)
	stick_axis(JOY_AXIS_LEFT_X, 1)
	stick_axis(JOY_AXIS_LEFT_Y, -1)
	fly(15)
	check(angles().distance_to(Vector2(-.847018, -.253854)) < .00001, "Auto-level stick still targets angles")
	stick_axis(JOY_AXIS_LEFT_X, 0)
	stick_axis(JOY_AXIS_LEFT_Y, 0)
	fly(30)
	check(angles().distance_to(Vector2(-.120509, -.114064)) < .00001, "Auto-level stick still recenters")
	key(KEY_F2)
	key(KEY_HOME)
	key(KEY_ENTER)
	menu.restore()
	check(menu.rate_based, "Reset and save restore rate-based flight")

func banked_pitch() -> void:
	game.start(3, game.FLYING)
	fly(15, [KEY_DOWN])
	fly(16)
	var level_pull: float = game.plane.pitch
	for bank_key in [KEY_RIGHT, KEY_LEFT]:
		game.start(3, game.FLYING)
		fly(34, [bank_key])
		fly(16)
		var bank: float = game.plane.roll
		fly(31)
		# Compare with the same banked turn without pitch input.
		var coasting: float = game.plane.yaw
		fly(15)
		var normal_turn: float = game.plane.yaw - coasting
		for pitch_key in [KEY_DOWN, KEY_UP]:
			game.start(3, game.FLYING)
			fly(34, [bank_key])
			fly(16)
			fly(15, [pitch_key])
			fly(16)
			var pull := level_pull if pitch_key == KEY_DOWN else -level_pull
			var extra_turn: float = game.plane.yaw - coasting
			check(absf(sin(game.plane.pitch) - sin(pull) * cos(bank)) < .00001, "Bank reduces vertical pitch")
			check(absf(extra_turn - pull * sin(bank)) < .001, "Pitch turns toward the bank, dive away")
			var held := angles()
			fly(15)
			check(angles() == held, "Release holds bank and new pitch")
			check(absf(game.plane.yaw - coasting - extra_turn - normal_turn) < .001,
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
	var settled := angles()
	check(settled.x < diagonal.x and settled.distance_to(diagonal) < .06, "Opposing arrows brake without leveling")
	fly(60)
	check(angles() == settled, "Both axes hold after release")
	fly(15,counter)
	fly(16)
	check(angles().length() < 0.00001, "Equal opposite input levels both axes")
	game.start(3, game.FLYING)
	fly(30,both,120)
	fly(32,[],120)
	check(angles().distance_to(settled) < .00001, "Same press at 120 Hz")
	game.start(3, game.FLYING)
	stick_axis(JOY_AXIS_LEFT_X, 1)
	fly(34)
	stick_axis(JOY_AXIS_LEFT_X, .08)
	fly(16)
	var held_bank := angles().x
	fly(60)
	check(held_bank < -.7 and angles().x == held_bank, "Joystick holds a bank inside the dead zone")
	var heading: float = game.plane.yaw
	stick_axis(JOY_AXIS_LEFT_Y, .8)
	fly(50)
	stick_axis(JOY_AXIS_LEFT_Y, 0)
	fly(16)
	var pulled := angles()
	fly(60)
	check(pulled.x < -.7 and pulled.y > .1 and angles() == pulled, "Joystick holds bank and pitch after release")
	check(game.plane.yaw < heading - .15, "Joystick pull turns toward the bank")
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
		fly(16)
		var takeover := angles()
		fly(20)
		check(not guide.assist and takeover == angles(), "Arrows cancel assist and hold on route %s" % route)

func aerobatics() -> void:
	for code in [KEY_LEFT, KEY_RIGHT, KEY_DOWN, KEY_UP]:
		game.start(3, game.FLYING)
		var rolling: bool = code in [KEY_LEFT, KEY_RIGHT]
		var rate: float = game.plane.BANK_RATE if rolling else game.plane.PITCH_RATE
		var ramp: float = game.plane.BANK_RESPONSE if rolling else game.plane.PITCH_RAMP * .5
		var half := roundi((PI / rate + ramp) * 60)
		var start: Basis = game.plane.attitude()
		var height: float = game.plane.position.y
		game.move_camera(0)
		var jump := 0.0
		for leg in 2:
			for tick in half:
				var before: Basis = game.camera.basis
				fly(1, [code])
				game.move_camera(1.0 / 60)
				jump = maxf(jump, before.y.angle_to(game.camera.basis.y))
				if tick == half / 2 and not rolling:
					var direction := 1 if code == KEY_DOWN else -1
					check(-game.plane.attitude().z.y * direction * (1-2*leg) > .99, "Loop passes vertical")
			fly(16)
			if leg == 0:
				var inverted: Basis = game.plane.attitude()
				check(inverted.y.y < -.99, "Half maneuver reaches inverted flight")
				check(inverted.z.dot(start.z) * (1 if rolling else -1) > .99, "Roll holds course; loop reverses it")
				fly(12)
				check(game.plane.attitude().y.y < -.99, "Release holds inverted flight")
		check(game.state == game.FLYING and game.plane.attitude().y.y > .99, "Full maneuver returns upright")
		check(game.plane.attitude().z.dot(start.z) > .99, "Full maneuver restores heading")
		check(absf(game.plane.position.y - height) < 10, "Maneuver restores altitude")
		check(jump < .06, "Chase camera stays continuous through inversion")
