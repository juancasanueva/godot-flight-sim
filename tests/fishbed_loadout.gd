extends "res://tests/barak_loadout.gd"
## Five stations of the MiG-21bis with its own weapons. What a button means depends on the station.

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Stores := preload("res://flight/airframe/fishbed_stores.gd")
const KEYS := [KEY_C, KEY_Q, KEY_W, KEY_E, KEY_A, KEY_S, KEY_D, KEY_Z, KEY_X, KEY_H, KEY_M]
const OUTER := {1: "R-3S", 2: "R-60M", 3: "R-3R", 4: "R-13M", 5: "FAB-250", 6: "490 l tank", 7: "S-24", 9: "UB-16", 10: "R-60M ×2"}
const INNER := {1: "R-3S", 2: "R-60M", 3: "R-3R", 4: "R-13M", 5: "FAB-250", 7: "S-24", 8: "FAB-500", 9: "UB-16", 10: "UB-32"}
const CENTRE := {6: "490 l tank", 8: "800 l tank"}
const OPTIONS := [OUTER, INNER, CENTRE, INNER, OUTER]
const DEFAULT := [10, 3, 6, 3, 10]
## Length over all with its rail, and the span over its fins as they hang.
const SIZES := {"R-3S": Vector2(2.84, .39), "R-60M": Vector2(2.10, .28), "R-3R": Vector2(3.42, .38), "R-13M": Vector2(2.88, .45),
	"FAB-250": Vector2(1.91, .31), "490 l tank": Vector2(5.21, .43), "S-24": Vector2(2.33, .43), "UB-16": Vector2(1.88, .34),
	"R-60M ×2": Vector2(2.10, .49), "FAB-500": Vector2(2.42, .41), "UB-32": Vector2(2.08, .48), "800 l tank": Vector2(5.50, .60)}


func verify(selection, jet: Node3D, expected: Array) -> void:
	for i in 5:
		var pylon := jet.get_node("FishbedPylon%d" % (i + 1))
		check((selection.selected >> (4 * i)) & 15 == expected[i], "Mask of station %d" % i)
		check(pylon.visible == (expected[i] != 0), "Empty stations are hidden")
		var shown := pylon.get_children().filter(func(item): return item.visible)
		check(shown.map(func(item): return item.get_meta("store_code")) == ([expected[i]] if expected[i] else []), "One store of its choice on station %d" % i)


## Every triangle of a part where it is now, as a box around each.
func cells(part: MeshInstance3D, jet: Node3D) -> Dictionary:
	var place := part.transform
	var up := part.get_parent()
	while up != jet:
		place = (up as Node3D).transform * place
		up = up.get_parent()
	var points: PackedVector3Array = place * part.mesh.get_faces()
	var out := {}
	for i in range(0, points.size(), 3):
		var box := AABB(points[i], Vector3.ZERO).expand(points[i + 1]).expand(points[i + 2])
		for y in range(floori(box.position.y * 10), floori(box.end.y * 10) + 1):
			for z in range(floori(box.position.z * 10), floori(box.end.z * 10) + 1):
				var key := Vector2i(y, z)
				var known: Vector2 = out.get(key, Vector2(INF, -INF))
				out[key] = Vector2(minf(known.x, box.position.x), maxf(known.y, box.end.x))
	return out


## Room from left to right between two parts, slice by slice of 10 cm.
func room(a: Dictionary, b: Dictionary) -> float:
	var out := INF
	for key in a:
		if b.has(key):
			out = minf(out, maxf(a[key].x - b[key].y, b[key].x - a[key].y))
	return out


func hung(jet: Node3D) -> void:
	var near := {}
	for name in ["StarboardGear", "StarboardPiston", "StarboardCarrier", "StarboardWheel", "StarboardDoor", "StarboardRod", "StarboardRam",
			"NoseWheel", "NoseDoor", "NoseGear"]:
		near[name] = cells(jet.find_child(name, true, false), jet)
	var sides := {}
	for i in range(2, 5):
		var pylon := jet.get_node("FishbedPylon%d" % (i + 1)) as Node3D
		var mate := jet.get_node("FishbedPylon%d" % (5 - i)) as Node3D
		check((pylon.position * Vector3(-1, 1, 1)).is_equal_approx(mate.position), "The same place on both sides")
		check(pylon.get_child_count() == OPTIONS[i].size() and mate.get_child_count() == OPTIONS[i].size(), "All the stores of station %d" % i)
		for item: MeshInstance3D in pylon.get_children():
			var code: int = item.get_meta("store_code")
			var what: String = Stores.label_of(i, code)
			check(what == OPTIONS[i][code], "Station %d has %s for %s" % [i, what, OPTIONS[i][code]])
			var box: AABB = pylon.transform * item.transform * item.get_aabb()
			check(absf(box.size.z - SIZES[what].x) < .04 and absf(box.size.x - SIZES[what].y) < .02, "True to scale: %s %s" % [what, box.size])
			check(box.get_center().y < pylon.position.y and box.end.y < pylon.position.y + .13, "Below the foot of the pylon: %s %s" % [what, box])
			check(box.position.y > -1.68, "Clear of the ground with flat tyres: %s %.2f" % [what, box.position.y])
			var beam := item.get_child(0) as MeshInstance3D
			var high: AABB = pylon.transform * item.transform * beam.transform * beam.get_aabb()
			check(absf(high.position.y - pylon.position.y) < .02, "The pylon carries it: %s %s" % [what, high])
			check(high.end.y > {2: -.895, 3: -.395, 4: -.395}[i], "And ends in the skin: %s %s" % [what, high])
			var cell := cells(item, jet)
			for name in near:
				check(room(cell, near[name]) > .012, "%s on station %d and %s: %.3f" % [what, i, name, room(cell, near[name])])
			sides[[i, code]] = cell
	for i in range(2, 4):
		for code in OPTIONS[i]:
			for other in OPTIONS[i + 1]:
				var gap := room(sides[[i, code]], sides[[i + 1, other]])
				check(gap > .04, "Room between %s and %s: %.3f" % [OPTIONS[i][code], OPTIONS[i + 1][other], gap])
	# The second R-60M of each pair hangs outboard, and its stencils read the right way on both sides.
	for i in [0, 4]:
		for item: MeshInstance3D in jet.get_node("FishbedPylon%d" % (i + 1)).get_children():
			if item.get_meta("store_code") == 10:
				check(item.get_aabb().get_center().x * (i - 2) > .1 and item.basis.determinant() > 0, "Pair of station %d" % i)


