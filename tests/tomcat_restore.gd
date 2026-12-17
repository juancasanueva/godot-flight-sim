extends "res://tests/controls.gd"

var path := "user://tomcat-restore-%d.json" % Time.get_ticks_usec()


func enter() -> void:
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.fleet.path = path
	game.fleet.restore(game)
	key(KEY_TAB)


func test() -> void:
	screen.size = Vector2i(1600, 900)
	root.add_child(screen)
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string('{"Falcon":1,"Strike":3,"Hornet":2,"artwork":63}')
	file.close()
	var old := FileAccess.get_sha256(path)
	enter()
	if not (game.hangar.choices.has("Strike") and game.hangar.choices.has("Tomcat")):
		DirAccess.remove_absolute(path)
		quit(0)
		return
	click(game.hangar._slot(game.hangar.choices.find("Tomcat")).get_center())
	check(game.hangar.loadout.selected == 0, "Legacy profile starts with a clean Tomcat")
	for code in [KEY_5, KEY_B, KEY_R, KEY_W, KEY_W, KEY_LEFT]:
		key(code)
	check(game.hangar.effects.livery == 3 and game.hangar.loadout.selected == 63,
		"Selecting Tomcat stores preserves Strike paint and all six Strike toggles")
	if not game.hangar.loadout.available:
		# Older Strike exports have no selectable stores.
		DirAccess.remove_absolute(path)
		quit(1 if failed else 0)
		return
	key(KEY_5)
	key(KEY_R)
	check(FileAccess.get_sha256(path) == old, "Only commit on hangar exit")
	key(KEY_ESCAPE)
	check(not game.jet.get_node("TankRight").visible, "Strike R disables only the right tank")
	game.free()
	enter()
	click(game.hangar._slot(game.hangar.choices.find("Tomcat")).get_center())
	check(game.hangar.loadout.selected == 5, "Restore both Tomcat missile groups after leaving in Strike")
	key(KEY_ESCAPE)
	check(game.jet.get_node("BodyArt").visible and game.jet.get_node("RailArt").visible
		and not game.jet.get_node("WingArt").visible and not game.jet.get_node("Tanks").visible,
		"Flight uses only the saved Tomcat stores")
	for code in [KEY_TAB, KEY_5, KEY_0, KEY_LEFT, KEY_ESCAPE]:
		key(code)
	check(game.effects.livery == 3 and not game.jet.get_node("TankRight").visible,
		"Cleaning Tomcat keeps Strike paint and modifications")
	var restored = JSON.parse_string(FileAccess.get_file_as_string(path))
	check(restored.artwork == 59 and restored.Falcon == 1 and restored.Strike == 3
		and restored.Hornet == 2 and restored.get("tomcat_artwork", 0) == 0,
		"Legacy profile retains all cosmetics after clearing Tomcat")
	DirAccess.remove_absolute(path)
	quit(1 if failed else 0)
