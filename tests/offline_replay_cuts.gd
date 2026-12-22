extends SceneTree
const Bay = preload("res://scenery/bay.gd")
const Region = preload("res://scenery/region/region.gd")
const OUT := Vector3(90000, 500, 70000)
const OAK := Vector3(18400, 200, 1740)
const SFO := Vector3(6300, 160, 22300)

func _initialize() -> void:
	call_deferred("_probe")


func _probe() -> void:
	var bay := Bay.new()
	var region := Region.new()
	root.add_child(region)
	var sample := bay._relief.height_at
	var pages = bay._pages
	pages.setup(bay, bay.peninsula)
	assert(pages._centers.size() == 343)
	for i in 45:
		var pos: Vector3 = [SFO, OAK, OUT][i % 3]
		region.update(pos, (i / 3) % 3, sample)
		region.sync(i, 0.5, 1.0, 23)
		for active in region._resident:
			assert(region._wanted.has(active))
		await process_frame
	for pos: Vector3 in [OAK, SFO]:
		for i in 4:
			pages.update(pos, 1)
		assert(pages._resident[0] != pages.EMPTY)
		assert(bay.ground.get_shader_parameter("page_0").get_size() == Vector2(1024, 1024))
		region.update(pos, 0, sample)
		for frame in 10000:
			if region._task == -1:
				break
			OS.delay_msec(1)
			region.update(pos, 0, sample)
		assert(region._task == -1)
		assert(region._wanted.size() == region._resident.size())
		var cars := 0
		var crowns := 0
		var blocks := 0
		for tile in region._resident.values():
			if tile.has_node("Traffic"):
				var traffic = tile.get_node("Traffic")
				cars += traffic.multimesh.instance_count
				assert(traffic.material_override.get_shader_parameter("night") == 1)
				assert(traffic.material_override.get_shader_parameter("elapsed") == 44)
			if tile.has_node("Buildings"):
				blocks += 1
				assert(tile.get_node("Buildings/Walls").material_override.get_shader_parameter("hour") == 23)
			if tile.has_node("Trees"):
				for trees in tile.get_node("Trees").get_children():
					crowns += trees.multimesh.visible_instance_count
		print(pos, ": ", cars, " moving cars, ", crowns, " visible trees, ", blocks, " building cells")
		assert(cars > 500 and crowns > 500 and blocks >= 3)
		region.update(OUT, 0, sample)
		for active in region._resident:
			assert(region._wanted.has(active))
		assert(region._roads.clock.get_connections().is_empty())
	region.update(OAK, 2, sample)
	assert(region._task != -1)
	region.free()
	bay.free()
	print("shutdown OK")
	quit()
