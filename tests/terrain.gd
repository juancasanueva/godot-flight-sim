extends SceneTree

var failed := false

func _initialize() -> void:
	var bay = load("res://scenery/bay.gd").new()
	bay._landscape()
	var ground: ShaderMaterial = bay.get_child(0).mesh.material
	for layer in ["marin", "presidio", "downtown", "micro"]:
		var tex: Texture2D = ground.get_shader_parameter(layer)
		if not tex or not tex.get_image().has_mipmaps():
			push_error(layer + " missing a mipmapped detail texture")
			failed = true
		elif layer != "micro" and tex.get_height() < 3072:
			push_error(layer + " has insufficient resolution")
			failed = true
	var trees := 0
	for child in bay.get_children():
		if child is MultiMeshInstance3D:
			trees += child.multimesh.instance_count
	print("Tree count: ", trees)
	if trees == 0:
		push_error("Missing groves")
		failed = true
	bay.free()
	quit(1 if failed else 0)
