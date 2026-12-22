extends SceneTree

func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var bay := preload("res://scenery/bay.gd").new()
	root.add_child(bay)
	var camera := Camera3D.new()
	root.add_child(camera)
	bay.set_world_mode(0)
	assert(bay.stream == null)
	var region := bay.get_node_or_null("Region")
	if not region:
		push_error("Missing offline scenery")
		quit(1)
		return
	var glow = bay.ground.get_shader_parameter("regional_streets")
	assert(glow != null and glow == bay.peninsula.get_shader_parameter("regional_streets"))
	bay.set_quality(0)
	for cell in [Vector2i(30, 22), Vector2i(17, 43), Vector2i(25, 50)]:
		var p := (Vector2(cell) + Vector2.ONE * .5) * bay.SPAN / 40 - bay.ORIGIN
		camera.position = Vector3(p.x, 170, p.y)
		var path := NodePath("Cell_%d_%d" % [cell.x, cell.y])
		for i in 180:
			await process_frame
			if region.has_node(path):
				break
		assert(region.has_node(path))
		var tile := region.get_node(path)
		for layer in ["Buildings", "Traffic", "Roads", "Trees"]:
			assert(tile.has_node(layer), "Missing %s at %s" % [layer, cell])
		assert(region.get_child_count() <= 25)
		if cell == Vector2i(30,22):
			if not bay.has_method("set_draw_distance"):
				push_error("Missing adjustable offline scenery range")
				quit(1)
				return
			var original: Dictionary = region._wanted.duplicate()
			for scale: float in [1.5, 2.0, 3.0, 1.0]:
				bay.set_draw_distance(scale)
				await process_frame
				var steps := ceili(2.5 * scale) - 1 # Camera sits above the terrain.
				assert(region._wanted.has(cell + Vector2i(steps,0)))
				assert(not region._wanted.has(cell + Vector2i(steps + 1,0)))
				assert(tile.get_node("Traffic").visibility_range_end == 3300 * scale)
				assert(bay.ground.get_shader_parameter("page_reach") == 2000 * scale)
			assert(region._wanted == original)
		bay.set_traffic_time(18.5)
		bay.ground.set_shader_parameter("distance_haze", Color.CORAL)
		bay.set_street_weather(0.7, 1.0)
		var walls: MeshInstance3D = tile.get_node("Buildings/Walls")
		assert(walls.material_override.get_shader_parameter("distance_haze") == Color.CORAL)
		for layer in ["Buildings/Walls", "Traffic", "Roads"]:
			assert(tile.get_node(layer).material_override.get_shader_parameter("night") == 1.0)
		assert(tile.get_node("Traffic").material_override.get_shader_parameter("elapsed") == 18.5)
		bay.set_street_weather(0, 0)
		assert(bay.peninsula.get_shader_parameter("night") == 0.0)
		assert(walls.material_override.get_shader_parameter("night") == 0.0)
		assert(bay.stream == null)
	camera.position = Vector3(90000, 175, 0)
	for i in 8:
		await process_frame
	assert(region.get_child_count() == 0)
	camera.position = Vector3(18212, 120, 1725)
	await process_frame
	await process_frame
	bay.free()
	camera.free()
	print("Offline scenery, lighting, eviction and shutdown OK")
	quit()
