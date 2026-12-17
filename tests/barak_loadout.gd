extends "res://tests/lighting.gd"
## Native stores must work without the optional aircraft or weapon pack installed.

const Fleet := preload("res://flight/director/fleet.gd")
const PARTS := ["BarakTip", "BarakOuter", "BarakTanks", "BarakCenter"]

class Profile extends Node:
	var effects := self
	var settings := {"values": {7: 0}}
	var trim := {"airframe": "Falcon"}
	var livery := 0

	func set_livery(index: int) -> void:
		livery = index


func model(body: String, parts: Array) -> Node3D:
	var jet := Node3D.new()
	for part in [body] + parts:
		var child := Node3D.new()
		child.name = part
		jet.add_child(child)
	return jet


func inspect(jet: Node3D, mask: int) -> void:
	for i in PARTS.size():
		check(jet.get_node(PARTS[i]).visible == bool(mask & (1 << i)), "%s: mask %d" % [PARTS[i], mask])


func test() -> void:
	game = Profile.new()
	var fleet := Fleet.new()
	fleet.path = "user://barak-test-%d.json" % Time.get_ticks_usec()
	var falcon := model("FalconBody", Fleet.Loadout.US.parts)
	var barak := model("BarakBody", PARTS)
	var jet := model("BarakBody", PARTS)
	var selection := fleet.loadout()
	selection.preview(falcon)
	selection.toggle(0, falcon)
	selection.toggle(1, falcon)
	check(selection.selected == 2 and not falcon.get_node("OuterA").visible
		and falcon.get_node("OuterB").visible, "Falcon still replaces a pair on the same station")
	check(fleet.remember_artwork(0, 0, 0, selection.masks), "Save Falcon only")
	fleet.restore(game)
	check(fleet.us_artwork == {"Falcon": 2}, "Older profiles do not need a Barak entry")
	selection = fleet.loadout()
	selection.preview(barak)
	check(selection.available and selection.kit.name == "Barak", "Barak has a native loadout")
	if selection.available:
		check(selection.kit.shortcuts == [KEY_Q, KEY_W, KEY_K, KEY_C, KEY_0], "Barak shortcuts")
		inspect(barak, 15)
		check(fleet.remember_artwork(0, 0, 0, selection.masks)
			and not fleet.us_artwork.has("Barak"), "Viewing the default does not change the profile")
		for i in PARTS.size():
			selection.toggle(i, barak)
			inspect(barak, 15 ^ (1 << i))
			selection.toggle(i, barak)
			inspect(barak, 15)
		selection.toggle(3, barak)
		for mask in [7, 0]:
			if mask == 0:
				selection.toggle(PARTS.size(), barak)
			inspect(barak, mask)
			selection.apply(jet)
			inspect(jet, mask)
			check(fleet.remember_artwork(0, 0, 0, selection.masks), "Save Barak mask %d" % mask)
			fleet.restore(game)
			check(fleet.us_artwork == {"Falcon": 2, "Barak": mask}, "Restore even explicit Clean")
			selection = fleet.loadout()
			selection.preview(falcon)
			check(selection.selected == 2, "Changing the Barak leaves the Falcon alone")
			selection.preview(barak)
			inspect(barak, mask)
	DirAccess.remove_absolute(fleet.path)
	for node in [barak, falcon, jet, game, screen]:
		node.free()
	print("Barak loadout: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
