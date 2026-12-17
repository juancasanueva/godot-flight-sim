extends SceneTree
## Measure the same frame counts as flyby.gd on additional flight paths.
func _initialize() -> void:
	call_deferred("benchmark")

func benchmark() -> void:
	if DisplayServer.get_name() == "headless":
		printerr("A GPU display is required.")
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
	game.show_hud = false
	for route in [1,6,9]:
		game.start(route,game.FLYING)
		var origin: Vector3 = game.plane.position
		var forward: Vector3 = -game.plane.attitude().z
		var samples := PackedFloat64Array()
		var last := 0
		for i in range(-24,150):
			var t := maxf(i,0)
			game.plane.position = origin + forward*t*13.0
			if route == 6:
				game.plane.position.y -= t*0.91
			elif route == 9:
				game.plane.position.y = maxf(game.runway.FLOOR, origin.y - t*0.98)
			game.place_jet()
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			if i >= 0:
				samples.append((now-last)/1000.0)
			last = now
		samples.sort()
		print("%s | 1280x720 | n=150 | median %.2f ms | p95 %.2f ms" % [game.STARTS[route][2],samples[75],samples[142]])
	quit()
