extends "res://tests/lighting.gd"

func test() -> void:
	await lighting()
	key(KEY_I)
	await shot("instruments")
	check(game.panel.visible and not game.jet.visible and not game.hud.visible, "instrument view")
	key(KEY_H)
	check(not game.panel.visible, "clean cockpit")
	key(KEY_H)
	check(game.panel.visible, "restore panel")
	key(KEY_V)
	check(game.jet.visible and not game.panel.visible, "profile overrides cockpit")
	key(KEY_V)
	key(KEY_U)
	await shot("cockpit")
	check(game.sun_preset == 0 and not game.jet.visible, "restore cockpit and dawn")
	key(KEY_I)
	key(KEY_H)
	await process_frame
	var before: float = game.camera.fov
	game.plane.speed = 315
	game.plane.throttle = 1
	game.plane.roll = 1
	for i in 32:
		game.plane.position -= game.plane.attitude().z * 4
		game.place_jet()
		await process_frame
	check(game.camera.fov > before + 1, "speed changes lens")
	check(game.effects.vapor.history.size() > 2, "turn generates condensation")
	check(game.effects.shimmer.get_shader_parameter("thrust") > 1, "heat follows power")
	if DisplayServer.get_name() != "headless":
		check(game.effects.wind.playing and game.effects.wind.pitch_scale > 1, "wind follows speed")
	await shot("turn")
	key(KEY_R)
	check(game.effects.vapor.history.is_empty(), "restart clears wake")
	check(game.jet.visible and game.plane.roll == 0, "restart after turn")
	print("Living Bay: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