func test() -> void:
	game = Profile.new()
	var fleet := Fleet.new()
	fleet.path = "user://fishbed-test-%d.json" % Time.get_ticks_usec()
	var preview: Node3D = Aircraft.create("Fishbed")
	var flight: Node3D = Aircraft.create("Fishbed")
	check(preview.has_node("FishbedBody") and preview.has_node("FishbedPylon5"), "The jet comes with its stations")
	check(not preview.has_node("FishbedTank") and not preview.has_node("FishbedPylon") and not preview.has_node("FishbedCenterPylon"),
		"Nothing is left lying at the origin")
	Stores.fit(preview) # A second time changes nothing.
	hung(preview)
	var selection := fleet.loadout()
	selection.preview(preview)
	check(selection.available and selection.kit.name == "Fishbed", "It has a loadout editor")
	check(not selection.masks.has("Fishbed"), "To look at it is not to choose")
	for station in 5:
		selection.toggle(Stores.FIRST_PYLON + station, preview)
		for i in selection.kit.slot_count:
			var rect: Rect2 = selection.slot(Vector2(800, 600), i)
			check(not rect.has_area() or (rect.position.x >= 0 and rect.end.x <= 800), "All buttons fit in a small window")
	var expected := DEFAULT.duplicate()
	verify(selection, preview, expected)
	for i in 5:
		selection.toggle(Stores.FIRST_PYLON + i, preview)
		check(selection.station == i, "A click selects the station")
		var offered: Array = selection.kit.options[i].duplicate()
		offered.sort()
		check(offered == [0] + OPTIONS[i].keys(), "What fits on station %d: %s" % [i, offered])
		for code in KEYS.size():
			var index: int = selection.kit.shortcuts.find(KEYS[code])
			check(selection.slot(Vector2(1600, 900), index).has_area() == (code == 0 or code in OPTIONS[i]), "Only what fits is offered")
			selection.toggle(index, preview)
			if code == 0 or code in OPTIONS[i]:
				expected[i] = code
			verify(selection, preview, expected)
			selection.apply(flight)
			verify(selection, flight, expected)
	# The names of the other jets do not depend on the station.
	for other: String in ["Gripen", "Rafale", "Warthog"]:
		var jet: Node3D = Aircraft.create(other)
		selection.preview(jet)
		check(not selection.kit.has("names"), other + " keeps its labels")
		jet.free()
	selection.preview(preview)
	selection.masks.Gripen = 2
	selection.masks.Rafale = 1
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
		check(selection.masks.Gripen == 2 and selection.masks.Rafale == 1, "Other jets keep their choice")
	# A jet with more stations hands over one that this jet does not have.
	var rafale := model("RafaleBody", Fleet.Loadout.Rafale.KIT.parts)
	selection.preview(rafale)
	selection.station = 8
	selection.preview(preview)
	check(selection.station < 5, "Station within the five")
	for invalid in [null, 8, 6 << 4, 1 << 8, 10 << 8, 6 << 12, 8 << 16, -1, 1 << 20, 1.5, "1"]:
		var file := FileAccess.open(fleet.path, FileAccess.WRITE)
		file.store_string(JSON.stringify({"us_artwork": {"Fishbed": invalid, "Gripen": 2}}))
		file.close()
		fleet.restore(game)
		check(not fleet.us_artwork.has("Fishbed") and fleet.us_artwork.get("Gripen") == 2, "A spoilt choice is dropped, and only that: %s" % invalid)
	DirAccess.remove_absolute(fleet.path)
	for node in [preview, flight, rafale, game, screen]:
		node.free()
	print("Fishbed loadout: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
