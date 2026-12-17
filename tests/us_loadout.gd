extends "res://tests/controls.gd"
## Exercise the same selection, preview and exit paths as the player.

const PACK := preload("res://flight/airframe/us_pack.gd")
const PAIRS := ["OuterA","OuterB","MidA","MidB","InnerA","InnerB"]
const KEYS := [KEY_Q, KEY_A, KEY_W, KEY_S, KEY_E, KEY_D]
const ASQ213 := 1 << 12
const SNIPER := 1 << 13


func inspect(jet: Node3D, parts: Array, mask: int) -> void:
	if jet.has_node("EaglePylons"):
		check(jet.get_node("EaglePylons").visible == (mask != 0), "Eagle pylons follow the loadout")
	for i in parts.size():
		var part := jet.get_node_or_null(parts[i]) as Node3D
		check(part != null and part.visible == bool(mask & (1 << i)), str(jet.name, ": ", parts[i]))


func _stations(room, jet: Node3D) -> int:
	var parts: Array = room.loadout.kit.parts
	var labels := ["AIM-9X", "AIM-120", "AIM-9X", "AIM-120", "AIM-7", "GBU-24", "AGM-88", "AGM-65",
		"Tanks ×2", "GBU-24", "AGM-88", "AGM-65", "Clean"]
	var keys := [KEY_Q, KEY_A, KEY_W, KEY_S, KEY_X, KEY_E, KEY_D, KEY_C, KEY_K, KEY_R, KEY_H, KEY_B]
	var pods := ResourceLoader.exists("res://models/local/falcon_blk52_pods.glb")
	if pods:
		labels.insert(12, "ASQ-213")
		labels.insert(13, "Sniper")
		check(room.loadout.kit.headings.get(12) == "PODS" and parts.slice(12) == ["ASQ213", "Sniper"],
			"Independent F-16 intake pods")
	check(room.loadout.kit.labels == labels and parts.size() == labels.size() - 1, "F-16 station menus")
	if parts.size() != labels.size() - 1:
		return 0
	var mask := 0
	for group in [[0, 1], [2, 3, 4], [5, 6, 7], [8, 9, 10, 11]]:
		for i in group:
			key(keys[i])
			inspect(jet, parts, mask | (1 << i))
			click(room.loadout.slot(room.size, i).get_center())
			inspect(jet, parts, mask)
			key(keys[i])
		mask |= 1 << group.back()
	if pods:
		key(KEY_N)
		inspect(jet, parts, mask | ASQ213)
		click(room.loadout.slot(room.size, 13).get_center())
		inspect(jet, parts, mask | ASQ213 | SNIPER)
		click(room.loadout.slot(room.size, 12).get_center())
		inspect(jet, parts, mask | SNIPER)
		key(KEY_M)
		inspect(jet, parts, mask)
		key(KEY_M)
	click(room.loadout.slot(room.size, parts.size()).get_center())
	inspect(jet, parts, 0)
	if pods:
		_wing_only_install(jet, parts)
	for code in [KEY_Q, KEY_X, KEY_E, KEY_R]:
		key(code)
	if pods:
		key(KEY_N)
		key(KEY_M)
	# Both GBU-24 pairs and any intake pods must survive restart.
	return 1 | (1 << 4) | (1 << 5) | (1 << 9) | ((ASQ213 | SNIPER) if pods else 0)


func _wing_only_install(jet: Node3D, parts: Array) -> void:
	var selection := preload("res://flight/director/loadout.gd").new()
	var fallback := Node3D.new()
	for part in ["FalconBody"] + parts.slice(0, 12):
		var child := Node3D.new()
		child.name = part
		fallback.add_child(child)
	selection.masks.Falcon52 = 1 | ASQ213 | SNIPER
	selection.preview(fallback)
	check(selection.kit.parts == parts.slice(0, 12) and selection.kit.shortcuts[12] == KEY_0,
		"Original wing menu without pod artwork")
	inspect(fallback, selection.kit.parts, 1)
	selection.toggle(1, fallback)
	selection.preview(jet)
	inspect(jet, parts, 2 | ASQ213 | SNIPER)
	selection.preview(fallback)
	selection.toggle(12, fallback)
	selection.preview(jet)
	inspect(jet, parts, 0)
	fallback.free()


func _eagle(room, jet: Node3D) -> int:
	var kit: Dictionary = room.loadout.kit
	var labels := ["AIM-9X", "AIM-120", "AIM-9X", "AIM-120", "AGM-65", "GBU-24", "AIM-7", "AGM-88", "Clean"]
	check(kit.headings == {0:"OUTER", 2:"MIDDLE", 4:"INNER", 8:"RESET"} and kit.labels == labels,
		"Eagle: two outer, two middle and four inner options")
	if kit.parts.size() != 8:
		return 0
	var keys := KEYS + [KEY_C, KEY_R]
	var mask := 0
	for group in [[0, 1], [2, 3], [4, 5, 6, 7]]:
		for i in group:
			key(keys[i])
			inspect(jet, kit.parts, mask | (1 << i))
			click(room.loadout.slot(room.size, i).get_center())
			inspect(jet, kit.parts, mask)
			key(keys[i])
		mask |= 1 << group.back()
	click(room.loadout.slot(room.size, 8).get_center())
	inspect(jet, kit.parts, 0)
	for code in [KEY_Q, KEY_W, KEY_R]:
		key(code)
	return 1 | 4 | 128


