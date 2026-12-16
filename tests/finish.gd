extends SceneTree

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var jet := preload("res://models/jet.glb").instantiate()
	root.add_child(jet)
	var effects = load("res://flight/effects.gd").new()
	jet.add_child(effects)
	var hull: MeshInstance3D = jet.get_node("jet")
	var paint: ShaderMaterial = hull.get_surface_override_material(0)
	for name in ["livery", "wear", "rivets"]:
		var map: Texture2D = paint.get_shader_parameter(name)
		check(map != null and map.get_size() == Vector2(4096,4096), name + " must be 4K")
	check(effects.has_method("set_livery"), "Selectable paint")
	if effects.has_method("set_livery"):
		check(effects.livery == 0 and effects.LIVERIES.size() >= 3, "Default paint and alternatives")
		for index in effects.LIVERIES.size():
			effects.set_livery(index)
			check(effects.livery == index and paint.get_shader_parameter("scheme") == index,
				"Paint selection must reach the mesh")
	var plane = preload("res://flight/motion.gd").new()
	plane.spawn(Vector3(0, 900, 0), 0)
	var camera := Camera3D.new()
	root.add_child(camera)
	plane.roll = 1.0
	plane.pitch = 0.3
	effects.update(plane, true, camera, 0.2, false)
	for name in ["PortTab", "StarboardTab", "PortTail", "StarboardTail"]:
		var part := jet.get_node_or_null(name) as MeshInstance3D
		check(part != null and absf(part.rotation.x) > 0.02, "Moving " + name)
		if part:
			check(part.get_surface_override_material(0) == paint, "Matching " + name)
	var cockpit := preload("res://flight/cockpit/interior.gd").new()
	root.add_child(cockpit)
	var panel := cockpit.find_child("Binnacle", true, false) as MeshInstance3D
	check(panel.mesh.get_surface_count() >= 10, "Layered cockpit finishes")
	cockpit.update_flight(plane, 500, false, camera, 0.2, Vector3.UP)
	var first = cockpit.glass.get_shader_parameter("eye")
	plane.roll = -1.0
	cockpit.update_flight(plane, 500, false, camera, 0.2, Vector3.UP)
	check(first != cockpit.glass.get_shader_parameter("eye"), "Reflection follows head movement")
	print("Aircraft finish: ", "FAILED" if failed else "OK")
	effects.update(plane, false, camera, 0.0, false)
	cockpit.queue_free()
	jet.queue_free()
	camera.queue_free()
	await process_frame
	await process_frame
	quit(1 if failed else 0)
