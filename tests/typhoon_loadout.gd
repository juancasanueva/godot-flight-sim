extends "res://tests/barak_loadout.gd"
## Exercise every station without requiring an imported Typhoon.

const Stores := preload("res://flight/airframe/typhoon_stores.gd")
const STUB := [0, 1, 2]
const OUTER := [0, 1, 3, 5, 7]
const MID := [0, 5, 7, 8]
const INNER := [0, 3, 5, 7, 8]
const BELLY := [0, 3]
const OPTIONS := [STUB, OUTER, MID, INNER, BELLY, BELLY, [0, 5, 10],
	BELLY, BELLY, INNER, MID, OUTER, STUB]
const DEFAULT := [1, 3, 5, 7, 3, 3, 10, 3, 3, 7, 5, 3, 1]
const KEYS := [KEY_C, KEY_Q, KEY_W, KEY_E, KEY_A, KEY_S, KEY_D, KEY_Z, KEY_X, KEY_H, KEY_M]


func aircraft() -> Node3D:
	var jet := model("TyphoonBody", [])
	Stores.fit(jet)
	Stores.fit(jet)
	var collection := ResourceLoader.exists(Stores.Warthog.COLLECTION)
	var pack := ResourceLoader.exists(Stores.Pack.PATH)
	var pod := ResourceLoader.exists(Stores.Block52.POD_SCENE)
	var installed := [true, collection, pack, pack, false, collection, false, collection, pack, false, pod]
	if not (pack or collection or pod):
		check(jet.get_child_count() == 1, "No loadout without artwork")
		for part in Stores.KIT.parts:
			var pylon := Node3D.new()
			pylon.name = part
			jet.add_child(pylon)
	# Supply doubles only for artwork not installed in this checkout.
	for i in OPTIONS.size():
		var root_node := jet.get_node("TyphoonPylon%d" % (i + 1))
		var fitted := []
		for item in root_node.get_children():
			var code: int = item.get_meta("store_code")
			fitted.append(code)
			if code == Stores.AIM120 and i in [1, 11]:
				var bounds: AABB = item.transform * item.get_aabb()
				check(absf(bounds.end.z - 1.224) < .001,
					"AIM-120 tail is flush with the rear of pylon %d" % (i + 1))
			if code == Stores.AIM120 and i in [4, 5, 7, 8]:
				var pose: Transform3D = root_node.transform * item.transform
				var centre: Vector3 = pose * item.get_aabb().get_center()
				var axis := pose.basis.x.normalized()
				var braces := [Vector3(.9264, -.3900, -1.4428), Vector3(.9518, -.3715, -.6976)]
				if i in [5, 7]:
					braces = [Vector3(1.0295, -.2249, 3.561), Vector3(1.0217, -.1828, 4.306)]
				for brace: Vector3 in braces:
					if i < 6:
						brace.x = -brace.x
					check((brace - centre).cross(axis).length() < .001,
						"AIM-120 passes through both brace centres on station %d" % (i + 1))
			if code == Stores.GBU24 and i in [3, 9]:
				# Only the two suspension lugs rise into the narrow rail.
				var front := INF
				var rear := -INF
				for point: Vector3 in item.transform * item.mesh.get_faces():
					if absf(point.x) < .04 and point.y > .019:
						front = minf(front, point.z)
						rear = maxf(rear, point.z)
				var pylon_midpoint := (-1.713 + 1.296) * .5
				check(rear - front > .77 and absf((front + rear) * .5 - pylon_midpoint) < .002,
					"GBU-24 lugs straddle the centre of pylon %d" % (i + 1))
			elif code in [Stores.GBU12, Stores.GBU24]:
				var centre: Vector3 = item.transform * item.get_aabb().get_center()
				var expected_z := -.45
				if i in [3, 9]:
					expected_z = -.91
				elif i == 6:
					expected_z = .19
				check(absf(centre.z - expected_z) < .005,
					"%s sits forward on station %d" % [item.name, i + 1])
		check(fitted == OPTIONS[i].filter(func(code): return code and installed[code]),
			"Only compatible, installed stores on pylon %d" % (i + 1))
		for code in OPTIONS[i]:
			if not installed[code]:
				var item := Node3D.new()
				item.set_meta("store_code", code)
				root_node.add_child(item)
	return jet


