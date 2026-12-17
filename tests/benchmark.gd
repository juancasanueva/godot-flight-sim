extends "res://tests/lighting.gd"

func launch() -> void:
	var event := InputEventKey.new()
	event.keycode = KEY_F2
	event.shift_pressed = true
	event.pressed = true
	game._unhandled_input(event)

func test() -> void:
	screen.size = Vector2i(1280,720)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_3)
	key(KEY_T)
	game.settings.values[1] = 9
	game.settings.values[2] = 1
	game.monitor.configure()
	for i in 12:
		game.monitor.adapt(32)
	var scale_before := screen.scaling_3d_scale
	var clouds_before: int = game.presentation.cloud_samples
	check(scale_before < game.settings.ceiling, "start benchmark under adaptive load")
	var hour: float = game.weather.hour
	var values: Array = game.settings.values.duplicate()
	launch()
	var run = game.get("benchmark")
	if not run:
		push_error("Shift+F2 must launch the graphics test from Ready")
		quit(1)
		return
	check(not game.settings.visible and game.state == game.FLYING, "separate benchmark mode")
	check(not game.monitor.is_processing() and is_equal_approx(screen.scaling_3d_scale,game.settings.ceiling)
		and game.presentation.cloud_samples == game.presentation.CLOUD_LIMITS[game.presentation.quality], "benchmark locks scale and clouds")
	var first: Vector3 = game.plane.position
	key(KEY_2)
	game._physics_process(.25)
	check(game.plane.position == first, "benchmark owns its path")
	key(KEY_ESCAPE)
	check(game.route == 2 and game.weather.hour == hour and game.state == game.READY, "cancel restores location and lighting")
	check(game.monitor.is_processing() and screen.scaling_3d_scale == scale_before
		and game.presentation.cloud_samples == clouds_before, "cancel resumes previous adaptive scale and cloud budget")
	launch()
	run = game.benchmark
	var now := 1000000
	for i in run.ROUTES.size()*(run.COUNT+run.WARMUP):
		now += 10000 if i%10 != 0 else 21000
		run.step(game,now)
	check(run.results.size() == run.ROUTES.size() and run.finished, "all test routes finish")
	for row in run.results:
		check(row == Vector2(10,21),"frame distribution excludes warmup")
	check(game.settings.values == values and not game.settings.visible,"benchmark never saves or changes settings")
	key(KEY_ESCAPE)
	key(KEY_F2)
	check(game.settings.visible and game.route == 2 and game.weather.hour == hour, "normal settings still work")
	if not failed:
		print("Graphics benchmark: OK")
	quit(1 if failed else 0)
