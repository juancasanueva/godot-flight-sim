extends "res://tests/controls.gd"
## Supply the artwork nodes separately so this runs without either optional model.

const TOMCAT := ["BodyArt", "WingArt", "RailArt", "Tanks"]
const STRIKE := ["TankLeft", "TankCenter", "TankRight", "BodyArt", "WingArt", "PodArt"]
const KEYS := [KEY_B, KEY_W, KEY_R, KEY_K]


func mock_parts(jet: Node3D, body: String, parts: Array) -> void:
	for part in [body] + parts:
		var mesh := MeshInstance3D.new()
		mesh.name = part
		jet.add_child(mesh)


func check_parts(jet: Node3D, parts: Array, mask: int, step: String) -> void:
	for i in parts.size():
		check(jet.get_node(parts[i]).visible == bool(mask & (1 << i)), step + ": " + parts[i])


func test() -> void:
	screen.size = Vector2i(1600, 900)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.fleet.path = "user://test-tomcat-%d.json" % Time.get_ticks_usec()
	var file := FileAccess.open(game.fleet.path, FileAccess.WRITE)
	file.store_string('{"Falcon":1,"artwork":33}')
	file.close()
	game.fleet.restore(game)
	key(KEY_TAB)
	var room = game.hangar
	var preview: Node3D = room.effects.get_parent()
	mock_parts(preview, "TomcatBody", TOMCAT)
	room.loadout.preview(preview)
	key(KEY_5)
	if room.view != 4:
		push_error("5 opens the Tomcat loadout")
		quit(1)
		return
	check_parts(preview, TOMCAT, 0, "Clean on legacy profiles")
	var lighting: int = room.stage.lighting
	key(KEY_T)
	check(room.stage.lighting != lighting, "T still controls lighting")
	for i in KEYS.size():
		key(KEYS[i])
		check_parts(preview, TOMCAT, 1 << i, "Key toggle")
		click(room.loadout.slot(room.size, i).get_center())
		check_parts(preview, TOMCAT, 0, "Mouse toggle")
	for code in KEYS:
		key(code)
	check_parts(preview, TOMCAT, 15, "All options")
	key(KEY_0)
	check_parts(preview, TOMCAT, 0, "Clean")
	key(KEY_R)
	key(KEY_W)

	var strike := Node3D.new()
	mock_parts(strike, "StrikeBody", STRIKE)
	room.loadout.preview(strike)
	check_parts(strike, STRIKE, 33, "Strike remains independent")
	room.loadout.toggle(3, strike)
	room.loadout.preview(preview)
	check_parts(preview, TOMCAT, 6, "Switch back to Tomcat")
	mock_parts(game.jet, "TomcatBody", TOMCAT)
	key(KEY_ESCAPE)
	check_parts(game.jet, TOMCAT, 6, "Flight inherits Tomcat options")
	check(game.fleet.remember_paint("Hornet", 0), "Save a paint after fitting weapons")
	room.free()
	game.fleet.restore(game)
	check(game.fleet.paint_for("Falcon", 0) == 1, "Keep existing paints")
	key(KEY_TAB)
	var loadout = game.hangar.loadout
	loadout.preview(strike)
	check_parts(strike, STRIKE, 41, "Restore Strike options")
	preview = game.hangar.effects.get_parent()
	mock_parts(preview, "TomcatBody", TOMCAT)
	loadout.preview(preview)
	check_parts(preview, TOMCAT, 6, "Restore Tomcat options")
	strike.free()
	DirAccess.remove_absolute(game.fleet.path)
	quit(1 if failed else 0)
