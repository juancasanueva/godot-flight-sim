extends SceneTree

const Sites = preload("res://scenery/airport/sites.gd")
var failed := false

func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true

func _initialize() -> void:
	call_deferred("test")

func test() -> void:
	var field := preload("res://scenery/airport/field.gd").new()
	root.add_child(field)
	field.setup(null)
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.current = true
	var index := 4
	for code in ["KSFO", "KOAK", "KNGZ", "KHAF", "KSQL"]:
		var site := field.get_node_or_null(code)
		check(site != null, "Missing airport: " + code)
		if not site:
			continue
		var paint := site.get_node("Paint") as MeshInstance3D
		check(paint.mesh.get_faces().size() > 200, code + " runway paint and signs")
		if code == "KSFO":
			check(site.ends.size() == 8 and "28R" in site.ends, "SFO runway identifiers")
			continue
		var data: Dictionary = Sites.FIELDS.filter(func(s): return s.code == code)[0]
		check(site.get_node("Apron").position.is_equal_approx(field.world(data.ramp,4.07)), code + " apron")
		for strip in data.strips:
			var runway := site.get_node(strip[3]) as MeshInstance3D
			var shape := runway.mesh as PlaneMesh
			var half := Vector3.BACK * shape.size.y * 0.5
			check(field.strip_index(runway.position) == index, code + " contact material")
			index += 1
			check(shape.size.x == strip[2], code + " strip width")
			check(runway.to_global(-half).distance_to(field.world(strip[0],4.18)) < 0.02, code + " A")
			check(runway.to_global(half).distance_to(field.world(strip[1],4.18)) < 0.02, code + " B")
			check(strip[3] in site.ends and strip[4] in site.ends, code + " reciprocal markings")
			check(site.has_node("Taxi" + strip[3]), code + " parallel taxiway")
		check(not site.has_node("Details"), code + " not yet loaded")
		field.set_night(true)
		camera.position = field.world(data.ramp,250)
		field.set_hour(8)
		var details := site.get_node_or_null("Details") as Node3D
		check(details != null and details.visible, code + " detail loads on approach")
		if details:
			var buildings := details.get_node("Apron/Buildings") as MeshInstance3D
			check(buildings.material_override.get_shader_parameter("night"), code + " night on load")
			var plane := details.get_node("Traffic") as Node3D
			var start := plane.position
			field._process(2)
			check(plane.position != start, code + " timetable advances")
			camera.position = Vector3.ZERO
			field._process(0)
			check(not details.visible, code + " distant details culled")
			camera.position = field.world(data.ramp,250)
			field.set_hour(8)
			check(details.visible and plane.position.is_equal_approx(start), code + " timetable restored")
			camera.position = Vector3.ZERO
		check(site.lights.visible and site.lights.multimesh.instance_count > 60, code + " night lamps")
		field.set_night(false)
		check(not site.lights.visible, code + " daylight")
	print("Airfield pavement: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
