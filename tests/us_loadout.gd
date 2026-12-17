extends "res://tests/controls.gd"
## Exercise the same selection, preview and exit paths as the player.

const PACK := preload("res://flight/airframe/us_pack.gd")
const PAIRS := ["OuterA","OuterB","MidA","MidB","InnerA","InnerB"]
const KEYS := [KEY_Q, KEY_A, KEY_W, KEY_S, KEY_E, KEY_D]


func inspect(jet: Node3D, parts: Array, mask: int) -> void:
	for i in parts.size():
		var part := jet.get_node_or_null(parts[i]) as Node3D
		check(part != null and part.visible == bool(mask & (1 << i)), str(jet.name, ": ", parts[i]))


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var fleet = game.fleet
	fleet.path = "user://us-art-%d.json" % Time.get_ticks_usec()
	fleet.restore(game)
	key(KEY_TAB)
	var room = game.hangar
	if not PACK.available():
		key(KEY_5)
		check(room.view == 0 and not room.loadout.available, "No US pack keeps the original Falcon")
		check(OS.get_environment("BAY_REQUIRE_US") != "1", "Optional US pack not installed")
		quit(1 if failed else 0)
		return

	var expected := {}
	for prefix in ["Falcon", "Hornet", "Eagle", "Strike", "Tomcat"]:
		if not room.choices.has(prefix):
			check(OS.get_environment("BAY_REQUIRE_US") != "1", "Missing " + prefix)
			continue
		click(room._slot(room.choices.find(prefix)).get_center())
		key(KEY_5)
		if room.view != 4:
			push_error(prefix + " should have a loadout")
			quit(1)
			return
		var jet: Node3D = room.effects.get_parent()
		var parts: Array = room.loadout.kit.parts
		inspect(jet, parts, 0)
		var mask := 0
		match prefix:
			"Tomcat":
				key(KEY_W)
				key(KEY_S)
				check(not jet.get_node("WingArt").visible and jet.get_node("Sparrows").visible, "Replace Phoenix")
				key(KEY_W)
				check(jet.get_node("WingArt").visible and not jet.get_node("Sparrows").visible, "Restore Phoenix")
				for code in [KEY_B,KEY_R,KEY_K,KEY_S]:
					key(code)
				mask = 29
			"Strike":
				for code in [KEY_L,KEY_C,KEY_R,KEY_B,KEY_W,KEY_P]:
					key(code)
				mask = 63
			_:
				check(parts == PAIRS, "Stable station order")
				for i in KEYS.size():
					key(KEYS[i])
					inspect(jet, parts, 1 << i)
					click(room.loadout.slot(room.size, i).get_center())
					inspect(jet, parts, 0)
				mask = {"Falcon":21, "Hornet":42, "Eagle":25}[prefix]
				for i in [0,2,4]:
					key(KEYS[i + 1])
					if mask & (1 << i):
						key(KEYS[i])
		expected[prefix] = [parts,mask]
		inspect(jet, parts, mask)
		room.advance(1.0)
		await shot("us-" + prefix)
		if prefix == "Hornet":
			key(KEY_Y)
			room.advance(2.3)
			var tip: Node3D = jet.get_node("OuterB").find_child("AIM120*", true, false)
			check(tip != null and tip.global_position.y > 2.0, "Folded wing carries the tip store")
			await shot("us-fold")
		key(KEY_ESCAPE)
		inspect(game.jet, parts, mask)
		key(KEY_TAB)
	check(fleet.remember_paint("Falcon", 1), "Paint change preserves artwork")
	key(KEY_ESCAPE)
	var saved_path: String = fleet.path
	game.free()
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = saved_path
	screen.add_child(game)
	game.set_physics_process(false)
	fleet = game.fleet
	key(KEY_SPACE)
	check(game.state == game.FLYING, "Start directly after restart")
	inspect(game.jet, PAIRS, 21)
	game.formation.wingmen.join(game)
	for escort in game.formation.wingmen.jets:
		inspect(escort, PAIRS, 21)
	game.formation.wingmen.dismiss()
	key(KEY_TAB)
	room = game.hangar
	for prefix in expected:
		click(room._slot(room.choices.find(prefix)).get_center())
		inspect(room.effects.get_parent(), expected[prefix][0], expected[prefix][1])
		key(KEY_5)
		key(KEY_0)
		inspect(room.effects.get_parent(), expected[prefix][0], 0)
	key(KEY_ESCAPE)
	var file := FileAccess.open(fleet.path, FileAccess.WRITE)
	file.store_string('{"tomcat_artwork":15,"tomcat_sparrows":true,"us_artwork":{"Falcon":3,"Hornet":42,"Eagle":64}}')
	file.close()
	var before := FileAccess.get_sha256(fleet.path)
	fleet.restore(game)
	check(fleet.us_artwork == {"Hornet":42} and fleet.tomcat_artwork == 15
		and FileAccess.get_sha256(fleet.path) == before, "Reject overlapping or invalid pairs without rewriting the profile")
	DirAccess.remove_absolute(fleet.path)
	quit(1 if failed else 0)
