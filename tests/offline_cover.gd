extends SceneTree

func _initialize() -> void:
	var trees := preload("res://scenery/region/trees.gd").new()
	var high := func(_x, _z): return 12.0
	for cell in [Vector2i(30, 22), Vector2i(17, 43), Vector2i(23, 7), Vector2i(25, 50)]:
		var forest = trees.build(cell, high)
		assert(forest != null, "Missing canopy at %s" % cell)
		var parent := Node3D.new()
		var trees_in_cell := 0
		trees.mount(parent, forest)
		assert(parent.get_child_count() in range(1, 28))
		for batch in parent.get_children():
			assert(batch.multimesh.instance_count > 0)
			assert(batch.multimesh.mesh != null)
			trees_in_cell += batch.multimesh.instance_count
		print(cell, ": ", trees_in_cell, " trees")
		if cell == Vector2i(30, 22) or cell == Vector2i(17, 43):
			if trees_in_cell < (100 if cell.x == 30 else 700):
				push_error("Sparse urban canopy")
				parent.free()
				quit(1)
				return
		trees.detail(parent, 3000.0)
		for batch in parent.get_children():
			var visible: int = batch.multimesh.visible_instance_count
			assert(visible >= ceili(batch.multimesh.instance_count * .4)
					and visible <= ceili(batch.multimesh.instance_count * .5))
		trees.detail(parent, 300.0)
		for batch in parent.get_children():
			assert(batch.multimesh.visible_instance_count == batch.multimesh.instance_count)
		parent.free()
		assert(trees.build(cell, func(_x, _z): return 0.0) == null)
	if not await _plots(trees, high):
		quit(1)
		return
	assert(trees.build(Vector2i(10, 23), high) == null, "Duplicated relief inset")
	assert(trees.build(Vector2i(21, 43), high) == null, "SFO runway")
	var lights := preload("res://scenery/region/glow.png").get_image()
	assert(lights.has_mipmaps())
	lights.clear_mipmaps()
	for cell in [Vector2i(30, 22), Vector2i(17, 43), Vector2i(25, 50)]:
		var rect := Rect2i(cell * 128, Vector2i(128, 128))
		assert(lights.get_region(rect).get_data().count(0) < 16000)
	print("Regional canopy and night roads OK")
	quit()


# A stand is split without losing a tree, and only its near plots are modelled.
func _plots(trees, high: Callable) -> bool:
	var forest: Array = trees.build(Vector2i(17, 43), high)
	var planted := 0
	for data: PackedFloat32Array in forest:
		planted += data.size() / 16
	var parent := Node3D.new()
	root.add_child(parent)
	trees.mount(parent, forest)
	var mounted := 0
	var corner := Vector3.INF
	for batch in parent.get_children():
		mounted += batch.multimesh.instance_count
		var plot: Vector3 = batch.get_meta("plot")
		if plot.x + plot.z < corner.x + corner.z:
			corner = plot
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.current = true
	await process_frame
	camera.global_position = corner + Vector3(0, 60, 0)
	trees.detail(parent, 300.0)
	var ok := mounted == planted and parent.get_child_count() > 9
	var near := {}
	for batch in parent.get_children():
		var away: float = camera.global_position.distance_to(batch.get_meta("plot")) - batch.get_meta("reach")
		var species: int = batch.get_meta("species")
		var level: int = trees._meshes.find(batch.multimesh.mesh) - species * 3
		near[level] = true
		ok = ok and level == (0 if away < trees.CLOSE else (1 if away < trees.MIDWAY else 2))
		ok = ok and (batch.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON) == (away < trees.SHADE)
	ok = ok and near.has(0) and near.size() > 1
	if not ok:
		push_error("Tree plots: %d of %d trees, levels %s" % [mounted, planted, near.keys()])
	parent.free()
	camera.free()
	return ok
