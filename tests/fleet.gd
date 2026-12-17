extends "res://tests/controls.gd"

func spawn() -> void:
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)

func paint(steps: int, save: bool) -> void:
	key(KEY_F2)
	for i in 7:
		key(KEY_DOWN)
	for i in steps:
		key(KEY_RIGHT)
	key(KEY_ENTER if save else KEY_ESCAPE)

func select_other() -> void:
	var room = game.hangar
	if room.choices.has("Strike"):
		click(room._slot(room.choices.find("Strike")).get_center())
	else:
		key(KEY_LEFT)

func test() -> void:
	screen.size = Vector2i(1600,900)
	root.add_child(screen)
	spawn()
	if not game.get("fleet"):
		push_error("Remember each airframe independently")
		quit(1)
		return
	var path := "user://test-fleet-%d.json" % Time.get_ticks_usec()
	var prefs := path + ".settings"
	game.fleet.path = path
	game.settings.path = prefs
	paint(1, true)
	var paint_one: int = game.effects.livery
	key(KEY_TAB)
	select_other()
	var other: String = game.hangar.effects.trim.airframe
	var separate: bool = other != "Falcon"
	var art: bool = other == "Strike" and game.hangar.loadout.available
	if art:
		key(KEY_5)
		key(KEY_0)
		key(KEY_L)
		key(KEY_P)
	key(KEY_ESCAPE)
	if separate:
		paint(1, true)
	var paint_two: int = game.effects.livery
	var before := [FileAccess.get_sha256(prefs), FileAccess.get_sha256(path)]
	paint(1, false)
	check(before == [FileAccess.get_sha256(prefs), FileAccess.get_sha256(path)], "Cancel touches neither file")
	check(game.effects.livery == paint_two, "Cancelled preview remains unsaved")
	game.free()
	spawn()
	game.fleet.path = path
	game.settings.path = prefs
	game.settings.restore()
	game.fleet.restore(game)
	check(game.effects.livery == paint_one, "Restore first paint at startup")
	key(KEY_TAB)
	select_other()
	check(game.hangar.effects.livery == paint_two, "Restore second paint on preview")
	if art:
		check(game.hangar.loadout.selected == 33, "Strike cosmetics survive restart")
	key(KEY_ESCAPE)
	check(game.effects.livery == paint_two, "Paint carries into flight")
	if art:
		check(game.jet.get_node("TankLeft").visible and not game.jet.get_node("TankCenter").visible,
			"Only selected artwork restored")
	# Invalid values must not silently overwrite an existing profile.
	var file := FileAccess.open(path,FileAccess.WRITE)
	file.store_string('{"Eagle":-1,"Hornet":"3","Falcon":99,"Strike":1.5,"artwork":64,"tomcat_artwork":16}')
	file.close()
	var checksum := FileAccess.get_sha256(path)
	game.fleet.restore(game)
	check(game.fleet.paints.is_empty() and game.fleet.artwork == 0 and game.fleet.tomcat_artwork == 0
		and checksum == FileAccess.get_sha256(path),
		"Ignore invalid profiles without rewriting them")
	for mask in [63, 24, 0]:
		check(game.fleet.remember_artwork(mask) and game.fleet.remember_paint("Hornet", 0), "Save cosmetics")
		game.fleet.restore(game)
		check(game.fleet.artwork == mask and game.fleet.paint_for("Hornet",1) == 0, "Round-trip through disk")
	for f in [path, prefs]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(f))
	quit(1 if failed else 0)
