extends "res://tests/barak_loadout.gd"
## Exercise the same station editor with or without the optional collection.

const Warthog := preload("res://flight/airframe/warthog_stores.gd")
const COLLECTION := "res://models/local/warthog_collection.glb"
const MATERIALS := ["Empty", "AIM-9_Sidewinder", "AGM-65_Maverick", "GBU-12_Paveway_II", "JDAM", "JDAM_2"]
const DEFAULT := [1, 2, 3, 4, 5, 5, 5, 4, 3, 2, 1]
const SPAN := [-5.844, -4.754, -3.658, -1.71, -.585, 0, .585, 1.71, 3.658, 4.754, 5.844]
var originals := {}


func aircraft() -> Node3D:
	var jet := model("WarthogBody", [])
	Warthog.fit(jet)
	Warthog.fit(jet)
	if not ResourceLoader.exists(COLLECTION):
		check(jet.get_child_count() == 1, "Without the collection the aircraft keeps only its pylons")
		for i in 11:
			var pylon := Node3D.new()
			pylon.name = "WarthogPylon%d" % (i + 1)
			jet.add_child(pylon)
	check(jet.get_child_count() == 12, "Fit exactly 11 independent pylon roots")
	return jet


func verify(selection, jet: Node3D, expected: Array) -> void:
	for i in 11:
		var code: int = expected[i]
		check((selection.selected >> (3 * i)) & 7 == code, "Selection at pylon %d" % (i + 1))
		var pylon := jet.get_node("WarthogPylon%d" % (i + 1))
		check(pylon.visible == (code != 0), "Empty hides just that pylon's stores")
		if originals.is_empty() or code == 0 or not pylon.visible:
			continue
		var twin := code == 1 and i in [0, 10]
		var centers := []
		for item: MeshInstance3D in pylon.get_children():
			if not item.visible:
				continue
			check(item.mesh == originals[MATERIALS[code]], "Supplied artwork: " + MATERIALS[code])
			var bounds := item.transform * item.get_aabb()
			check(bounds.size.z > 2 and bounds.size.z < 4.2, "Aircraft scale, not gallery coordinates")
			var center := bounds.get_center()
			centers.append(absf(center.x))
			check(signf(center.x) == signf(SPAN[i]) or absf(center.x - SPAN[i]) < .01, "Correct wing")
			if not twin:
				check(absf(center.x - SPAN[i]) < .015, "Centered under selected pylon")
			if code == 2 and i in [1, 9]:
				check(absf(center.z + .30) < .005, "Maverick sits forward on its pylon")
			if code == 3 and i in [2, 8]:
				check(absf(center.z + .80) < .005, "GBU-12 sits forward on its pylon")
		centers.sort()
		check(centers.size() == (2 if twin else 1), "Two on outer AIM-9 rails, otherwise one")
		if twin and centers.size() == 2:
			check(absf(centers[0] - 5.47) < .01 and absf(centers[1] - 6.217) < .01, "Both rails")


func test() -> void:
	game = Profile.new()
	var fleet := Fleet.new()
	fleet.path = "user://warthog-test-%d.json" % Time.get_ticks_usec()
	var preview := aircraft()
	var flight := aircraft()
	if ResourceLoader.exists(COLLECTION):
		var source := (load(COLLECTION) as PackedScene).instantiate()
		for item: MeshInstance3D in source.find_children("*", "MeshInstance3D", true, false):
			originals[item.mesh.surface_get_material(0).resource_name] = item.mesh
		source.free()
	var selection := fleet.loadout()
	selection.preview(preview)
	check(selection.available and selection.kit.parts.size() == 11, "Independent A-10 loadout")
	if selection.available and selection.kit.parts.size() == 11:
		verify(selection, preview, DEFAULT)
		var expected := DEFAULT.duplicate()
		for i in 11:
			selection.toggle(10 + i, preview)
			verify(selection, preview, expected)
			var allowed := [0, 1] if i in [0, 10] else [0, 2, 3, 4, 5]
			for code in [0, 1, 2, 3, 4, 5, 1, 0]:
				selection.toggle(code, preview)
				if code in allowed:
					expected[i] = code
				check(selection.selected >> (3 * i) & 7 == expected[i],
					"Pylon %d: choosing %s must leave %s fitted" % [i + 1, MATERIALS[code], MATERIALS[expected[i]]])
				verify(selection, preview, expected)
				selection.apply(flight)
				verify(selection, flight, expected)
			expected[i] = allowed[i % allowed.size()]
			selection.toggle(expected[i], preview)
		selection.masks.Barak = 0
		for action in [-1, 6, 7]:
			if action >= 0:
				selection.toggle(action, preview)
				expected = DEFAULT.duplicate()
				if action == 6:
					expected.fill(0)
			check(fleet.remember_artwork(0, 0, 0, selection.masks), "Save selection")
			fleet.restore(game)
			selection = fleet.loadout()
			selection.preview(flight)
			verify(selection, flight, expected)
			check(selection.masks.Barak == 0, "Other aircraft keep their selection")
		# A formerly legal loadout can have invalid stores next to valid ones.
		var old := 2 | (3 << 3) | (1 << 15) | (4 << 27) | (5 << 30)
		var profile := FileAccess.open(fleet.path, FileAccess.WRITE)
		profile.store_string(JSON.stringify({"us_artwork":{"WarthogStations": old}}))
		profile.close()
		fleet.restore(game)
		selection = fleet.loadout()
		selection.preview(preview)
		selection.apply(flight)
		verify(selection, preview, [0, 3, 0, 0, 0, 0, 0, 0, 0, 4, 0])
		verify(selection, flight, [0, 3, 0, 0, 0, 0, 0, 0, 0, 4, 0])
		for invalid in [null, 6, 7 << 30, -1, 1 << 33, 1.5, "1"]:
			var file := FileAccess.open(fleet.path, FileAccess.WRITE)
			file.store_string(JSON.stringify({"us_artwork":{"Warthog": 9, "WarthogStations": invalid}}))
			file.close()
			fleet.restore(game)
			selection = fleet.loadout()
			selection.preview(preview)
			verify(selection, preview, [1, 0, 0, 4, 0, 0, 0, 4, 0, 0, 1])
		# Override a legacy selection while retaining the outer Sidewinders.
		selection.masks.Barak = 0
		for i in 11:
			selection.toggle(10 + i, preview)
			selection.toggle(1 if i in [0, 10] else 5, preview)
		selection.toggle(8, preview)
		selection.toggle(0, preview)
		check(fleet.remember_artwork(33, 0, 0, selection.masks), "Override legacy groups")
		fleet.restore(game)
		selection = fleet.loadout()
		selection.preview(flight)
		verify(selection, flight, [0, 5, 5, 5, 5, 5, 5, 5, 5, 5, 1])
		check(selection.masks.Barak == 0 and fleet.artwork == 33, "Preserve sibling aircraft")
		DirAccess.remove_absolute(fleet.path)
	for node in [preview, flight, game, screen]:
		node.free()
	print("A-10 pylons: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
