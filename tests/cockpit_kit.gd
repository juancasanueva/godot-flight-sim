extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
var failed := false

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true

func _initialize() -> void:
	call_deferred("test")

func test() -> void:
	var cockpit = preload("res://flight/cockpit/interior.gd").new()
	root.add_child(cockpit)
	var atlas = cockpit.atlas
	var previous: Node3D
	for id in Aircraft.LABELS:
		cockpit.select_aircraft(id)
		var dash = cockpit.dashboard
		check(not is_instance_valid(previous) and not cockpit.standard.visible, id + ": previous cockpit retired")
		previous = dash
		if id in ["Falcon", "Barak", "Raptor"]:
			check(dash.name == id and dash.has_node("CombinerHUD"), id + ": live head-up display")
			if not dash.has_node("Consoles"):
				check(false, id + ": missing consoles")
				continue
			var consoles: MeshInstance3D = dash.get_node("Consoles")
			var span := consoles.get_aabb()
			check(span.position.x < -.45 and span.end.x > .45 and span.end.z > .25,
				id + ": full-depth Blender consoles on both sides")
			check(span.end.y < 0, id + ": no canopy bow above the eye")
			check(dash.has_node("Seat") and dash.has_node("Panel"), id + ": cockpit assembly")
			cockpit.select_aircraft(id)
			check(cockpit.dashboard == dash and cockpit.atlas == atlas, id + ": reuse cockpit")
			continue
		var displays := ["LargeDisplay"] if id in ["Eagle", "Lightning"] else ["WideDisplay", "UpperDisplay", "SideDisplay"] if id == "Felon" else ["VerticalDisplay", "HorizontalDisplay"] if id == "Tomcat" else ["Repeater", "Ekran"] if id == "Fulcrum" else ["RadarScope", "WarningScope"] if id == "Kurnass" else ["RadarDisplay", "WarningScope"] if id == "Mirage" else ["RadarScope"] if id == "Flagon" else ["LeftDisplay", "RightDisplay", "CentreDisplay"] if id == "Widow" else ["LeftDisplay", "RightDisplay", "LevelDisplay", "TouchPanel"] if id == "Rafale" else ["LeftDisplay", "RightDisplay"]
		for part in ["Panel", "Consoles", "Seat", "Canopy", "Helmet" if id == "Lightning" else "CombinerHUD"] + displays:
			check(dash.has_node(part), id + ": cockpit assembly, " + part)
		var bow: MeshInstance3D = dash.get_node("Canopy")
		# Those of the F-4E, the Mirage 2000 and the YF-23 are lower.
		check(bow.get_aabb().end.y > ({"Kurnass": .13, "Mirage": .11, "Widow": .11}.get(id, .2)), id + ": canopy bow above the eye")
		cockpit.select_aircraft(id)
		check(cockpit.dashboard == dash and cockpit.atlas == atlas, id + ": reuse cockpit")
	cockpit.select_aircraft("Plain")
	check(not is_instance_valid(previous) and cockpit.standard.visible and cockpit.switches.visible and cockpit.lights.visible,
		"A jet without a model has the common cockpit")
	cockpit.select_aircraft("Falcon")
	check(not cockpit.standard.visible and not cockpit.switches.visible and not cockpit.lights.visible, "And it leaves with that jet")
	await process_frame
	print("Cockpit kits: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
