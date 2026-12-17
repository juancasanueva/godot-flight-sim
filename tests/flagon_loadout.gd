extends "res://tests/barak_loadout.gd"
## Exercise the same native-store path without either local airframe installed.

const STORES := ["FlagonMissiles", "FlagonGunPods"]


func inspect_flagon(jet: Node3D, mask: int) -> void:
	for i in STORES.size():
		check(jet.get_node(STORES[i]).visible == bool(mask & (1 << i)),
			"%s: mask %d" % [STORES[i], mask])


func test() -> void:
	game = Profile.new()
	var fleet := Fleet.new()
	fleet.path = "user://flagon-test-%d.json" % Time.get_ticks_usec()
	var barak := model("BarakBody", PARTS)
	var preview := model("FlagonBody", STORES)
	var flight := model("FlagonBody", STORES)
	check(fleet.remember_artwork(0, 0, 0, {"Barak": 7}), "Save a pre-Flagon profile")
	fleet.restore(game)
	var selection := fleet.loadout()
	selection.preview(preview)
	check(selection.available and selection.kit.name == "Flagon", "Su-15TM has a native loadout")
	if selection.available:
		check(selection.kit.shortcuts == [KEY_Q, KEY_W, KEY_0], "Missiles, gun pods and Clean")
		var face := FontVariation.new()
		face.base_font = ThemeDB.fallback_font
		face.variation_embolden = .86
		for i in selection.kit.labels.size():
			var label_width := face.get_string_size(selection.kit.labels[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
			check(selection.slot(Vector2(1280,720), i).size.x >= 43 + label_width + 6,
				"Fit the full %s label beside its shortcut" % selection.kit.labels[i])
		check(selection.selected == 3, "Both pairs start fitted")
		inspect_flagon(preview, 3)
		# Toggle each pair independently, then clear both and re-equip.
		for step in [[0, 2], [0, 3], [1, 1], [1, 3], [2, 0], [0, 1]]:
			var mask: int = step[1]
			selection.toggle(step[0], preview)
			inspect_flagon(preview, mask)
			selection.apply(flight)
			inspect_flagon(flight, mask)
			check(fleet.remember_artwork(0, 0, 0, selection.masks), "Save Flagon mask %d" % mask)
			fleet.restore(game)
			var expected := {"Barak": 7}
			if mask != 3:
				expected.Flagon = mask
			check(fleet.us_artwork == expected, "Persist Clean but omit the full default")
			selection = fleet.loadout()
			selection.preview(barak)
			inspect(barak, 7)
			selection.preview(preview)
			check(selection.selected == mask, "Restore Flagon mask %d" % mask)
			inspect_flagon(preview, mask)
	DirAccess.remove_absolute(fleet.path)
	for node in [preview, flight, barak, game, screen]:
		node.free()
	print("Flagon loadout: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
