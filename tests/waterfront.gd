extends SceneTree

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("test")


func test() -> void:
	var script = load("res://scenery/waterfront/coast.gd")
	if script == null:
		quit(1)
		return
	var coast = script.new()
	var bay = preload("res://scenery/bay.gd").new()
	bay._landscape()
	root.add_child(coast)
	coast.setup(bay)
	for name in ["Alcatraz", "WestSpan", "EastSpan", "FerryBuilding", "FishermansWharf",
			"YachtHarbor", "Piers", "PortCranes"]:
		var part = coast.find_child(name, true, false)
		check(part is MeshInstance3D and part.mesh.get_faces().size() > 200, "Missing " + name)
	check(coast.contact(Vector3(4885,48,-757)), "Missing cellhouse")
	check(coast.contact(Vector3(7442,50,2729)), "Missing clock tower")
	check(coast.contact(Vector3(8590,67,2710)), "Missing bridge deck")
	check(not coast.contact(Vector3(8590,25,2710)), "Bridge clearance blocked")
	for layer in ["strait", "port"]:
		var image = bay.ground.get_shader_parameter(layer)
		check(image and image.get_width() >= 3840 and image.get_image().has_mipmaps(),
				"Missing zoom-16 inset: " + layer)
	var count := 0
	var reach := AABB()
	for batch in coast.get_node("Traffic").get_children():
		count += batch.multimesh.instance_count
		reach = reach.merge(batch.custom_aabb)
	check(count > 2000 and reach.size.x > 10000 and reach.size.z > 10000, "Sparse traffic")
	coast._process(2.0)
	check(coast.traffic.get_shader_parameter("elapsed") == 2.0, "Traffic clock stalled")
	coast.set_night(true)
	check(coast.traffic.get_shader_parameter("night") == 1.0, "Unlit traffic")
	if DisplayServer.get_name() != "headless":
		await check_motion(coast)
	print("Waterfront: ", count, " cars • ", "FAILED" if failed else "OK")
	coast.free()
	bay.free()
	quit(1 if failed else 0)


func check_motion(coast: Node3D) -> void:
	# Isolate emissive city traffic from sky animation and TAA jitter.
	coast.set_process(false)
	coast.get_child(0).visible = false
	root.use_taa = false
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.fov = 52
	camera.far = 2400
	camera.position = Vector3(6570,469,3430)
	camera.look_at(Vector3(6560,10,3520))
	var frames := []
	for dt in [0.0, 0.0, 1.5]:
		coast._process(dt)
		for _step in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		frames.append(root.get_texture().get_image().get_data())
	check(frames[0] == frames[1] and frames[1] != frames[2], "Traffic must follow its clock")
