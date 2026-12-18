extends "res://tests/controls.gd"


func test() -> void:
	screen.size = Vector2i(960, 540)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	var path := "user://widow-resume-%d.json" % Time.get_ticks_usec()
	game.fleet.path = path
	game.settings.path = path + ".settings"
	var profile := FileAccess.open(path, FileAccess.WRITE)
	profile.store_string('{"Falcon":1,"Lightning":2,"Widow":99,"artwork":33,"us_artwork":{"Falcon52":0}}')
	profile.close()
	var before := FileAccess.get_sha256(path)
	screen.add_child(game)
	game.set_physics_process(false)
	check(game.effects.livery == 1, "Restore the Falcon paint")
	check(not game.fleet.paints.has("Widow"), "Ignore invalid Widow paint")
	key(KEY_SPACE)
	var position: Vector3 = game.plane.position
	key(KEY_TAB)
	var room = game.hangar
	var present := ResourceLoader.exists("res://models/local/widow.glb")
	check(room.choices.count("Widow") == int(present), "Only offer the installed Widow once")
	var target := "Widow" if present else "Lightning"
	if room.choices.has(target):
		for i in room.choices.size() - room.choices.find(target):
			key(KEY_LEFT)
	if present:
		check(room.effects.trim.airframe == "Widow", "Select the YF-23 from the Falcon")
		key(KEY_O)
		room.advance(1.0)
		key(KEY_ENTER)
		check(game.jet.has_node("WidowBody") and game.state == game.FLYING, "Resume flying the YF-23")
		check(game.plane.position == position, "Keep the flight position")
		check(FileAccess.get_sha256(path) == before, "Switching aircraft does not rewrite paints or stores")
		game._physics_process(.1)
		check(game.plane.position != position, "YF-23 moves in flight")
		key(KEY_F2)
		for i in 7:
			key(KEY_DOWN)
		key(KEY_LEFT)
		key(KEY_ENTER)
		check(not game.settings.visible and game.effects.livery == 0, "Save the original YF-23 paint")
		game.fleet.restore(game)
		check(game.fleet.paint_for("Widow", -1) == 0 and game.fleet.artwork == 33,
			"Restore the YF-23 paint without altering Strike stores")
		before = FileAccess.get_sha256(path)
		key(KEY_TAB)
		key(KEY_LEFT)
	if room.choices.has("Lightning"):
		check(room.effects.trim.airframe == "Lightning" and room.effects.livery == 2, "Preview the saved F-35")
		key(KEY_ENTER)
		check(game.effects.trim.airframe == "Lightning" and game.effects.livery == 2, "Fly the saved F-35")
		key(KEY_TAB)
		if present:
			key(KEY_RIGHT)
			check(room.effects.trim.airframe == "Widow" and room.effects.livery == 0, "Preview the saved YF-23")
		for i in room.choices.size() - room.choices.find(target):
			key(KEY_RIGHT)
		key(KEY_ENTER)
		check(game.effects.trim.airframe == "Falcon" and game.effects.livery == 1, "Restore Falcon paint")
	check(FileAccess.get_sha256(path) == before, "Previewing leaves the saved fleet byte-identical")
	DirAccess.remove_absolute(path)
	if present:
		DirAccess.remove_absolute(path + ".settings")
	print("Mid-flight fleet: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
