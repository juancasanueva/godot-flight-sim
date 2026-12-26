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
	var profiles := {}
	var previous: MeshInstance3D
	for id in Aircraft.LABELS:
		cockpit.select_aircraft(id)
		var dash = cockpit.dashboard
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
			previous = consoles
			continue
		if id in ["Warthog", "Hornet", "Strike", "Eagle", "Tomcat", "Flanker", "Fulcrum", "Kurnass", "Typhoon", "Gripen", "Lightning", "Felon", "Mirage", "Flagon"]:
			var displays := ["LargeDisplay"] if id in ["Eagle", "Lightning"] else ["WideDisplay", "UpperDisplay", "SideDisplay"] if id == "Felon" else ["VerticalDisplay", "HorizontalDisplay"] if id == "Tomcat" else ["Repeater", "Ekran"] if id == "Fulcrum" else ["RadarScope", "WarningScope"] if id == "Kurnass" else ["RadarDisplay", "WarningScope"] if id == "Mirage" else ["RadarScope"] if id == "Flagon" else ["LeftDisplay", "RightDisplay"]
			for part in ["Panel", "Consoles", "Seat", "Canopy", "Helmet" if id == "Lightning" else "CombinerHUD"] + displays:
				check(dash.has_node(part), id + ": cockpit assembly, " + part)
			var bow: MeshInstance3D = dash.get_node("Canopy")
			# Those of the F-4E and the Mirage 2000 stand close to the pilot, and lower.
			check(bow.get_aabb().end.y > ({"Kurnass": .13, "Mirage": .11}.get(id, .2)), id + ": canopy bow above the eye")
			cockpit.select_aircraft(id)
			check(cockpit.dashboard == dash and cockpit.atlas == atlas, id + ": reuse cockpit")
			previous = bow
			continue
		var kit := dash.get_node_or_null("TrimKit") as MeshInstance3D
		check(is_instance_valid(kit), id + ": cockpit fittings installed")
		if not kit:
			continue
		check(not is_instance_valid(previous), id + ": previous fittings retired")
		previous = kit
		cockpit.select_aircraft(id)
		check(cockpit.dashboard.get_node("TrimKit") == kit and cockpit.atlas == atlas,
			id + ": selecting current jet reuses fittings and live atlas")
		check(kit.mesh.get_surface_count() == 1, id + ": fittings batched")
		var bounds := kit.get_aabb()
		check(bounds.position.x < -.45 and bounds.end.x > .45 and bounds.end.z > -.25,
			id + ": both side consoles fitted")
		var vertices: PackedVector3Array = kit.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var brow := AABB(vertices[0], Vector3.ZERO)
		for p in vertices:
			if p.y > -.16:
				brow = brow.expand(p)
			if (absf(p.x) < .16 and p.y < -.337) or (absf(p.x) < .08 and p.y > -.11):
				check(false, id + ": fitting blocks live switch bank or sightline at " + str(p))
				break
		check(brow.size.x > .3 and not profiles.has(brow), id + ": distinct brow geometry")
		profiles[brow] = true
	await process_frame
	print("Cockpit kits: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
