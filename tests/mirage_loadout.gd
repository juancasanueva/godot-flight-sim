extends "res://tests/barak_loadout.gd"
## Nine stations of the Mirage 2000: its own French weapons and the guided ones of the shared packs.

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Stores := preload("res://flight/airframe/mirage_stores.gd")
const KEYS := [KEY_C, KEY_Q, KEY_W, KEY_E, KEY_A, KEY_S, KEY_D, KEY_Z, KEY_X, KEY_H, KEY_M]
const OUTER := [0, 1, 2, 3, 5, 7]
const INNER := [0, 3, 4, 5, 6, 7, 8]
const FLANK := [0, 2, 3, 7]
const OPTIONS := [OUTER, INNER, FLANK, FLANK, [0, 3, 6, 7, 8], FLANK, FLANK + [10], INNER, OUTER]
const DEFAULT := [1, 3, 2, 2, 0, 2, 2, 3, 1]
const LENGTHS := [0, 2.78, 3.12, 2.28, 2.45, 3.38, 3.97, 2.82, 4.38, 0, 2.51]


func verify(selection, jet: Node3D, expected: Array) -> void:
	for i in 9:
		var pylon := jet.get_node("MiragePylon%d" % (i + 1))
		check((selection.selected >> (4 * i)) & 15 == expected[i], "Mask of station %d" % i)
		check(pylon.visible == (expected[i] != 0), "Empty stations are hidden")
		var shown := pylon.get_children().filter(func(item): return item.visible)
		check(shown.map(func(item): return item.get_meta("store_code")) == ([expected[i]] if expected[i] else []), "One store of its choice on station %d" % i)


## Where the stores hang on the real airframe: below their pylon, clear of the wheels and the runway.
func hung(jet: Node3D) -> void:
	var wheels := ["NoseWheel", "PortWheel", "StarboardWheel"].map(func(n): return jet.get_node(n).transform * (jet.get_node(n) as MeshInstance3D).get_aabb())
	for i in 9:
		var pylon := jet.get_node("MiragePylon%d" % (i + 1)) as Node3D
		var mate := jet.get_node("MiragePylon%d" % (9 - i)) as Node3D
		check((pylon.position * Vector3(-1, 1, 1)).is_equal_approx(mate.position), "The same place on both sides")
		for item: MeshInstance3D in pylon.get_children():
			var code: int = item.get_meta("store_code")
			var box: AABB = pylon.transform * item.transform * item.get_aabb()
			var what := "%s on station %d" % [Stores.KIT.labels[code], i]
			check(absf(box.size.z - LENGTHS[code]) < .06, "True to scale: %s %.2f" % [what, box.size.z])
			check(box.get_center().y < pylon.position.y - .05 and box.position.y > -1.6, "Below the pylon and above the runway: " + what)
			check(wheels.all(func(wheel): return not wheel.intersects(box)), "Clear of the wheels: " + what)
			check(item.get_node_or_null("CentrePylon") != null == (i == 4), "Only the centreline brings its own pylon: " + what)
			if i == 4:
				var beam: AABB = pylon.transform * item.transform * item.get_node("CentrePylon").transform * item.get_node("CentrePylon").get_aabb()
				check(beam.end.y > -.57 and beam.end.y < -.54 and absf(beam.get_center().x) < .01, "Which ends in the belly: %s" % beam)


func test() -> void:
	game = Profile.new()
	var fleet := Fleet.new()
	fleet.path = "user://mirage-test-%d.json" % Time.get_ticks_usec()
	var preview: Node3D = Aircraft.create("Mirage")
	var flight: Node3D = Aircraft.create("Mirage")
	check(preview.has_node("MirageBody") and preview.has_node("MiragePylon9"), "The jet comes with its stations")
	Stores.fit(preview) # A second time changes nothing.
	hung(preview)
	var selection := fleet.loadout()
	selection.preview(preview)
	check(selection.available and selection.kit.name == "Mirage", "It has a loadout editor")
	check(not selection.masks.has("Mirage"), "To look at it is not to choose")
	for i in selection.kit.slot_count:
		var rect: Rect2 = selection.slot(Vector2(800, 600), i)
		check(not rect.has_area() or (rect.position.x >= 0 and rect.end.x <= 800), "All buttons fit in a small window")
	var expected := DEFAULT.duplicate()
	verify(selection, preview, expected)
	for i in 9:
		selection.toggle(Stores.FIRST_PYLON + i, preview)
		check(selection.station == i, "A click selects the station")
		check(selection.kit.options[i] == OPTIONS[i], "What fits on station %d: %s" % [i, selection.kit.options[i]])
		for code in KEYS.size():
			var index: int = selection.kit.shortcuts.find(KEYS[code])
			check(selection.slot(Vector2(1600, 900), index).has_area() == (code in OPTIONS[i]), "Only what fits is offered")
			selection.toggle(index, preview)
			if code in OPTIONS[i]:
				expected[i] = code
			verify(selection, preview, expected)
			selection.apply(flight)
			verify(selection, flight, expected)
	# To look at this jet moves the chosen station of the others no more than the Gripen does.
	var others := {"Gripen": 5, "Warthog": 5}
	for other: String in others:
		var jet: Node3D = Aircraft.create(other)
		selection.preview(jet)
		selection.station = others[other]
		selection.preview(preview)
		check(selection.station == others[other], "Station of the %s: %d" % [other, selection.station])
		selection.preview(jet)
		check(selection.station == others[other], "Still the one of the %s: %d" % [other, selection.station])
		jet.free()
	selection.preview(preview)
	selection.masks.Gripen = 2
	selection.masks.Typhoon = 1
	for action in [-1, KEY_0, KEY_R]:
		if action != -1:
			selection.toggle(selection.kit.shortcuts.find(action), preview)
			expected = DEFAULT.duplicate()
			if action == KEY_0:
				expected.fill(0)
		check(fleet.remember_artwork(0, 0, 0, selection.masks), "Saved")
		fleet.restore(game)
		selection = fleet.loadout()
		selection.preview(flight)
		verify(selection, flight, expected)
		check(selection.masks.Gripen == 2 and selection.masks.Typhoon == 1, "Other jets keep their choice")
	selection.toggle(Stores.FIRST_PYLON + 8, flight)
	var other := model("GripenBody", Fleet.Loadout.Gripen.KIT.parts)
	selection.preview(other)
	check(selection.station == 0, "The station is not carried into a jet with fewer")
	for invalid in [null, 4, 1 << 4, 5 << 8, 9 << 32, -1, 1 << 36, 1.5, "1"]:
		var file := FileAccess.open(fleet.path, FileAccess.WRITE)
		file.store_string(JSON.stringify({"us_artwork": {"Mirage": invalid, "Gripen": 2}}))
		file.close()
		fleet.restore(game)
		check(not fleet.us_artwork.has("Mirage") and fleet.us_artwork.get("Gripen") == 2, "A spoilt choice is dropped, and only that: %s" % invalid)
	DirAccess.remove_absolute(fleet.path)
	for node in [preview, flight, other, game, screen]:
		node.free()
	print("Mirage loadout: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
