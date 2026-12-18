extends "res://tests/lighting.gd"

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_8)
	key(KEY_SPACE)
	key(KEY_H)
	check(game.route == 7 and game.clearance > 80,"Alcatraz route")
	await shot("alcatraz")
	key(KEY_9)
	check(game.route == 8 and game.clearance > 80,"bridge route")
	await shot("span")
	key(KEY_7)
	for i in 3:
		key(KEY_U)
	await shot("approach_night")
	check(game.airport.lights.visible and game.effects.gear_down,"approach lights and gear")
	key(KEY_U)
	key(KEY_5)
	key(KEY_H)
	key(KEY_I)
	await shot("interior")
	check(game.panel.visible and not game.jet.visible,"interior active")
	game.dragging = true
	game.orbit = Vector2(0.82,0.12)
	await shot("look")
	check(game.camera.basis.z.dot(game.panel.basis.z)<0.8,"head turns independently")
	game.dragging = false
	key(KEY_I)
	key(KEY_H)
	key(KEY_B)
	check(game.weather.condition == 1 and game.weather.rain.visible,"rain")
	await shot("rain")
	key(KEY_B)
	check(game.weather.condition == 2,"storm")
	game.weather.until_strike = 0.235
	await shot("storm")
	key(KEY_B)
	key(KEY_Y)
	var hour: float = game.weather.hour
	await process_frame
	await process_frame
	check(game.weather.hour > hour,"time advances")
	key(KEY_P)
	key(KEY_BRACKETLEFT)
	key(KEY_B)
	check(game.weather.hour < hour and not game.weather.cycling and game.weather.condition == 1,"photo lighting controls")
	key(KEY_P)
	key(KEY_B)
	key(KEY_B)
	key(KEY_6)
	game._physics_process(1.0/60)
	check(game.state == game.FLYING and game.runway.rolling,"stationary on pavement")
	print("Pacific: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
