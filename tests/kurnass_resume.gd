extends "res://tests/controls.gd"

func inspect(jet: Node3D, enabled: Array) -> void:
	for part in ["GBU15", "GBU24", "Walleye", "OuterWalleye", "OuterPylons"]:
		var mesh = jet.get_node("Kurnass" + part)
		check(mesh.visible == (part in enabled or part == "OuterPylons"), "Visibility of " + part)
		var bounds: AABB = mesh.get_aabb()
		var station := 3.4 if part.begins_with("Outer") else 2.0
		check(bounds.position.x < -station and bounds.end.x > station, "Two sides of " + part)

func test() -> void:
	screen.size = Vector2i(800, 540)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	var path := "user://kurnass-resume-%d.json" % Time.get_ticks_usec()
	game.fleet.path = path
	game.settings.path = path + ".settings"
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string('{"Falcon":1,"artwork":33,"us_artwork":{"Falcon52":0, "Flagon":0,"Barak":7,"Kurnass":11}}')
	file.close()
	var before := FileAccess.get_sha256(path)
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_SPACE)
	var position: Vector3 = game.plane.position
	key(KEY_TAB)
	var room = game.hangar
	var installed := ResourceLoader.exists("res://models/local/kurnass.glb")
	check(room.choices.count("Kurnass") == int(installed), "Offer only available model")
	if installed:
		for i in room.choices.size() - room.choices.find("Kurnass"):
			key(KEY_LEFT)
		check(room.effects.trim.airframe == "Kurnass", "Select the F-4E by keyboard")
		key(KEY_5)
		var parked: Node3D = room.effects.get_parent()
		inspect(parked, ["GBU15"])
		check(room.effects.trim.gear.get_child_count() == 3, "All three gear legs")
		for leg in room.effects.trim.gear.get_children():
			check(leg.wheel.is_visible_in_tree() and leg.door.is_visible_in_tree(), "Deployed " + leg.name)
		for index in 5:
			var slot: Rect2 = room.loadout.slot(room.size, index)
			check(slot.position.x >= 0 and slot.end.x <= room.size.x, "Buttons accessible at 800 px")
		key(KEY_R)
		inspect(parked, ["GBU15", "OuterWalleye"])
		key(KEY_E)
		inspect(parked, ["Walleye", "OuterWalleye"])
		key(KEY_0)
		inspect(parked, [])
		key(KEY_R)
		inspect(parked, ["OuterWalleye"])
		click(room.loadout.slot(room.size, 1).get_center())
		inspect(parked, ["GBU24", "OuterWalleye"])
		check(FileAccess.get_sha256(path) == before, "Preview and invalid station fallback leave profile unchanged")
		key(KEY_ENTER)
		check(game.state == game.FLYING and game.plane.position == position, "Resume on F-4E")
		game._physics_process(.1)
		check(game.plane.position != position, "F-4E moves")
		check(game.jet.get_node("KurnassClosed").visible and not game.effects.trim.gear.visible, "Gear up")
		inspect(game.jet, ["GBU24", "OuterWalleye"])
		game.fleet.restore(game)
		check(game.fleet.us_artwork == {"Kurnass":10, "Falcon52":0, "Flagon":0, "Barak":7} and game.fleet.artwork == 33, "Persist mixed stores without disturbing legacy choices")
		before = FileAccess.get_sha256(path)
		key(KEY_TAB)
		for i in room.choices.size() - room.choices.find("Kurnass"):
			key(KEY_RIGHT)
	else:
		key(KEY_LEFT)
		key(KEY_RIGHT)
	key(KEY_ENTER)
	check(game.effects.trim.airframe == "Falcon" and game.effects.livery == 1, "Restore Falcon")
	check(FileAccess.get_sha256(path) == before, "Switching leaves fleet file unchanged")
	DirAccess.remove_absolute(path)
	print("Midflight Kurnass ", installed, ": ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
