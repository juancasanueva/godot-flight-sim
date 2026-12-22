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