func _eagle_profiles(fleet, jet: Node3D) -> void:
	var selection = fleet.loadout()
	selection.preview(jet)
	var parts: Array = selection.kit.parts
	for outer in [0, 1, 2]:
		for middle in [0, 4, 8]:
			for inner in [0, 16, 32, 64, 128]:
				var mask: int = outer | middle | inner
				selection.toggle(parts.size(), jet)
				for i in parts.size():
					if mask & (1 << i):
						selection.toggle(i, jet)
				check(fleet.remember_artwork(0, 0, 0, selection.masks), "Save Eagle configuration")
				fleet.restore(game)
				selection = fleet.loadout()
				selection.preview(jet)
				inspect(jet, parts, mask)
				for i in parts.size():
					var group := 3 if i < 2 else (12 if i < 4 else 240)
					selection.selected = mask
					selection.toggle(i, jet)
					inspect(jet, parts, (mask & ~group) | ((1 << i) & ~mask))
	for middle in [0, 4, 8]:
		for inner in [0, 16, 32]:
			var file := FileAccess.open(fleet.path, FileAccess.WRITE)
			file.store_string(JSON.stringify({"us_artwork":{"Eagle":2 | middle | inner}}))
			file.close()
			fleet.restore(game)
			selection = fleet.loadout()
			selection.preview(jet)
			inspect(jet, parts, 2 | (inner if inner else middle << 4))
			selection.toggle(parts.size(), jet)
			check(fleet.remember_artwork(0, 0, 0, selection.masks), "Save a clean Eagle")
			fleet.restore(game)
			selection = fleet.loadout()
			selection.preview(jet)
			inspect(jet, parts, 0)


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
			"Eagle":
				mask = _eagle(room, jet)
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
			"Falcon" when jet.has_node("FalconBody") and ResourceLoader.exists("res://models/local/falcon_blk52_pylons.glb"):
				mask = _stations(room, jet)
			_:
				check(parts == PAIRS, "Stable station order")
				var heading := "WINGTIP" if prefix == "Hornet" else "OUTER"
				check(room.loadout.kit.headings[0] == heading, prefix + " first station: " + heading)
				for i in KEYS.size():
					key(KEYS[i])
					inspect(jet, parts, 1 << i)
					click(room.loadout.slot(room.size, i).get_center())
					inspect(jet, parts, 0)
				mask = {"Falcon":21, "Hornet":42}[prefix]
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
	inspect(game.jet, expected.Falcon[0], expected.Falcon[1])
	game.formation.wingmen.join(game)
	for escort in game.formation.wingmen.jets:
		inspect(escort, expected.Falcon[0], expected.Falcon[1])
	game.formation.wingmen.dismiss()
	key(KEY_TAB)
	room = game.hangar
	for prefix in expected:
		click(room._slot(room.choices.find(prefix)).get_center())
		inspect(room.effects.get_parent(), expected[prefix][0], expected[prefix][1])
		key(KEY_5)
		key(KEY_0)
		inspect(room.effects.get_parent(), expected[prefix][0], 0)
	click(room._slot(room.choices.find("Falcon")).get_center())
	key(KEY_ESCAPE)
	var file := FileAccess.open(fleet.path, FileAccess.WRITE)
	file.store_string('{"tomcat_artwork":15,"tomcat_sparrows":true,"us_artwork":{"Falcon":3,"Falcon52":768,"Hornet":42,"Eagle":64,"EagleEX":80}}')
	file.close()
	var before := FileAccess.get_sha256(fleet.path)
	fleet.restore(game)
	check(fleet.us_artwork == {"Hornet":42} and fleet.tomcat_artwork == 15
		and FileAccess.get_sha256(fleet.path) == before, "Reject overlapping or invalid pairs without rewriting the profile")
	if expected.has("Eagle"):
		key(KEY_TAB)
		click(room._slot(room.choices.find("Eagle")).get_center())
		_eagle_profiles(fleet, room.effects.get_parent())
		click(room._slot(room.choices.find("Falcon")).get_center())
		key(KEY_ESCAPE)
	if expected.Falcon[0].size() >= 12:
		file = FileAccess.open(fleet.path, FileAccess.WRITE)
		file.store_string('{"us_artwork":{"Falcon":85}}')
		file.close()
		fleet.restore(game)
		var legacy = fleet.loadout()
		legacy.preview(game.jet)
		inspect(game.jet, legacy.kit.parts, 1 | (1 << 4) | (1 << 7) | (1 << 8))
		legacy.toggle(legacy.kit.parts.size(), game.jet)
		check(fleet.remember_artwork(0, 0, 0, legacy.masks), "Save a clean Block 52")
		fleet.restore(game)
		legacy = fleet.loadout()
		legacy.preview(game.jet)
		inspect(game.jet, legacy.kit.parts, 0)
	DirAccess.remove_absolute(fleet.path)
	quit(1 if failed else 0)
