extends "res://tests/barak_loadout.gd"
## Test the station editor independently of the optional airframe.

const Stores := preload("res://flight/airframe/gripen_stores.gd")
const KEYS := [KEY_C, KEY_Q, KEY_W, KEY_E, KEY_A, KEY_S, KEY_D, KEY_Z, KEY_X, KEY_H, KEY_M]
const TIPS := [0, 1, 2]
const OUTER := [0, 1, 2, 3, 4, 5, 6, 7]
const INNER := OUTER + [8, 9]
const OPTIONS := [TIPS, OUTER, INNER, [0, 5, 6, 7, 8], [0, 10], INNER, OUTER, TIPS]
const SPAN := [-4.35, -2.956, -2.006, 0, .82, 2.006, 2.956, 4.35]
const LENGTHS := [0, 2.91, 2.98, 3.68, 2.45, 3.38, 3.97, 2.82, 4.38, 4.10, 2.51]
const DEFAULT := [2, 3, 5, 0, 10, 5, 3, 2]
const SIZE := Vector2(1600, 900)


func inspect_stores(selection, jet: Node3D, expected: Array) -> void:
	for i in 8:
		var pylon := jet.get_node("GripenPylon%d" % (i + 1))
		check((selection.selected >> (4 * i)) & 15 == expected[i], "Mask for station %d" % i)
		check(pylon.visible == (expected[i] != 0), "Hide empty stations")
		var count := 0
		for item in pylon.get_children():
			if not item.visible:
				continue
			count += 1
			check(item.get_meta("store_code") == expected[i], "Selected artwork")
			if item is MeshInstance3D:
				var bounds: AABB = pylon.transform * item.transform * item.get_aabb()
				check(absf(bounds.get_center().x - SPAN[i]) < .02, "Store centred on station %d" % i)
				check(absf(bounds.size.z - LENGTHS[expected[i]]) < .03, "Correct store and aircraft scale")
				check(bounds.get_center().y < -.15, "Store below the airframe centre")
		check(count == (0 if expected[i] == 0 else 1), "One store per occupied station")


func aircraft() -> Node3D:
	var jet := model("GripenBody", [])
	Stores.fit(jet)
	Stores.fit(jet)
	# Supply doubles only for artwork not installed in this checkout.
	var collection := ResourceLoader.exists(Stores.Warthog.COLLECTION)
	var pack := ResourceLoader.exists(Stores.Pack.PATH)
	var pod := ResourceLoader.exists(Stores.Block52.POD_SCENE)
	var installed := [true, collection, pack, pack, pack, collection, collection, collection, pack, pack, pod]
	if not (pack or collection or pod):
		check(jet.get_child_count() == 1, "No loadout without artwork")
		for part in Stores.KIT.parts:
			var root := Node3D.new()
			root.name = part
			jet.add_child(root)
	if jet.get_child_count() != 9:
		check(false, "Fit exactly eight stations")
		return jet
	for i in 8:
		var pylon := jet.get_node("GripenPylon%d" % (i + 1))
		for code in OPTIONS[i]:
			if not installed[code]:
				var item := Node3D.new()
				item.set_meta("store_code", code)
				pylon.add_child(item)
		check(pylon.get_child_count() == OPTIONS[i].size() - 1, "Compatible artwork only")
	return jet


func test() -> void:
	game = Profile.new()
	var fleet := Fleet.new()
	fleet.path = "user://gripen-test-%d.json" % Time.get_ticks_usec()
	var preview := aircraft()
	var flight := aircraft()
	var selection := fleet.loadout()
	selection.preview(preview)
	check(selection.available and selection.kit.name == "Gripen", "Independent Gripen editor")
	if selection.available:
		check(not selection.masks.has("Gripen"), "Preview alone does not add a saved selection")
		for i in selection.kit.slot_count:
			var rect: Rect2 = selection.slot(Vector2(800, 600), i)
			check(not rect.has_area() or (rect.position.x >= 0 and rect.end.x <= 800),
				"Gripen buttons accessible at 800 px")
		var expected := DEFAULT.duplicate()
		inspect_stores(selection, preview, expected)
		selection.toggle(selection.kit.shortcuts.find(KEY_BRACKETRIGHT), preview)
		check(selection.station == 7, "Step right wraps to the pilot's right tip")
		selection.toggle(selection.kit.shortcuts.find(KEY_BRACKETLEFT), preview)
		check(selection.station == 0, "Step left wraps to the pilot's left tip")
		for i in 8:
			selection.toggle(selection.kit.shortcuts.size() + i, preview)
			check(selection.station == i, "Select a single station")
			for code in KEYS.size():
				var index: int = selection.kit.shortcuts.find(KEYS[code])
				var allowed: bool = code in OPTIONS[i]
				check(selection.slot(SIZE, index).has_area() == allowed, "Show only compatible stores")
				selection.toggle(index, preview)
				if allowed:
					expected[i] = code
				inspect_stores(selection, preview, expected)
				selection.apply(flight)
				inspect_stores(selection, flight, expected)
		selection.masks.Warthog = 9
		selection.masks.Falcon = 2
		for action in [-1, KEY_0, KEY_R]:
			if action != -1:
				selection.toggle(selection.kit.shortcuts.find(action), preview)
				expected = DEFAULT.duplicate()
				if action == KEY_0:
					expected.fill(0)
			check(fleet.remember_artwork(33, 0, 0, selection.masks), "Save selection")
			fleet.restore(game)
			selection = fleet.loadout()
			selection.preview(flight)
			inspect_stores(selection, flight, expected)
			check(selection.masks.Warthog == 9 and selection.masks.Falcon == 2 and fleet.artwork == 33,
				"Legacy aircraft masks preserved")
		var warthog := model("WarthogBody", Fleet.Warthog.KIT.parts)
		selection.toggle(Stores.CLEAN, flight)
		selection.toggle(Stores.FIRST_PYLON + 2, flight)
		selection.toggle(Stores.AGM88, flight)
		selection.preview(warthog)
		selection.toggle(Fleet.Warthog.CLEAN, warthog)
		selection.toggle(Fleet.Warthog.MAVERICK, warthog)
		selection.preview(flight)
		selection.toggle(Stores.EMPTY, flight)
		check(selection.selected == 0 and selection.masks.WarthogStations == 128,
			"Keep station three when switching Gripen and Warthog")
		warthog.free()
		for invalid in [null, 3, 9 << 12, 8 << 16, -1, 1 << 32, 1.5, "1"]:
			var file := FileAccess.open(fleet.path, FileAccess.WRITE)
			file.store_string(JSON.stringify({"us_artwork": {"Gripen": invalid}}))
			file.close()
			fleet.restore(game)
			selection = fleet.loadout()
			selection.preview(flight)
			inspect_stores(selection, flight, DEFAULT)
	for node in [preview, flight, game, screen]:
		node.free()
	print("Gripen loadout: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
