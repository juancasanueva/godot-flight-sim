extends SceneTree

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("run")


func run() -> void:
	var bay = load("res://scenery/bay.gd").new()
	root.add_child(bay)
	var camera := Camera3D.new()
	root.add_child(camera)
	var grove: MultiMeshInstance3D
	for child in bay.get_children():
		if child is MultiMeshInstance3D:
			grove = child
			break
	check(grove != null, "Missing trees")
	camera.position = grove.get_aabb().get_center()
	await process_frame
	await process_frame
	var near_tree := grove.multimesh.mesh.get_faces().size()
	camera.position.x += 1300
	await process_frame
	await process_frame
	var middle_tree := grove.multimesh.mesh.get_faces().size()
	camera.position.x += 2300
	await process_frame
	await process_frame
	check(near_tree > middle_tree and middle_tree > grove.multimesh.mesh.get_faces().size(),
		"Trees must simplify with distance")
	var grass = bay.get_node_or_null("Grass")
	var rocks = bay.get_node_or_null("Rocks")
	check(grass is MultiMeshInstance3D and rocks is MultiMeshInstance3D, "Missing low-level foliage or rocks")
	if grass and rocks:
		camera.position = Vector3(-625, 10, 3210)
		await process_frame
		await process_frame
		check(grass.visible and rocks.visible, "Ground cover missing on the beach")
		var count: int = grass.multimesh.visible_instance_count
		bay.set_quality(0)
		await process_frame
		await process_frame
		check(grass.multimesh.visible_instance_count < count, "Performance preset must reduce cover")
		bay.set_quality(1)
	for region in ["AirportFreeway", "CityFreeway"]:
		var decks = bay.get_node_or_null(region)
		check(decks is MeshInstance3D and decks.get_aabb().size.y > 8, region + " needs raised decks")
		if decks:
			check(decks.get_child_count() > 0, "Missing interchange structures")
	camera.position = Vector3(5100, 100, 22000)
	for i in 6:
		await process_frame
	var cached := 0
	for i in 4:
		var photo: Texture2D = bay.ground.get_shader_parameter("page_%d" % i)
		if photo:
			check(photo.get_width() == 1024 and photo.get_image().has_mipmaps(), "Insufficient page detail")
			cached += 1
	check(cached >= 3, "Airport detail not streamed")
	bay.set_quality(0)
	await process_frame
	await process_frame
	cached = 0
	for i in 4:
		if bay.ground.get_shader_parameter("page_%d" % i):
			cached += 1
	check(cached == 2, "Performance page budget not applied")
	camera.position = Vector3(0, 5000, 0)
	await process_frame
	await process_frame
	for i in 4:
		check(not bay.ground.get_shader_parameter("page_%d" % i), "Page retained at altitude")
	if grass and rocks:
		check(not grass.visible and not rocks.visible, "Ground cover active at altitude")
	bay.queue_free()
	camera.queue_free()
	await process_frame
	quit(1 if failed else 0)
