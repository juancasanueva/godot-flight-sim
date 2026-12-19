extends SceneTree

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var field := preload("res://scenery/airport/field.gd").new()
	root.add_child(field)
	field.setup(null)
	var stands := field.apron.get_node_or_null("Stands")
	if not stands:
		push_error("Missing aircraft at the terminal fingers")
		quit(1)
		return

	var airliner: Mesh = field.liner.get_child(0).mesh
	var commuter: Mesh = field.coastal.get_child(0).mesh
	check(airliner.get_surface_count() == 1, "Gate and runway liveries use one surface")
	check(absf(airliner.get_aabb().position.y) < 0.02, "Gate wheels meet the apron")
	check(absf(commuter.get_aabb().position.y + 3.57) < 0.02, "Transfer wheels meet the apron")
	var finishes := {}
	for uv in airliner.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV]:
		finishes[roundi(uv.x)] = true
	for tag in range(15):
		check(finishes.has(tag), "Missing airliner finish %d" % tag)

	var parked: Array[Vector3] = []
	var paints := {}
	for batch: MultiMeshInstance3D in stands.get_children():
		var fleet := batch.multimesh
		var equipment: MultiMesh = batch.get_child(0).multimesh
		check(equipment.instance_count == fleet.instance_count, "Missing ground equipment")
		check(fleet.mesh == airliner, "Gates and runway share one airliner")
		for i in fleet.instance_count:
			var pose: Transform3D = stands.poses[parked.size()]
			var color: Color = stands.paints[parked.size()]
			if DisplayServer.get_name() != "headless":
				check(fleet.get_instance_transform(i).is_equal_approx(pose), "Misplaced aircraft")
				check(fleet.get_instance_custom_data(i).is_equal_approx(color), "Wrong paint")
				var cab := equipment.get_instance_transform(i) * Vector3(3.5, 4.15, 26.5)
				var door := pose * Vector3(-1.944, 4.15, -13.55)
				check(cab.distance_to(door) < 0.3, "Bridge misses front door")
			var p := pose.origin
			check(field.runway(p) == -1, "Gate on runway")
			check(absf(p.y - 4.0) < 0.1, "Stand must sit on apron")
			for other in parked:
				check(p.distance_to(other) > 42, "Adjacent aircraft overlap")
			parked.append(p)
			paints[color] = true
	check(stands.get_child_count() >= 6 and parked.size() >= 45, "Sparse concourses")
	check(paints.size() >= 4, "Missing livery variety")
	field.set_hour(8)
	var nearest := INF
	for second in 240:
		for jet in [field.apron.get_node("Passenger0"), field.apron.get_node("Passenger1")]:
			for p in parked:
				nearest = minf(nearest, jet.position.distance_to(p))
		field._process(1)
	check(nearest > 40, "Gate conflicts with animated transfer")
	field.set_night(true)
	check(stands.finish.get_shader_parameter("night"), "Dark cabins at night")
	field.set_night(false)
	check(not stands.finish.get_shader_parameter("night"), "Cabin lights on by day")
	print("Terminal: ", parked.size(), " parked, ", paints.size(), " finishes, transfer clearance ", nearest)
	quit(1 if failed else 0)
