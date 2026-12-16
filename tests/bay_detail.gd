extends "res://tests/lighting.gd"
## Exercise the same settings, controller overlays and camera shortcuts as a player.

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var menu = game.settings
	menu.path = "user://test-detail-%d.json" % Time.get_ticks_usec()
	menu.defaults()
	await shot("headlands")
	key(KEY_F2)
	for i in 7:
		key(KEY_DOWN)
	key(KEY_RIGHT)
	if game.effects.get("livery") != 1:
		push_error("Livery not wired into settings")
		quit(1)
		return
	key(KEY_DOWN)
	key(KEY_RIGHT)
	key(KEY_DOWN)
	key(KEY_RIGHT)
	await shot("options")
	key(KEY_ENTER)
	menu.defaults()
	menu.restore()
	check(game.effects.livery == 1 and game.cinema.dof == 1 and game.cinema.capture_scale == 2, "reload visual choices")
	DirAccess.remove_absolute(menu.path)
	key(KEY_SPACE)
	key(KEY_P)
	key(KEY_TAB)
	var pos: Vector3 = game.plane.position
	key(KEY_F1)
	await shot("guide")
	key(KEY_ESCAPE)
	game._physics_process(0.1)
	check(game.cinema.photo and game.plane.position == pos, "guide preserves drone session")
	key(KEY_TAB)
	key(KEY_P)
	key(KEY_V)
	key(KEY_H)
	await shot("paint")
	key(KEY_H)
	key(KEY_V)
	for i in 300:
		game._physics_process(1.0/60)
	key(KEY_L)
	key(KEY_ENTER)
	key(KEY_RIGHT)
	var replay_pos: float = game.cinema.play_time
	key(KEY_F2)
	key(KEY_ESCAPE)
	await shot("timeline")
	check(game.cinema.replay and replay_pos > 0 and is_equal_approx(game.cinema.play_time,replay_pos), "settings preserve paused timeline")
	key(KEY_L)
	key(KEY_0)
	key(KEY_I)
	await shot("glass")
	check(game.panel.visible and game.presentation.wetness > 0, "wet cockpit after replay")
	print("Bay detail: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
