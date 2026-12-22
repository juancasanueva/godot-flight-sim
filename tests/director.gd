extends "res://tests/lighting.gd"

func pointer(point: Vector2, down: bool) -> void:
	var event := InputEventMouseButton.new()
	event.position = point
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = down
	game._unhandled_input(event)

func test() -> void:
	screen.size = Vector2i(960,540)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var reel = game.cinema
	var cam: Camera3D = game.camera
	if not reel.has_method("seek"):
		push_error("Missing replay scrubber")
		quit(1)
		return

	key(KEY_5)
	key(KEY_SPACE)
	for i in 235:
		game._physics_process(1.0/60)
	var live: Vector3 = game.plane.position
	key(KEY_L)
	key(KEY_RIGHT)
	check(reel.paused and reel.play_time == 1, "Seek and hold")
	var bar: Rect2 = reel.timeline(game.hud.size)
	pointer(bar.get_center(),true)
	check(is_equal_approx(reel.play_time,reel.duration()*0.5), "Click timeline")
	var drag := InputEventMouseMotion.new()
	drag.position = bar.end + Vector2(30,0)
	game._unhandled_input(drag)
	pointer(drag.position,false)
	check(reel.proxy.position.is_equal_approx(live), "Drag clamps at newest sample")
	key(KEY_HOME)
	key(KEY_DOWN)
	key(KEY_DOWN)
	key(KEY_ENTER)
	reel.advance(1.0)
	check(reel.play_time == 0.25 and game.plane.position == live, "Quarter speed without rewinding")
	key(KEY_ENTER)
	await process_frame
	await process_frame
	var held_view := cam.transform
	await shot("timeline")
	check(cam.transform == held_view,"Paused camera holds the shot")
	key(KEY_L)

	key(KEY_X)
	await shot("spot")
	var stand := cam.position
	var base: float = game.bay.height_at(stand.x,stand.z)
	check(base > 0 and absf(stand.y-base-2.2) < 0.01, "Observer above ground")
	game._physics_process(0.1)
	await process_frame
	check(cam.position == stand and -cam.basis.z.dot(stand.direction_to(game.jet.position)) > 0.999, "Stationary tracking")
	key(KEY_X)
	await process_frame
	await process_frame
	check(cam.position != stand, "Second observation point")
	key(KEY_X)

	reel.dof = 2
	key(KEY_P)
	await shot("focus")
	var eye: CameraAttributesPractical = cam.attributes
	check(eye.dof_blur_far_enabled and eye.dof_blur_near_enabled and eye.auto_exposure_enabled, "Focus with auto exposure")
	key(KEY_TAB)
	var start := cam.position
	live = game.plane.position
	reel.drive(cam,game.bay,Vector3(1,1,-1),false,0.5)
	var before := cam.basis
	drag.relative = Vector2(45,-25)
	game.dragging = true
	game._unhandled_input(drag)
	game.dragging = false
	await process_frame
	check(cam.position.distance_to(start)>5 and cam.basis != before and game.plane.position == live, "Free drone, frozen flight")
	key(KEY_TAB)
	await process_frame
	await process_frame
	check(cam.position.is_equal_approx(start), "Return to orbit")

	if DisplayServer.get_name() != "headless":
		reel.capture_scale = 2
		key(KEY_J)
		check(reel.target and reel.target.size == screen.size*2 and reel.target.world_3d == screen.world_3d, "Render scene at capture resolution")
		await shot("native")
		var photos := Array(DirAccess.open("user://").get_files()).filter(func(f): return f.begins_with("Skyline-") and f.ends_with(".png"))
		check(photos.size() == 1 and reel.target == null, "Save once and release viewport")
		if photos.size() == 1:
			var image := Image.load_from_file("user://"+photos[0])
			check(image.get_size() == screen.size*2, "Double resolution")
		key(KEY_J)
		await process_frame
		await process_frame
	key(KEY_ESCAPE)
	await process_frame
	await process_frame
	check(not eye.dof_blur_far_enabled and not eye.dof_blur_near_enabled and reel.target == null, "Cancel and restore camera")
	if DisplayServer.get_name() != "headless":
		var saved := Array(DirAccess.open("user://").get_files()).filter(func(f): return f.begins_with("Skyline-") and f.ends_with(".png"))
		check(saved.size() == 1, "Cancelled capture writes no PNG")
	print("Director: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
