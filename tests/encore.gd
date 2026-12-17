extends "res://tests/lighting.gd"

func test() -> void:
	screen.size = Vector2i(1280,720)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.start(3, game.FLYING)
	var reel = game.cinema
	var sky = game.weather
	var harbor = game.harbor
	var fx = game.effects
	var dt := 1.0/60
	sky.set_hour(8.5)
	sky.set_weather(1)
	game.plane.roll = 1.0
	game.plane.speed = 270
	for i in 12:
		game._physics_process(dt)
		game._process(dt)
	var saved_car: Vector3 = harbor.cars[0].origin
	var saved_ship: Vector3 = harbor.fleet.get_child(0).position
	var schedule: float = game.airport.schedule
	var dawn: float = sky.drift
	var airflow: float = fx.airflow_time
	var frame: int = reel.history.size()
	game._physics_process(dt)
	sky.set_hour(19)
	sky.set_weather(0)
	for i in 440:
		game._physics_process(dt)
		if i % 6 == 0:
			harbor._process(dt*6)
			game.airport._process(dt*6)
			sky._process(dt*6)
			game._process(dt*6)
	var live: Vector3 = game.plane.position
	var traffic: Vector3 = harbor.cars[0].origin
	var now: float = sky.drift
	key(KEY_L)
	reel.seek(frame*dt)
	game._process(dt)
	check(game.bay.ground.get_shader_parameter("aircraft_focus") == game.jet.global_position and game.jet.global_position != live, "terrain follows replay, not live aircraft")
	check(sky.hour == 8.5 and sky.condition == 1 and is_equal_approx(sky.drift,dawn), "weather follows seek")
	check(harbor.cars[0].origin.distance_to(saved_car)<.01 and harbor.fleet.get_child(0).position.distance_to(saved_ship)<.01 and game.airport.schedule == schedule, "road, sea and apron rewind")
	check(game.bay.ground.get_shader_parameter("wetness") > 0 and
		fx.trim.finish.get_shader_parameter("cloud_time") == dawn, "replay lighting and street moisture")
	check(fx.airflow_time == airflow and fx.vapor.history.size()>1, "wind trail survives a paused seek")
	await shot("rewind")
	check(harbor.cars[0].origin.distance_to(saved_car)<.01 and sky.drift == dawn, "paused world holds")
	key(KEY_L)
	check(sky.hour == 19 and sky.condition == 0 and sky.drift == now and game.plane.position == live and harbor.cars[0].origin == traffic, "exit restores live world")
	var start := InputEventKey.new()
	start.pressed = true
	start.shift_pressed = true
	start.keycode = KEY_L
	game._unhandled_input(start)
	check(reel.replay and reel.duration() < 7 and reel.duration() > 2, "edited highlight sequence selects excerpts")
	var t: float = reel.duration()*.5
	reel.seek(t)
	game._process(dt)
	var offset: Vector3 = game.camera.position-game.jet.position
	reel.seek(t+0.01)
	game._process(dt)
	var delta := offset.distance_to(game.camera.position-game.jet.position)
	check(delta>0.001 and delta<0.7, "smooth subject-relative dolly")
	await shot("encore")
	reel.paused = false
	game._process(22)
	check(not reel.replay and game.plane.position == live and sky.is_processing(), "natural end restores flight")
	if not failed:
		print("Encore: OK")
	quit(1 if failed else 0)
