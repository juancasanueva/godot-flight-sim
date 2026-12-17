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
	bay._peninsula()
	if not bay.has_method("set_aircraft_focus"):
		push_error("Missing aircraft material focus")
		failed = true
	else:
		var jet := Vector3(5100, 110, 22000)
		var scale := 0.0
		for quality in 3:
			bay.set_quality(quality)
			bay.set_aircraft_focus(jet)
			for material in [ground, bay.peninsula]:
				if material.get_shader_parameter("aircraft_focus") != jet or not (
						material.get_shader_parameter("aircraft_scale") > scale):
					push_error("Detail must track the aircraft and scale with quality on both surfaces")
					failed = true
			scale = ground.get_shader_parameter("aircraft_scale")
			jet.z -= 10.0
	bay.free()
	quit(1 if failed else 0)
