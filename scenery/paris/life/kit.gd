extends RefCounted
## Repaint an imported model for the harbour material: one surface, vertex
## colours, and alpha marking lamps (0) and windows (0.5).

const Life := preload("res://models/paris/life.glb")


static func painted(part: String) -> ArrayMesh:
	var scene := Life.instantiate()
	var mesh := repaint((scene.get_node(part) as MeshInstance3D).mesh)
	scene.free()
	return mesh


static func repaint(source: Mesh) -> ArrayMesh:
	var points := PackedVector3Array()
	var colors := PackedColorArray()
	var faces := PackedInt32Array()
	for i in source.get_surface_count():
		var arrays := source.surface_get_arrays(i)
		var material := source.surface_get_material(i) as StandardMaterial3D
		var tint := material.albedo_color.srgb_to_linear()
		if "red lamp" in material.resource_name:
			tint = Color(1.0, 0.024, 0.003, 0.0)
		elif "green lamp" in material.resource_name:
			tint = Color(0.01, 1.0, 0.11, 0.0)
		elif "lamp" in material.resource_name:
			tint = Color(1.0, 0.84, 0.54, 0.0)
		elif "window" in material.resource_name:
			tint.a = 0.5
		var first := points.size()
		for p: Vector3 in arrays[Mesh.ARRAY_VERTEX]:
			points.append(p)
			colors.append(tint)
		for index: int in arrays[Mesh.ARRAY_INDEX]:
			faces.append(first + index)
	var result := []
	result.resize(Mesh.ARRAY_MAX)
	result[Mesh.ARRAY_VERTEX] = points
	result[Mesh.ARRAY_COLOR] = colors
	result[Mesh.ARRAY_INDEX] = faces
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, result)
	return mesh
