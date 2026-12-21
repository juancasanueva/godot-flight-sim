extends SceneTree
## Check the imported mesh, including the curved glazing above the main halls.


func _initialize() -> void:
	var kit := preload("res://models/nyc/jfk.glb").instantiate()
	var failed := false
	var checked := 0
	for node in kit.get_children():
		if "Terminal" not in str(node.name):
			continue
		var glass := PackedVector3Array()
		var roof := PackedVector3Array()
		for i in node.mesh.get_surface_count():
			var material: String = node.mesh.surface_get_material(i).resource_name
			if material in ["Blue glass", "Sea glass"]:
				glass.append_array(_tops(node.mesh, i))
			elif material in ["Pearl membrane", "Satin metal", "Skylight"]:
				roof.append_array(_tops(node.mesh, i))
		if glass.is_empty() or roof.is_empty() or _overlap(glass, roof):
			push_error("%s: expected separate roof and glass surfaces" % node.name)
			failed = true
		checked += 1
	kit.free()
	quit(int(failed or checked == 0))


func _tops(mesh: Mesh, surface: int) -> PackedVector3Array:
	var arrays := mesh.surface_get_arrays(surface)
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var result := PackedVector3Array()
	for i in range(0, indices.size(), 3):
		var a := vertices[indices[i]]
		var b := vertices[indices[i + 1]]
		var c := vertices[indices[i + 2]]
		if (c - a).cross(b - a).normalized().y > .5:
			result.append_array([a, b, c])
	return result


func _overlap(glass: PackedVector3Array, roof: PackedVector3Array) -> bool:
	for i in range(0, glass.size(), 3):
		var mid := (glass[i] + glass[i + 1] + glass[i + 2]) / 3.0
		var margin := Vector3.UP * .05
		var pane := Plane(glass[i], glass[i + 1], glass[i + 2])
		for j in range(0, roof.size(), 3):
			# Sloping roofs can cross a neighbouring hall without sharing its plane.
			var panel := Plane(roof[j], roof[j + 1], roof[j + 2])
			if pane.normal.dot(panel.normal) < .9999:
				continue
			if Geometry3D.segment_intersects_triangle(mid - margin, mid + margin,
					roof[j], roof[j + 1], roof[j + 2]) != null:
				return true
	return false
