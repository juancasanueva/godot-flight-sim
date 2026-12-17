extends "res://tests/lighting.gd"

func test() -> void:
	screen.size = Vector2i(1280, 720)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_process(false)
	game.set_physics_process(false)
	var burst = game.impact
	for water in [true, false]:
		game.start(0 if water else 5, game.FLYING)
		if water:
			game.plane.position = Vector3(-1350, 0, 270)
			game.instruments = true
		else:
			game.runway.rolling = false
			game.plane.position.y = game.runway.FLOOR - .1
			game.plane.speed = 220
		game._physics_process(1.0 / 60)
		game._process(.05)
		check(game.state == game.CRASH, "Impact enters the crash state")
		check(burst.visible and burst.water == water, "Surface-specific explosion")
		check(not game.jet.visible and not game.panel.visible, "Hide the intact aircraft and cockpit")
		check(game.camera.position.distance_to(burst.position) > 20, "Frame impact from outside")
		check(burst.flash.light_energy > 0 and not game.hud.visible, "Flash before retry overlay")
		key(KEY_P)
		game._process(.1)
		check(is_equal_approx(burst.age, .05) and not game.jet.visible, "Photo freezes the blast")
		key(KEY_P)
		var label := "sea" if water else "land"
		for time in [.23, .62, 1.3, 2.6, 4.5]:
			game._process(time - burst.age)
			check(is_equal_approx(burst.age, time), "One continuous burst")
			await shot(label + str(time))
		game._process(8.0)
		check(not burst.visible and game.hud.visible, "Burst expires and retry remains available")
		key(KEY_R)
		check(not burst.visible and game.jet.visible and game.state == game.FLYING, "Retry restores aircraft")
	# A hillside and the bridge deck both need fire, even with water below the bridge.
	game.start(0, game.FLYING)
	game.plane.position = Vector3(-1600, 0, -650)
	game._physics_process(.016)
	check(burst.visible and not burst.water and burst.position.y > 0, "Anchor at terrain height")
	key(KEY_SPACE)
	check(game.state == game.FLYING and not burst.visible, "Immediate retry")
	game.start(0, game.FLYING)
	game.plane.position = Vector3(0, 70, 0)
	game._physics_process(.016)
	check(burst.visible and not burst.water and burst.position.y > 60, "Bridge impact")
	key(KEY_R)
	check(not burst.visible and not burst.sound.playing, "Retry interrupts the blast")
	game.plane.position.x = -10500
	game._physics_process(.016)
	check(game.state == game.LIMIT and not burst.visible, "No explosion on leaving the map")
	quit(1 if failed else 0)
