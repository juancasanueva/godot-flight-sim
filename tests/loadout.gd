extends "res://tests/controls.gd"

const PARTS := ["TankLeft", "TankCenter", "TankRight", "BodyArt", "WingArt", "PodArt"]
const KEYS := [KEY_L, KEY_C, KEY_R, KEY_B, KEY_W, KEY_P]


func check_parts(jet: Node3D, mask: int, step: String) -> void:
	for i in PARTS.size():
		check(jet.get_node(PARTS[i]).visible == bool(mask & (1 << i)), step + ": " + PARTS[i])


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.fleet.path = "user://test-loadout-%d.json" % Time.get_ticks_usec()
	game.fleet.artwork = 0
	key(KEY_TAB)
	var room = game.hangar
	key(KEY_5)
	var us := preload("res://flight/airframe/us_pack.gd").available()
	check(room.view == (4 if us else 0), "Falcon loadout needs the optional pack")
	if us:
		key(KEY_5)
	if room.choices.has("Strike"):
		click(room._slot(room.choices.find("Strike")).get_center())
	var jet: Node3D = room.effects.get_parent()
	if not jet.has_node("StrikeBody") or not jet.has_node("TankCenter"):
		check(OS.get_environment("BAY_REQUIRE_LOADOUT") != "1", "Install the converted F-15E artwork")
		key(KEY_5)
		check(room.view == (4 if us and not jet.has_node("StrikeBody") else 0), "Only installed artwork opens a panel")
		quit(1 if failed else 0)
		return

	check_parts(jet, 0, "Clean by default")
	key(KEY_5)
	if room.view != 4:
		push_error("5 opens the loadout view")
		quit(1)
		return
	room.advance(1.0)
	await shot("loadout-clean")
	for i in PARTS.size():
		key(KEYS[i])
		check_parts(jet, 1 << i, "Independent preview")
		key(KEYS[i])
		check_parts(jet, 0, "Toggle off")
		click(room.loadout.slot(room.size, i).get_center())
		check_parts(jet, 1 << i, "Click preview")
		key(KEY_0)
	for code in KEYS:
		key(code)
	check_parts(jet, 63, "Full display")
	await shot("loadout-full")
	click(room.loadout.slot(room.size, PARTS.size()).get_center())
	check_parts(jet, 0, "Clean button")
	key(KEY_R)
	key(KEY_B)
	key(KEY_1)
	key(KEY_L)
	check_parts(jet, 12, "Editing stops in other views")
	key(KEY_5)
	key(KEY_RIGHT)
	check(room.view == 0, "Switching aircraft closes the loadout view")
	key(KEY_LEFT)
	check_parts(room.effects.get_parent(), 12, "Selection survives aircraft previews")
	key(KEY_SPACE)
	key(KEY_SPACE)
	check_parts(game.jet, 12, "Flight inherits the preview")
	var live: Node3D = game.jet
	key(KEY_TAB)
	click(room.loadout.button(room.size).get_center())
	key(KEY_0)
	key(KEY_C)
	key(KEY_W)
	check_parts(live, 12, "Preview leaves active flight unchanged")
	key(KEY_ESCAPE)
	check(game.jet == live, "Apply without recreating aircraft")
	check_parts(live, 18, "Apply when returning to the same aircraft")
	key(KEY_TAB)
	key(KEY_5)
	check_parts(room.effects.get_parent(), 18, "Reopen with same options")
	key(KEY_0)
	key(KEY_SPACE)
	check_parts(live, 0, "Clean flight on resume")
	DirAccess.remove_absolute(game.fleet.path)
	quit(1 if failed else 0)
