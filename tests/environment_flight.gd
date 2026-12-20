extends "res://tests/lighting.gd"

func test() -> void:
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	var sky = game.weather
	var fx = game.effects
	key(KEY_4)
	key(KEY_ENTER)
	var dt := 1.0 / Engine.physics_ticks_per_second
	var trails = game.contrails
	for tick in 22 * Engine.physics_ticks_per_second:
		if tick == 16 * Engine.physics_ticks_per_second:
			key(KEY_B)
			key(KEY_B)
			game.plane.throttle = 1.0
		game._physics_process(dt)
		if tick % 6 == 0:
			sky._process(6 * dt)
			game._process(6 * dt)
	check(game.cinema.cursor > 0 and game.state == game.FLYING, "Recorder wraps without interrupting flight")
	check(trails.mesh.get_surface_count() > 0 and trails.get_aabb().size.length() > 2500, "Long ice trail survives wrap")
	check(fx.shimmer.get_shader_parameter("afterburner") == 1.0, "Reheat active")
	key(KEY_ENTER)
	var clock: float = fx.airflow_time
	var plane: Vector3 = game.plane.position
	game._physics_process(dt)
	game._process(.5)
	check(fx.airflow_time == clock and game.plane.position == plane, "No wake advance on pause")
	key(KEY_L)
	key(KEY_HOME)
	game._process(.1)
	check(sky.condition == 0 and fx.airflow_time < clock, "Replay before storm and reheat")
	check(trails.mesh.get_surface_count() == 0 and fx.shimmer.get_shader_parameter("afterburner") == 0.0,
		"No future ice or reheat leaks into replay")
	key(KEY_END)
	game._process(.1)
	check(sky.condition == 2, "Replay restores storm")
	check(trails.mesh.get_surface_count() > 0 and fx.shimmer.get_shader_parameter("afterburner") == 1.0,
		"Replay restores ice and reheat")
	var fire = game.life.wildfires[0]
	var time: float = fire.material.get_shader_parameter("elapsed")
	var liner: Vector3 = trails.airliners[0].position
	game._process(.3)
	check(fire.material.get_shader_parameter("elapsed") == time and liner == trails.airliners[0].position,
		"Smoke and overflight freeze while replay is paused")
	key(KEY_L)
	key(KEY_R)
	game._process(.1)
	check(game.cinema.history.is_empty(), "Retry clears recorder")
	check(trails.mesh.get_surface_count() == 0, "Retry clears ice")
	print("Flight environment: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
