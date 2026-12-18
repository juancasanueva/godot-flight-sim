extends SceneTree
## Fixed route and sample count; use wall time, not the simulated tick.

func _initialize() -> void:
	call_deferred("benchmark")

func benchmark() -> void:
	if DisplayServer.get_name() == "headless":
		printerr("The flyby benchmark needs a GPU display.")
		quit(1)
		return
	var screen := SubViewport.new()
	screen.size = Vector2i(1280,720)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	var game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.monitor.pause_for_benchmark(1.0)
	game.plane.spawn(Vector3(-1950,135,0),90)
	game.chase_frame = game.plane.attitude(.27)
	game.state = game.FLYING
	var hide_hud := InputEventKey.new()
	hide_hud.keycode = KEY_H
	hide_hud.pressed = true
	game._unhandled_input(hide_hud)
	var samples := PackedFloat64Array()
	var last := 0
	for i in range(-24,150):
		game.plane.position.x = -1950 + max(i,0)*18.0
		game.place_jet()
		await RenderingServer.frame_post_draw
		if game.hud.visible:
			printerr("Unexpected HUD in flyby")
			quit(1)
			return
		var now := Time.get_ticks_usec()
		if i >= 0:
			samples.append((now-last)/1000.0)
		last = now
	samples.sort()
	print("Golden Gate | 1280x720 | n=150 | median %.2f ms | p95 %.2f ms" % [samples[75],samples[142]])
	game.state = game.PAUSED
	await process_frame
	await process_frame
	quit()
