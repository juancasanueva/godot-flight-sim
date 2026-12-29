extends "res://tests/barak_loadout.gd"
## Ten stations of the Rafale M: its own weapons, the missiles of the Mirage and the bombs of the shared packs.

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Stores := preload("res://flight/airframe/rafale_stores.gd")
const KEYS := [KEY_C, KEY_Q, KEY_W, KEY_E, KEY_A, KEY_S, KEY_D, KEY_Z, KEY_X, KEY_H, KEY_M]
const TIP := [0, 1, 2]
const OUTER := [0, 1, 2, 5]
const INNER := [0, 4, 5, 6, 7, 8]
const AFT := [0, 2, 3]
const OPTIONS := [TIP, OUTER, INNER, AFT, [0, 6, 7, 8, 9], [0, 10], AFT, INNER, OUTER, TIP]
const DEFAULT := [2, 2, 4, 3, 6, 10, 3, 4, 2, 2]
const LENGTHS := [0, 2.78, 3.12, 3.67, 3.10, 3.38, 6.18, 5.10, 4.38, 4.69, 2.51]
const BEAMS := {2: "WingPylon", 4: "CentrePylon", 5: "ChinPylon", 7: "WingPylon"}


func verify(selection, jet: Node3D, expected: Array) -> void:
	for i in 10:
		var pylon := jet.get_node("RafalePylon%d" % (i + 1))
		check((selection.selected >> (4 * i)) & 15 == expected[i], "Mask of station %d" % i)
		check(pylon.visible == (expected[i] != 0), "Empty stations are hidden")
		var shown := pylon.get_children().filter(func(item): return item.visible)
		check(shown.map(func(item): return item.get_meta("store_code")) == ([expected[i]] if expected[i] else []), "One store of its choice on station %d" % i)


## Where the stores hang on the real airframe: on their rail or pylon, clear of the wheels and the runway.
func hung(jet: Node3D) -> void:
	var wheels := ["NoseWheel", "PortWheel", "StarboardWheel"].map(func(n): return jet.get_node(n).transform * (jet.get_node(n) as MeshInstance3D).get_aabb())
	for i in 10:
		var pylon := jet.get_node("RafalePylon%d" % (i + 1)) as Node3D
		var mate := jet.get_node("RafalePylon%d" % (10 - i)) as Node3D
		check(i in [4, 5] or (pylon.position * Vector3(-1, 1, 1)).is_equal_approx(mate.position), "The same place on both sides")
		for item: MeshInstance3D in pylon.get_children():
			var code: int = item.get_meta("store_code")
			var place := pylon.transform * item.transform
			var box: AABB = place * item.get_aabb()
			var what := "%s on station %d" % [Stores.KIT.labels[code], i]
			check(absf(box.size.z - LENGTHS[code]) < .08, "True to scale: %s %.2f" % [what, box.size.z])
			if i in [0, 9]:
				# Beside the launcher at the wing tip: the span over the missiles of the real aircraft.
				check(absf(absf(place.origin.x) - 5.45) < .02 and absf(place.origin.y) < .08, "Outboard of the launcher: %s %s" % [what, place.origin])
				check((place.basis.y * -signf(place.origin.x)).x > .99, "Its hooks towards the launcher: " + what)
			else:
				check(box.get_center().y < pylon.position.y - .05 and box.position.y > -1.6, "Below the pylon and above the runway: %s %s" % [what, box])
			check(wheels.all(func(wheel): return not wheel.intersects(box)), "Clear of the wheels: " + what)
			var beam := item.get_node_or_null(BEAMS.get(i, "None")) as MeshInstance3D
			check((beam != null) == (i in BEAMS and code != 6), "Its own pylon, but for the tank: " + what)
			if beam:
				var high: AABB = place * beam.transform * beam.get_aabb()
				check(absf(high.end.y - {2: .09, 4: -.40, 5: -.45, 7: .09}[i]) < .02, "Which ends in the skin: %s %s" % [what, high])
				check(absf(high.position.y - pylon.position.y) < .02, "And carries the store: %s %s" % [what, high])
	var sides := {}
	for i in range(4, 10):
		for code in OPTIONS[i].slice(1):
			sides[[i, code]] = reach(jet, i, code)
	for i in range(4, 9):
		for next in range(i + 1, 10):
			for code in OPTIONS[i].slice(1):
				for other in OPTIONS[next].slice(1):
					var room := INF
					for slice: int in sides[[i, code]]:
						if sides[[next, other]].has(slice):
							room = minf(room, sides[[next, other]][slice].x - sides[[i, code]][slice].y)
					check(room > .04, "Room between %s on station %d and %s on station %d: %.3f" % [Stores.KIT.labels[code], i, Stores.KIT.labels[other], next, room])


