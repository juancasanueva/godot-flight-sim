extends SceneTree

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	var bay := preload("res://scenery/bay.gd").new()
	bay._landscape()
	# Independent bilinear Terrarium readings north and south of the original inset.
	check(absf(bay.height_at(-800, -8500) - 24.38) < 0.1, "Marin hillside")
	check(absf(bay.height_at(1100, 8150) - 178.87) < 0.1, "Southern hills")
	var trees := {}
	for batch in bay.get_children():
		if batch is MultiMeshInstance3D:
			var species := String(batch.name).get_slice("_", 0)
			trees[species] = trees.get(species, 0) + batch.multimesh.instance_count
	print("Landscape: ", trees)
	for species in ["Pine", "Cypress", "Eucalyptus"]:
		check(trees.get(species, 0) > 16000, "Missing dense " + species + " stands")
	check(trees.get("Outcrop", 0) > 200, "Missing coastal crags")
	var turf: Texture2D = bay.ground.get_shader_parameter("turf")
	check(turf != null and trees.get("Pin", 0) >= 24, "Missing golf courses")
	if turf:
		var mask := turf.get_image()
		for pin in load("res://scenery/terrain/parks.gd").PINS:
			check(mask.get_pixel(pin.x / 2, pin.y / 2).g > 0.9, "Flag outside green")
	check(bay.has_node("Dutch") and bay.has_node("Murphy"), "Golden Gate Park windmills")
	bay.free()
	quit(1 if failed else 0)
