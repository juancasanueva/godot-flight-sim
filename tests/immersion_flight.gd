extends "res://tests/lighting.gd"
## Play through the rainy arrival using the normal gamepad event path.
const Book := preload("res://flight/activity/logbook.gd")

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var scratch := "user://arrival-%d" % Time.get_ticks_usec()
	if DirAccess.dir_exists_absolute(scratch):
		push_error("Test directory already in use")
		quit(1)
		return
	game.book = Book.new(scratch)
	key(KEY_0)
	await shot("arrival")
	if not game.get("presentation") or not game.get("life"):
		push_error("No integrated presentation or Bay life")
		quit(1)
		return
	check(game.presentation.wetness > 0 and game.weather.condition == 1, "wet arrival")
	check(game.presentation.wind.length() > 0, "active wind")
	var left: Vector3 = game.plane.attitude().x
	var before: Vector3 = game.plane.position
	game._physics_process(1.0/60)
	check(absf(left.dot(game.plane.position-before)) > 0.001,"free flight drifts in wind")
	for level in [2,0,1]:
		key(KEY_K)
		check(game.presentation.quality == level and game.life.quality == level and game.bay._quality == level, "shared quality")
	key(KEY_I)
	await shot("rain_glass")
	var local_rain: float = game.weather.local_rain_at(game.camera.global_position)
	var streaks: float = game.weather.drops.get_shader_parameter("intensity")
	check(streaks > 0.0 and streaks < local_rain * 0.5, "Canopy water dominates airborne streaks inside")
	key(KEY_I)
	game.presentation.update(0)
	local_rain = game.weather.local_rain_at(game.camera.global_position)
	check(is_equal_approx(game.weather.drops.get_shader_parameter("intensity"), local_rain * 0.88),
		"Exterior view restores normal rain")
	var brake := InputEventJoypadMotion.new()
	brake.device = 26
	brake.axis = JOY_AXIS_TRIGGER_LEFT
	brake.axis_value = 1
	game._unhandled_input(brake)
	for i in 2400:
		game._physics_process(1.0/60)
		if i % 60 == 0:
			await process_frame
		if game.runway.landed or game.state != game.FLYING:
			break
	check(game.runway.landed and game.book.assisted, "controller assisted landing")
	await shot("touchdown")
	check(game.presentation.spray.visible,"wet touchdown spray")
	key(KEY_V)
	key(KEY_H)
	await shot("rollout")
	for i in 400:
		game._physics_process(1.0/60)
	await process_frame
	await process_frame
	check(not game.presentation.spray.visible and game.plane.speed == 0, "spray stops")
	var saved := Book.new(scratch)
	check(saved.flights == 1 and saved.best.get("Dusk",0) == game.book.score and game.book.score > 0, "one saved result")
	for file in DirAccess.get_files_at(scratch):
		DirAccess.remove_absolute(scratch.path_join(file))
	DirAccess.remove_absolute(scratch)
	print("Dusk arrival: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