func verify(selection, jet: Node3D, expected: Array) -> void:
	for i in OPTIONS.size():
		var pylon := jet.get_node("TyphoonPylon%d" % (i + 1))
		check((selection.selected >> (4 * i)) & 15 == expected[i], "Mask for station %d" % (i + 1))
		check(pylon.visible == (expected[i] != 0), "Empty hides just that station")
		for item in pylon.get_children():
			check(item.visible == (item.get_meta("store_code") == expected[i]), "One matching store")


func test() -> void:
	game = Profile.new()
	var fleet := Fleet.new()
	fleet.path = "user://typhoon-test-%d.json" % Time.get_ticks_usec()
	var preview := aircraft()
	var flight := aircraft()
	var selection := fleet.loadout()
	selection.preview(preview)
	check(selection.available and selection.kit.name == "Typhoon", "Independent Typhoon editor")
	if selection.available:
		check(not selection.masks.has("Typhoon"), "Viewing the default does not save it")
		var expected := DEFAULT.duplicate()
		verify(selection, preview, expected)
		selection.toggle(selection.kit.shortcuts.find(KEY_BRACKETRIGHT), preview)
		check(selection.station == 12, "Right wraps to the pilot's right stub")
		selection.toggle(selection.kit.shortcuts.find(KEY_BRACKETLEFT), preview)
		check(selection.station == 0, "Left wraps to the pilot's left stub")
		for i in OPTIONS.size():
			selection.toggle(selection.kit.shortcuts.size() + i, preview)
			check(selection.station == i, "Select a single station")
			var cells := []
			for index in selection.kit.slot_count:
				var rect := selection.slot(Vector2(800, 600), index)
				if not rect.has_area():
					continue
				check(rect.position.x >= 0 and rect.end.x <= 800, "Station controls fit narrow screens")
				for other in cells:
					check(not rect.intersects(other), "Separate click targets")
				cells.append(rect)
			check(cells.size() == OPTIONS[i].size() + 17, "Only show compatible options")
			for code in KEYS.size():
				selection.toggle(selection.kit.shortcuts.find(KEYS[code]), preview)
				if code in OPTIONS[i]:
					expected[i] = code
				verify(selection, preview, expected)
				selection.apply(flight)
				verify(selection, flight, expected)
		selection.masks.Gripen = 2
		selection.masks.Warthog = 9
		for action in [-1, KEY_0, KEY_R]:
			if action != -1:
				selection.toggle(selection.kit.shortcuts.find(action), preview)
				expected = DEFAULT.duplicate()
				if action == KEY_0:
					expected.fill(0)
			check(fleet.remember_artwork(0, 0, 0, selection.masks), "Save Typhoon stations")
			fleet.restore(game)
			selection = fleet.loadout()
			selection.preview(flight)
			verify(selection, flight, expected)
			check(selection.masks.Gripen == 2 and selection.masks.Warthog == 9, "Keep other masks")
		var last := preview.get_node("TyphoonPylon13")
		for item in last.get_children():
			if item.get_meta("store_code") == Stores.AIM9:
				item.free()
		selection.preview(preview)
		check(selection.kit.options[12] == [0, Stores.AIM9X] and selection.selected >> 48 == Stores.AIM9,
			"Missing AIM-9 keeps its saved choice and leaves AIM-9X available")
		for name in ["Gripen", "Warthog"]:
			var parts := Fleet.Loadout.Gripen.KIT.parts if name == "Gripen" else Fleet.Warthog.KIT.parts
			var other := model(name + "Body", parts)
			selection.preview(preview)
			selection.toggle(selection.kit.shortcuts.size() + 12, preview)
			selection.preview(other)
			check(selection.station == 0, "Do not carry station 13 into " + name)
			other.free()
		for invalid in [null, 3, 9 << 12, 15 << 48, -1, 1 << 52, 1.5, "1"]:
			var file := FileAccess.open(fleet.path, FileAccess.WRITE)
			file.store_string(JSON.stringify({"us_artwork": {"Typhoon": invalid}}))
			file.close()
			fleet.restore(game)
			check(not fleet.us_artwork.has("Typhoon"), "Reject corrupt or incompatible mask")
	for node in [preview, flight, game, screen]:
		node.free()
	print("Typhoon loadout: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
