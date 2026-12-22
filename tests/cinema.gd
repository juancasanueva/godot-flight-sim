extends "res://tests/lighting.gd"

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_5)
	key(KEY_SPACE)
	for i in 235:
		game._physics_process(1.0/60)
	var resume: Transform3D = game.jet.transform
	key(KEY_L)
	await shot("replay")
	check(game.jet.position.distance_to(resume.origin) > 40 and game.plane.position == resume.origin, "replay without rewinding live plane")
	key(KEY_L)
	await process_frame
	check(game.jet.transform.is_equal_approx(resume), "return from replay")
	key(KEY_G)
	await shot("flyby")
	var fixed: Vector3 = game.camera.position
	for i in 15:
		game._physics_process(1.0/60)
	await process_frame
	check(game.camera.position == fixed, "fixed flyby camera")
	key(KEY_G)
	key(KEY_P)
	var pos: Vector3 = game.plane.position
	game._physics_process(0.1)
	await process_frame
	var lens: float = game.camera.fov
	key(KEY_EQUAL)
	await shot("photo")
	check(game.plane.position == pos and game.camera.fov < lens, "photo holds motion and adjusts lens")
	if DisplayServer.get_name() != "headless" and OS.get_environment("BAY_TEST_PHOTO") == "1":
		key(KEY_J)
		for frame in 5:
			await process_frame
		var folder := DirAccess.open("user://")
		var photos := Array(folder.get_files()).filter(func(f): return f.begins_with("Skyline-") and f.ends_with(".png"))
		check(photos.size() == 1, "one saved photo in clean user directory")
		if photos.size() == 1:
			var photo := Image.load_from_file("user://"+photos[0])
			check(photo.get_size() == screen.size, "saved full viewport")
	key(KEY_ESCAPE)
	game._physics_process(0.1)
	check(game.plane.position != pos, "exit photo resumes motion")
	key(KEY_6)
	check(game.runway.rolling and game.plane.speed == 0, "SFO departure route")
	await shot("takeoff")
	key(KEY_7)
	check(not game.runway.rolling and game.plane.position.z > 22000, "SFO approach route")
	await shot("approach")
	print("Cinema: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
