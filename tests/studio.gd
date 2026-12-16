extends "res://tests/controls.gd"

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	key(KEY_O)
	room.advance(1.0)
	if not room.get("canopy_open"):
		push_error("O raises the display canopy")
		quit(1)
		return
	check(room.effects.trim.glass.get_shader_parameter("opening") > .4, "Raised glass")
	check(not room.effects.trim.pilot.visible, "No display pilot")
	var deck = room.stage.service
	var arm: Transform3D = deck.arm.transform
	var tug: Transform3D = deck.tug.transform
	var energy: float = room.stage.key.light_energy
	key(KEY_T)
	room.advance(1.0)
	check(room.stage.key.light_energy != energy, "Lighting changes on T")
	check(deck.arm.transform != arm and deck.tug.transform != tug, "Crew and vehicle move")
	await shot("studio-sunset")
	key(KEY_F)
	check(room.photo, "Enter clean photo mode")
	await shot("studio-clean")
	if DisplayServer.get_name() != "headless":
		key(KEY_J)
		check(FileAccess.file_exists(room.last_photo), "Photo saved from private viewport")
	key(KEY_ESCAPE)
	check(room.visible and not room.photo, "Esc exits photo without leaving the hangar")
	key(KEY_T)
	key(KEY_2)
	room.advance(1.0)
	await shot("studio-night")
	key(KEY_O)
	room.advance(1.0)
	check(is_zero_approx(room.effects.trim.glass.get_shader_parameter("opening")), "Close canopy")
	var cameras := []
	for i in room.choices.size():
		key(KEY_O)
		room.advance(1.0)
		key(KEY_SPACE)
		room.advance(1.25)
		check(is_zero_approx(room.effects.trim.glass.get_shader_parameter("opening")), "Startup closes glass")
		check(not cameras.has(room.camera.position), "Unique departure shot")
		cameras.append(room.camera.position)
		key(KEY_ESCAPE)
		key(KEY_TAB)
		key(KEY_RIGHT)
	quit(1 if failed else 0)
