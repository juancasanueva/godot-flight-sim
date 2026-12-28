extends "res://tests/lighting.gd"
## The realistic flight model in the whole game: the setting, the starts, the gauges, the
## cues, and what hard flying does to the view.
const DT := 1.0 / 60


func hold(codes: Array, pressed: bool) -> void:
	for code in codes:
		var event := InputEventKey.new()
		event.physical_keycode = code
		event.pressed = pressed
		Input.parse_input_event(event)
	Input.flush_buffered_events()


func fly(seconds: float, codes := [], watch := Callable()) -> void:
	hold(codes, true)
	for i in roundi(seconds / DT):
		game._physics_process(DT)
		if watch:
			watch.call()
	hold(codes, false)


func choose(model: int) -> void:
	key(KEY_F2)
	game.settings.focus = game.settings.FLIGHT_MODEL
	if game.settings.values[game.settings.FLIGHT_MODEL] != model:
		key(KEY_RIGHT)
	key(KEY_ENTER)


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	game.settings.path = "user://test-realistic-%s.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	var plane = game.plane
	setting(plane)
	starts(plane)
	await gauges(plane)
	await cues(plane)
	heights(plane)
	await menus(plane)
	mouse(plane)
	drone(plane)
	await strain(plane)
	DirAccess.remove_absolute(game.settings.path)
	print("Realistic: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func setting(plane) -> void:
	check(plane.aero == null and plane.speed == 160, "Arcade until asked otherwise")
	key(KEY_F2)
	game.settings.focus = game.settings.FLIGHT_MODEL
	key(KEY_RIGHT)
	check(plane.aero == null, "no change before Apply")
	key(KEY_ESCAPE)
	check(plane.aero == null and not game.settings.realistic, "Cancel keeps Arcade")
	choose(1)
	check(plane.aero != null and plane.aero.jet.mass == 12000, "Apply attaches the figures of the F-16")
	check(plane.pitch > .02 and absf(plane.climb) < .01 and plane.speed == 160, "the waiting jet is in trim")
	game.settings.values[game.settings.FLIGHT_MODEL] = 0
	game.settings.restore()
	check(game.settings.realistic and plane.aero != null, "the choice is saved")
	game.change_aircraft("Warthog")
	check(plane.aero.jet.mass == 15500, "another jet brings its own figures")
	choose(0)
	check(plane.aero == null and plane.pitch == 0 and plane.speed == 160, "back to Arcade")
	choose(1)
	game.change_aircraft("Falcon")


func starts(plane) -> void:
	for route in game.CUSTOM:
		game.start(route, game.FLYING)
		var rolling: bool = game.runway.rolling or game.deck.restrained
		if rolling:
			check(plane.speed == 0 and plane.pitch == 0 and plane.throttle == 0, "route %d stands still" % route)
			continue
		var height: float = plane.position.y
		var sinking: float = plane.climb
		fly(3)
		check(game.state == game.FLYING and absf(plane.position.y - height - 3 * sinking) < 14 and absf(plane.climb - sinking) < 6,
			"route %d starts in trim, %.1f m" % [route, plane.position.y - height])


func gauges(plane) -> void:
	game.start(0, game.FLYING)
	plane.position = Vector3(0, 9000, 0)
	plane.speed = 260
	plane.aero.settle(plane)
	fly(1)
	key(KEY_I)
	await settle()
	var jet = game.panel.dashboard.picture.systems
	check(game.panel.panel.speed_kt < plane.speed * 1.94384 * .72, "the needle falls behind high up: %d kt" % game.panel.panel.speed_kt)
	check(absf(jet.alpha - rad_to_deg(plane.aero.alpha)) < .5 and absf(jet.load - 1) < .1, "real angle of attack and load")
	check(absf(jet.mach - plane.aero.mach) < .01, "real Mach number")
	await shot("realistic_high")
	key(KEY_I)


func settle() -> void:
	for i in 12:
		await process_frame


func cues(plane) -> void:
	game.start(0, game.FLYING)
	plane.position = Vector3(0, 3000, 0)
	fly(1)
	await settle()
	check(game.strain.visible and game.strain.message.is_empty(), "no words in normal flight")
	fly(9, [KEY_DOWN, KEY_S])
	var said := false
	for i in 120:
		fly(DT, [KEY_DOWN, KEY_S])
		game.strain.present(game, DT)
		said = said or game.strain.message == "STALL"
	check(said, "the stall is announced")
	await shot("realistic_stall")
	fly(9, [KEY_W])
	game.strain.present(game, DT)
	check(game.strain.message != "STALL" and not game.strain.horn.playing, "and called off")
	# The edge of the area.
	var area: Rect2 = game.flight_bounds
	plane.position = Vector3(area.end.x - 2500, 2000, area.get_center().y)
	plane.yaw = -PI / 2
	plane.pitch = 0
	plane.roll = 0
	plane.speed = 300
	plane.aero.settle(plane)
	game.strain.present(game, DT)
	check(game.strain.message.begins_with("TURN BACK"), "a warning before the edge: %s" % game.strain.message)
	plane.yaw = PI / 2
	plane.aero.settle(plane)
	game.strain.present(game, DT)
	check(game.strain.message.is_empty(), "none on the way in")


## Above the ceiling of the arcade model the view opens up; below it nothing changes.
func heights(plane) -> void:
	game.start(0, game.FLYING)
	var clouds: ShaderMaterial = game.weather.cloud_tops
	var tile: MeshInstance3D = game.bay._south[0]
	var near: float = tile.visibility_range_end
	check(near > 0, "the south is drawn up to a distance")
	for height in [5790, 6490, 14000, 3000]:
		plane.position = Vector3(8000, height, 9000)
		plane.speed = 250
		plane.aero.settle(plane)
		game.place_jet()
		game._process(DT)
		var high: bool = height > 6500
		check((clouds.get_shader_parameter("aloft") > .5) == high and (high or clouds.get_shader_parameter("aloft") == 0),
			"the clouds know how high the eye is: %d m" % height)
		check(tile.visibility_range_end == (0.0 if height > game.bay.LOFTY else near), "ground right below at any height: %d m" % height)
	var area: Vector4 = clouds.get_shader_parameter("survey")
	check(is_equal_approx(area.x * 1000, game.flight_bounds.position.x) and is_equal_approx(area.w * 1000, game.flight_bounds.end.y), "and where the map ends")


## A menu over a stall is silent, and H clears the words with the rest of the display.
func menus(plane) -> void:
	game.start(0, game.FLYING)
	plane.position = Vector3(0, 3000, 0)
	var words := func() -> void:
		plane.speed = 45
		plane.aero.slow = true
		for i in 30:
			game.strain.present(game, DT)
	words.call()
	check(game.strain.horn.playing and game.strain.message == "STALL", "a stall is heard and read")
	for menu in [game.settings, game.controls, game.chart]:
		menu.visible = true
		game._process(DT)
		check(not game.strain.horn.playing and not game.strain.visible, "silence under %s" % menu.name)
		menu.visible = false
		words.call()
		check(game.strain.horn.playing and game.strain.visible, "and the stall goes on after it")
	game.show_hud = false
	words.call()
	check(game.strain.message.is_empty() and game.strain.horn.playing, "no words on a clear screen")
	game.show_hud = true
	fly(6, [KEY_W])
	await settle()


## Mouse Aim leads the path of the jet, not its raised nose.
func mouse(plane) -> void:
	var mode: int = game.settings.values[game.settings.TITLES.find("Flight controls")]
	game.settings.values[game.settings.TITLES.find("Flight controls")] = game.settings.CONTROL_MODES.find("Mouse Aim")
	check(game.settings.mouse_aim, "Mouse Aim is on")
	game.start(0, game.FLYING)
	plane.position = Vector3(0, 2000, 0)
	plane.speed = 120
	plane.aero.settle(plane)
	game.mouse_aim.reset()
	var heading: float = plane.yaw
	fly(20)
	check(game.mouse_aim.direction != Vector3.ZERO and absf(plane.position.y - 2000) < 15 and absf(angle_difference(plane.yaw, heading)) < .02,
		"Mouse Aim flies straight on: %.0f m" % plane.position.y)
	game.settings.values[game.settings.TITLES.find("Flight controls")] = mode


## The photo drone starts beside the jet, wherever that is.
func drone(plane) -> void:
	var camera := Camera3D.new()
	camera.position = Vector3(0, 15000, 0)
	game.cinema.drive(camera, game.bay, Vector3.ZERO, false, DT, game.flight_bounds, 21500.0)
	check(camera.position.y == 15000, "the drone stays high")
	game.cinema.drive(camera, game.bay, Vector3.ZERO, false, DT, game.flight_bounds)
	check(camera.position.y == 6500, "and has its old ceiling in Arcade")
	camera.free()
	game.start(0, game.FLYING)
	plane.position = Vector3(0, 15000, 0)
	plane.speed = 280
	plane.aero.settle(plane)
	fly(DT)
	game._process(DT)
	key(KEY_P)
	game.cinema.drone = true
	for i in 5:
		game._process(DT)
	check(game.cinema.photo and game.camera.position.y > 14000, "a photo high up stays high: %.0f m" % game.camera.position.y)
	key(KEY_P)


func strain(plane) -> void:
	game.start(0, game.FLYING)
	plane.position = Vector3(0, 2500, 0)
	plane.speed = 300
	plane.throttle = 1
	plane.aero.settle(plane)
	plane.throttle = 1
	plane.aero.power = 1
	var most := [0.0, 0.0]
	fly(7, [KEY_DOWN, KEY_W], func() -> void:
		most[0] = maxf(most[0], plane.aero.load)
		most[1] = maxf(most[1], plane.aero.blackout()))
	await settle()
	check(most[0] > 8 and most[1] > .15, "a long hard pull darkens the view: %.1f g, %.2f" % most)
	check(game.strain.veil.visible, "and it shows")
	await shot("realistic_strain")
	plane.aero.endurance = .1
	await shot("realistic_blackout")
	fly(8)
	await settle()
	check(plane.aero.blackout() == 0 and not game.strain.veil.visible, "sight comes back")
	key(KEY_L)
	await settle()
	check(not game.strain.visible, "no strain in a replay")
	key(KEY_L)
	choose(0)
	await settle()
	check(not game.strain.visible, "nor in Arcade")
