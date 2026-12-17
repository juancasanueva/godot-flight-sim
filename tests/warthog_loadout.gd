extends "res://tests/barak_loadout.gd"
## Keep the selector and profile checks runnable without either local GLB.

const Pack := preload("res://flight/airframe/us_pack.gd")
const Warthog := preload("res://flight/airframe/warthog_stores.gd")
const STORES := ["WarthogSidewinders", "WarthogMavericks", "WarthogGBUs"]
const CODES := ["AIM9X", "AGM65", "GBU24"]


func inspect_warthog(jet: Node3D, mask: int) -> void:
	for i in STORES.size():
		check(jet.get_node(STORES[i]).visible == bool(mask & (1 << i)),
			"%s: mask %d" % [STORES[i], mask])


func inspect_pack(jet: Node3D) -> void:
	Warthog.fit(jet)
	if not Pack.available():
		check(jet.get_child_count() == 1, "The bare aircraft keeps only its own pylons")
		return
	Warthog.fit(jet)
	check(jet.get_child_count() == 4, "One pair per station, even after repeat fitting")
	var last_x := INF
	for i in STORES.size():
		var pair := jet.get_node_or_null(STORES[i])
		check(pair != null and pair.get_child_count() == 2, "Fit both %s" % STORES[i])
		if not pair or pair.get_child_count() != 2:
			continue
		var item := Pack.item(CODES[i])
		var left := pair.get_child(0) as MeshInstance3D
		var right := pair.get_child(1) as MeshInstance3D
		check(left.mesh == item.mesh and right.mesh == item.mesh, "Use US pack %s" % CODES[i])
		check(left.position == right.position * Vector3(-1, 1, 1), "Mirror both mounts")
		check(right.position.x > 0 and right.position.x < last_x, "Order pairs outboard to inboard")
		last_x = right.position.x
		item.free()


func test() -> void:
	game = Profile.new()
	var fleet := Fleet.new()
	fleet.path = "user://warthog-test-%d.json" % Time.get_ticks_usec()
	var preview := model("WarthogBody", STORES)
	var flight := model("WarthogBody", [])
	check(fleet.remember_artwork(0, 0, 0, {"Barak": 7}), "Save a pre-Warthog profile")
	fleet.restore(game)
	var selection := fleet.loadout()
	selection.preview(flight)
	check(not selection.available, "No loadout tab without artwork")
	inspect_pack(flight)
	if not Pack.available():
		flight.free()
		flight = model("WarthogBody", STORES)
	selection.preview(preview)
	check(selection.available and selection.kit.name == "Warthog", "A-10 has a loadout")
	if selection.available:
		check(selection.kit.shortcuts == [KEY_Q, KEY_W, KEY_E, KEY_0], "Three pairs and Clean")
		var face := FontVariation.new()
		face.base_font = ThemeDB.fallback_font
		face.variation_embolden = .86
		for i in selection.kit.labels.size():
			var label_width := face.get_string_size(selection.kit.labels[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
			check(selection.slot(Vector2(1280,720), i).size.x >= 43 + label_width + 6,
				"Fit the full %s label beside its shortcut" % selection.kit.labels[i])
		check(selection.selected == 7, "All three pairs start fitted")
		inspect_warthog(preview, 7)
		for step in [[0, 6], [1, 4], [0, 5], [2, 1], [1, 3], [2, 7], [3, 0], [1, 2]]:
			var mask: int = step[1]
			selection.toggle(step[0], preview)
			inspect_warthog(preview, mask)
			selection.apply(flight)
			inspect_warthog(flight, mask)
			check(fleet.remember_artwork(0, 0, 0, selection.masks), "Save A-10 mask %d" % mask)
			fleet.restore(game)
			var expected := {"Barak": 7}
			if mask != 7:
				expected.Warthog = mask
			check(fleet.us_artwork == expected, "Persist Clean but omit the full default")
			selection = fleet.loadout()
			selection.preview(preview)
			check(selection.selected == mask, "Restore A-10 mask %d" % mask)
			inspect_warthog(preview, mask)
	DirAccess.remove_absolute(fleet.path)
	for node in [preview, flight, game, screen]:
		node.free()
	print("Warthog loadout (", "US pack" if Pack.available() else "stand-in", "): ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
