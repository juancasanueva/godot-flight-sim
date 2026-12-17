extends "res://tests/lighting.gd"

func test() -> void:
	screen.size = Vector2i(1280,720)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.start(3, game.FLYING)
	var sky = game.weather
	var dt := 1.0/60
	sky.set_hour(18)
	var light: Vector3 = sky.direction
	sky.set_weather(1)
	for i in 4:
		game._physics_process(dt)
	game.effects.trim.pedals = .8
	var current_day: int = sky.day_of_year + 90
	sky.set_day(current_day)
	for mode in [0,2]:
		sky.set_weather(mode)
		sky._process(1.1)
		game._process(dt)
		var delay: float = sky.bolt.delay
		key(KEY_L)
		key(KEY_HOME)
		game._process(dt)
		check(sky.direction.is_equal_approx(light), "Recorded seasonal sunlight")
		check(game.effects.trim.pedals == 0.0, "Replay restores recorded rudder input")
		check(sky.bolt.delay <= 0, "Scrubbing cannot schedule thunder")
		key(KEY_F2)
		check(game.settings.values[6] == current_day, "Keep the live date in settings")
		key(KEY_ESCAPE)
		key(KEY_ESCAPE)
		check(sky.day_of_year == current_day, "Exit restores live day")
		check(is_equal_approx(game.effects.trim.pedals, .8), "Resume restores live rudder input")
		check(sky.condition == mode, "Restore live weather")
		if mode == 0:
			check(game.presentation.wind == Vector3.ZERO, "Restore calm before next physics tick")
		else:
			check(delay > 0 and sky.bolt.delay == delay, "Preserve pending thunder")
	quit(1 if failed else 0)
