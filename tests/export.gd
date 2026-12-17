extends "res://tests/lighting.gd"
## Run with a display to also exercise the replay camera and actual readback.

func check_stream() -> void:
	var clip := preload("res://flight/director/movie.gd").new()
	var frame := Image.create_empty(64,36,false,Image.FORMAT_RGB8)
	check(clip.begin(frame.get_size(),2), "create temporary movie")
	frame.fill(Color.RED)
	check(clip.append(frame) and not clip.finish(), "never publish incomplete stream")
	frame.fill(Color.BLUE)
	check(clip.append(frame) and clip.finish(), "publish complete stream")
	var file := FileAccess.open(clip.path,FileAccess.READ)
	if not file:
		check(false, "movie missing")
		return
	check(file.get_buffer(4).get_string_from_ascii() == "RIFF" and file.get_32() == file.get_length()-8, "RIFF size")
	file.seek(file.get_length()-40)
	check(file.get_buffer(4).get_string_from_ascii() == "idx1" and file.get_32() == 32, "two frame index")
	for expected in [Color.RED, Color.BLUE]:
		var entry := file.get_position()
		file.seek(entry+8)
		var offset := file.get_32()
		var length := file.get_32()
		file.seek(220+offset)
		check(file.get_buffer(4).get_string_from_ascii() == "00dc" and file.get_32() == length, "index points to compressed frame")
		var decoded := Image.new()
		check(decoded.load_jpg_from_buffer(file.get_buffer(length)) == OK, "valid JPEG frame")
		if not decoded.is_empty():
			var pixel := decoded.get_pixel(0,0)
			check(absf(pixel.r-expected.r)+absf(pixel.b-expected.b)<0.05, "decode frames in order")
		file.seek(entry+16)
	file.close()
	DirAccess.remove_absolute(clip.path)

func test() -> void:
	check_stream()
	screen.size = Vector2i(1280,720)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.start(3,game.FLYING)
	var reel = game.cinema
	for i in 31:
		game._physics_process(1.0/60)
	var live: Vector3 = game.plane.position
	key(KEY_L)
	key(KEY_END)
	key(KEY_J)
	if not reel.has_method("export_movie"):
		check(false, "J in replay exports the current cut")
		quit(1)
		return
	if DisplayServer.get_name() == "headless":
		check(not reel.movie and reel.paused and reel.replay and reel.hint.contains("display"), "no capture without display")
	else:
		await process_frame
		await process_frame
		check(reel.movie != null and not game.hud.visible and not game.monitor.visible, "clean movie frame")
		var cancelled: String = reel.movie.path
		key(KEY_F2)
		key(KEY_ESCAPE)
		check(not game.settings.visible and not reel.movie and reel.replay and reel.paused and reel.play_time == reel.duration(), "cancel restores paused replay")
		check(not FileAccess.file_exists(cancelled) and not FileAccess.file_exists(cancelled+".part"), "cancel discards partial file")
		key(KEY_L)
		var highlights := InputEventKey.new()
		highlights.pressed = true
		highlights.keycode = KEY_L
		highlights.shift_pressed = true
		game._unhandled_input(highlights)
		key(KEY_ENTER)
		game.settings.values[3] = 1
		game.monitor.configure()
		check(game.monitor.visible, "metrics enabled before export")
		key(KEY_J)
		var path: String = reel.movie.path
		var count := ceili(reel.duration()*30/reel.rate)
		for i in count+5:
			await process_frame
			if not reel.movie:
				break
			check(not game.hud.visible and not game.monitor.visible, "metrics excluded")
		check(not reel.movie and reel.edit != null and reel.paused and reel.play_time == 0 and game.hud.visible, "restore highlight timeline")
		check(FileAccess.file_exists(path) and not FileAccess.file_exists(path+".part"), "published clip")
		if FileAccess.file_exists(path):
			var file := FileAccess.open(path,FileAccess.READ)
			file.seek(48)
			check(file.get_32() == count, "fixed-rate frame count at half speed")
			print(path," frames: ",count)
	key(KEY_L)
	check(not reel.replay and game.plane.position == live, "flight unchanged")
	quit(1 if failed else 0)