## How far a store reaches to the left and to the right, for every 20 cm of its length.
func reach(jet: Node3D, station: int, code: int) -> Dictionary:
	var pylon := jet.get_node("RafalePylon%d" % (station + 1)) as Node3D
	var out := {}
	for item: MeshInstance3D in pylon.get_children():
		if item.get_meta("store_code") != code:
			continue
		var points: PackedVector3Array = (pylon.transform * item.transform) * item.mesh.get_faces()
		for i in range(0, points.size(), 3):
			var a := points[i]
			var b := points[i + 1]
			var c := points[i + 2]
			var low := minf(a.x, minf(b.x, c.x))
			var high := maxf(a.x, maxf(b.x, c.x))
			for slice in range(floori(minf(a.z, minf(b.z, c.z)) * 5), floori(maxf(a.z, maxf(b.z, c.z)) * 5) + 1):
				var known: Vector2 = out.get(slice, Vector2(INF, -INF))
				out[slice] = Vector2(minf(known.x, low), maxf(known.y, high))
	check(not out.is_empty(), "No store %d on station %d" % [code, station])
	return out


func test() -> void:
	game = Profile.new()
	var fleet := Fleet.new()
	fleet.path = "user://rafale-test-%d.json" % Time.get_ticks_usec()
	var preview: Node3D = Aircraft.create("Rafale")
	var flight: Node3D = Aircraft.create("Rafale")
	check(preview.has_node("RafaleBody") and preview.has_node("RafalePylon10"), "The jet comes with its stations")
	Stores.fit(preview) # A second time changes nothing.
	hung(preview)
	var selection := fleet.loadout()
	selection.preview(preview)
	check(selection.available and selection.kit.name == "Rafale", "It has a loadout editor")
	check(not selection.masks.has("Rafale"), "To look at it is not to choose")
	for i in selection.kit.slot_count:
		var rect: Rect2 = selection.slot(Vector2(800, 600), i)
		check(not rect.has_area() or (rect.position.x >= 0 and rect.end.x <= 800), "All buttons fit in a small window")
	var expected := DEFAULT.duplicate()
	verify(selection, preview, expected)
	for i in 10:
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
	# The A-10 has a pylon more than this jet.
	var hog: Node3D = Aircraft.create("Warthog")
	selection.preview(hog)
	selection.station = 10
	selection.preview(preview)
	check(selection.station < selection.kit.parts.size(), "From the last pylon of the A-10")
	selection.station = 0
	hog.free()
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
	for invalid in [null, 3, 3 << 4, 1 << 8, 4 << 12, 10 << 16, 2 << 20, -1, 1 << 40, 1.5, "1"]:
		var file := FileAccess.open(fleet.path, FileAccess.WRITE)
		file.store_string(JSON.stringify({"us_artwork": {"Rafale": invalid, "Gripen": 2}}))
		file.close()
		fleet.restore(game)
		check(not fleet.us_artwork.has("Rafale") and fleet.us_artwork.get("Gripen") == 2, "A spoilt choice is dropped, and only that: %s" % invalid)
	DirAccess.remove_absolute(fleet.path)
	for node in [preview, flight, other, game, screen]:
		node.free()
	print("Rafale loadout: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
