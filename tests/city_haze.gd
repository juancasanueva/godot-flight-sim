extends SceneTree
## Everything that fades into the horizon must fade to the colour of the sky. A surface that never
## receives it turns black in the distance and seems to float.

var failed := false


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	for place in ["flight", "flight/destinations/new_york", "flight/destinations/paris",
			"flight/destinations/rio", "flight/destinations/cape"]:
		var game = load("res://%s.tscn" % place).instantiate()
		root.add_child(game)
		game.set_process(false)
		game.weather.set_process(false)
		for hour in [17.5, 9.0]:
			game.weather.set_hour(hour)
			for i in 3:
				game._process(.05)
			var tint = game.weather.ground.get_shader_parameter("distance_haze")
			var stray := {}
			var seen := {}
			var scenery: Array[Node] = game.bay.find_children("*", "GeometryInstance3D", true, false)
			if game.landmarks:
				scenery.append_array(game.landmarks.find_children("*", "GeometryInstance3D", true, false))
			for node: GeometryInstance3D in scenery:
				for material in _coats(node):
					if not material is ShaderMaterial or seen.has(material):
						continue
					seen[material] = true
					if material.shader.get_shader_uniform_list().any(func(entry: Dictionary) -> bool: return entry.name == "distance_haze") \
							and material.get_shader_parameter("distance_haze") != tint:
						stray[material.shader.resource_path] = node.name
			if tint == null or not stray.is_empty():
				failed = true
				push_error("%s at %.1f h: surfaces without the colour of the haze: %s" % [place, hour, stray])
		game.free()
		await process_frame
	print("City haze: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func _coats(node: GeometryInstance3D) -> Array:
	var coats := [node.material_override, node.material_overlay]
	var mesh: Mesh = null
	if node is MeshInstance3D:
		mesh = node.mesh
	elif node is MultiMeshInstance3D and node.multimesh:
		mesh = node.multimesh.mesh
	if mesh:
		for i in mesh.get_surface_count():
			coats.append(mesh.surface_get_material(i))
			if node is MeshInstance3D:
				coats.append(node.get_surface_override_material(i))
	return coats
