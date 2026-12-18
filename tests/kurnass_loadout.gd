extends "res://tests/barak_loadout.gd"
## Check the native kit without the GLB and exercise the hangar when installed.

const STORES := ["KurnassGBU15", "KurnassGBU24", "KurnassWalleye", "KurnassOuterWalleye"]


func check_stores(jet: Node3D, mask: int) -> void:
	for i in STORES.size():
		check(jet.has_node(STORES[i]) and jet.get_node(STORES[i]).visible == bool(mask & (1 << i)),
			"%s: mask %d" % [STORES[i], mask])
	check(jet.has_node("KurnassOuterPylons") and jet.get_node("KurnassOuterPylons").visible,
		"Outer pylons stay fitted even when empty")


func check_profile() -> void:
	var profile := Profile.new()
	var fleet := Fleet.new()
	fleet.path = "user://kurnass-test-%d.json" % Time.get_ticks_usec()
	var preview := model("KurnassBody", STORES + ["KurnassOuterPylons"])
	var flight := model("KurnassBody", STORES + ["KurnassOuterPylons"])
	check(fleet.remember_artwork(0, 0, 0, {"Flagon": 0, "Barak": 7}), "Save a pre-Kurnass profile")
	fleet.restore(profile)
	var selection := fleet.loadout()
	selection.preview(preview)
	check(selection.available and selection.kit.name == "Kurnass", "F-4E has a native kit")
	if selection.available:
		check(selection.kit.shortcuts == [KEY_Q, KEY_W, KEY_E, KEY_R, KEY_0], "F-4E shortcuts")
		check_stores(preview, 1)
		# Change the inner pair without displacing the outer pair, then clear both.
		for step in [[1, 2], [3, 10], [2, 12], [0, 9], [0, 8], [4, 0], [0, 1]]:
			var mask: int = step[1]
			selection.toggle(step[0], preview)
			check_stores(preview, mask)
			selection.apply(flight)
			check_stores(flight, mask)
			check(fleet.remember_artwork(0, 0, 0, selection.masks), "Save F-4E mask %d" % mask)
			fleet.restore(profile)
			var expected := {"Flagon": 0, "Barak": 7}
			if mask != 1:
				expected.Kurnass = mask
			check(fleet.us_artwork == expected, "Persist Clean, omit default and preserve other kits")
			selection = fleet.loadout()
			selection.preview(preview)
			check_stores(preview, mask)
		for invalid in [3, 5, 6, 15, 16, -1, 1.5, "0"]:
			var file := FileAccess.open(fleet.path, FileAccess.WRITE)
			file.store_string(JSON.stringify({"us_artwork": {"Kurnass": invalid}}))
			file.close()
			fleet.restore(profile)
			check(not fleet.us_artwork.has("Kurnass"), "Reject invalid F-4E mask %s" % invalid)
			fleet.loadout().preview(preview)
			check_stores(preview, 1)
	DirAccess.remove_absolute(fleet.path)
	for node in [preview, flight, profile]:
		node.free()


func click(point: Vector2) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = true
	event.position = point
	game._unhandled_input(event)


func check_hangar() -> void:
	screen.size = Vector2i(1600, 900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://kurnass-hangar-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	click(room._slot(room.choices.find("Kurnass")).get_center())
	key(KEY_5)
	check(room.view == room.loadout.VIEW, "Open F-4E loadout")
	if room.view != room.loadout.VIEW:
		return
	var preview: Node3D = room.effects.get_parent()
	room.advance(1.0)
	check_stores(preview, 1)
	await shot("kurnass-gbu15")
	key(KEY_W)
	check_stores(preview, 2)
	await shot("kurnass-gbu24")
	click(room.loadout.slot(room.size, 3).get_center())
	check_stores(preview, 10)
	await shot("kurnass-mixed")
	key(KEY_E)
	check_stores(preview, 12)
	await shot("kurnass-walleye")
	key(KEY_ESCAPE)
	check_stores(game.jet, 12)
	key(KEY_TAB)
	key(KEY_5)
	key(KEY_0)
	check_stores(room.effects.get_parent(), 0)
	check_stores(game.jet, 12)
	await shot("kurnass-clean")
	key(KEY_ESCAPE)
	check_stores(game.jet, 0)
	DirAccess.remove_absolute(game.fleet.path)


func test() -> void:
	check_profile()
	var installed := "Kurnass" in Fleet.Aircraft.available()
	check(installed or OS.get_environment("BAY_REQUIRE_KURNASS") != "1", "Install the local F-4E")
	if not failed and installed:
		await check_hangar()
	screen.free()
	print("Kurnass loadout: ", "FAILED" if failed else "OK", "" if installed else " (synthetic only)")
	quit(1 if failed else 0)
