extends "res://tests/controls.gd"
## Exercise the same keys, clicks, preview and flight handoff as a pilot.
const PACK := "res://models/local/russian_weapon_pack.glb"
const PARTS := ["R73", "R77M", "R77", "RVV", "R27R", "R33", "Kh29", "LASM"]
const KEYS := [KEY_Q, KEY_A, KEY_W, KEY_S, KEY_E, KEY_D, KEY_R, KEY_C]


func inspect(jet: Node3D, mask: int) -> void:
	for i in PARTS.size():
		var pair := jet.get_node(PARTS[i]) as Node3D
		check(pair.visible == bool(mask & (1 << i)), "Pair selection: " + PARTS[i])
		check(pair.get_child_count() == 2, "Left and right stores")
		var left := pair.get_child(0) as MeshInstance3D
		var right := pair.get_child(1) as MeshInstance3D
		check(left.position.x < 0 and left.position.x == -right.position.x and left.mesh == right.mesh,
			"Symmetric shared meshes")
		check(left.basis.x.normalized().is_equal_approx(Vector3.FORWARD) and left.scale.is_equal_approx(Vector3.ONE * .1),
			"Source nose points forward at aircraft scale")
		check(left.mesh.surface_get_material(0).albedo_texture != null, "Pack texture")
		if PARTS[i] in ["R73", "Kh29"]:
			check(left.get_child_count() == 1 and right.get_child_count() == 1, "Separate glass")


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var fleet = game.fleet
	fleet.path = "user://flanker-test-%d.json" % Time.get_ticks_usec()
	var legacy := FileAccess.open(fleet.path, FileAccess.WRITE)
	legacy.store_string('{"artwork":33,"tomcat_artwork":6}')
	legacy.close()
	fleet.restore(game)
	key(KEY_TAB)
	var room = game.hangar
	if not room.choices.has("Flanker") or not ResourceLoader.exists(PACK):
		if room.choices.has("Flanker"):
			click(game.hangar._slot(game.hangar.choices.find("Flanker")).get_center())
			key(KEY_5)
			check(room.view == 0 and not room.loadout.available, "Missing pack keeps original hangar")
		check(OS.get_environment("BAY_REQUIRE_STORES") != "1", "Install the local Su-35 and pack")
		DirAccess.remove_absolute(fleet.path)
		quit(1 if failed else 0)
		return
	click(game.hangar._slot(game.hangar.choices.find("Flanker")).get_center())
	key(KEY_5)
	if room.view != 4 or room.effects.trim.airframe != "Flanker":
		push_error("5 opens the Su-35 loadout")
		quit(1)
		return
	var model: Node3D = room.effects.get_parent()
	inspect(model, 0)
	for i in KEYS.size():
		key(KEYS[i])
		inspect(model, 1 << i)
		if i % 2:
			click(room.loadout.slot(room.size, i).get_center())
			inspect(model, 0)
	for i in [0,2,4,6]:
		click(room.loadout.slot(room.size, i).get_center())
	room.advance(1)
	inspect(model, 85)
	await shot("flanker-kit")
	key(KEY_0)
	inspect(model, 0)
	for code in [KEY_A, KEY_S, KEY_D, KEY_C]:
		key(code)
	inspect(model, 170)
	await shot("flanker-alt")
	click(room._slot(room.choices.find("Falcon")).get_center())
	check(room.view == 0 and room.effects.trim.airframe == "Falcon", "Leave loadout on the F-16")
	click(game.hangar._slot(game.hangar.choices.find("Flanker")).get_center())
	inspect(room.effects.get_parent(), 170)
	key(KEY_ESCAPE)
	inspect(game.jet, 170)
	check(fleet.remember_paint("Flanker", 1), "Repaint after fitting equipment")
	room.free()
	fleet.restore(game)
	key(KEY_TAB)
	click(game.hangar._slot(game.hangar.choices.find("Flanker")).get_center())
	inspect(game.hangar.effects.get_parent(), 170)
	check(fleet.artwork == 33 and fleet.tomcat_artwork == 6, "Other aircraft unchanged")
	key(KEY_5)
	key(KEY_0)
	key(KEY_ESCAPE)
	inspect(game.jet, 0)
	var saved = JSON.parse_string(FileAccess.get_file_as_string(fleet.path))
	check(not saved.has("flanker_artwork") and saved.artwork == 33 and saved.tomcat_artwork == 6, "Clear only Su-35")
	for invalid in [3, 12, 48, 192, 256, -1, "1"]:
		saved.flanker_artwork = invalid
		var file := FileAccess.open(fleet.path, FileAccess.WRITE)
		file.store_string(JSON.stringify(saved))
		file.close()
		fleet.restore(game)
		check(fleet.flanker_artwork == 0 and fleet.artwork == 33 and fleet.tomcat_artwork == 6,
			"Invalid or overlapping pairs leave other aircraft intact")
	DirAccess.remove_absolute(fleet.path)
	quit(1 if failed else 0)
