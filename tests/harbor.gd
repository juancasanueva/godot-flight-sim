extends SceneTree

var failed := false

func _initialize() -> void:
	call_deferred("test")

func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true

func test() -> void:
	var script = load("res://scenery/harbor/harbor.gd")
	if script == null:
		quit(1)
		return
	var harbor = script.new()
	var bay = preload("res://scenery/bay.gd").new()
	var weather = preload("res://sky/weather.gd").new()
	root.add_child(weather)
	root.add_child(harbor)
	harbor.setup(bay, weather)
	check(weather.ocean.get_shader_parameter("relief") == bay.RELIEF, "Missing shoreline data")
	check(weather.ocean.get_shader_parameter("gate_uv") == bay.GATE_UV, "Ocean origin mismatch")
	var cars = harbor.get_node("Traffic").multimesh
	var before: Vector3 = harbor.cars[0].origin
	var fleet = harbor.get_node("Fleet")
	var kinds := {}
	var starts := PackedVector3Array()
	for boat in fleet.get_children():
		kinds[boat.name.get_slice("_", 0)] = true
		starts.append(boat.position)
		check(boat.has_node("Wake"), "Missing wake")
	check(kinds.has("Ferry") and kinds.has("Cargo"), "Incomplete fleet")
	check_freighter(fleet.get_node("Cargo_1"), true)
	check_freighter(fleet.get_node("Cargo_2"), false)
	check_ferries(fleet)
	for night in [true, false]:
		harbor.set_night(night)
		for ship in fleet.get_children():
			if not ship.name.begins_with("Cargo_"):
				check(ship.material_override == harbor.paint, "Preserve ferry and cutter paint")
			for mat in [ship.material_override, ship.get_node("Trail").material_override,
					ship.get_node("Wake").mesh.material]:
				check(mat.get_shader_parameter("night") == float(night), "Fleet lighting")
	harbor._process(1.0)
	check(absf(harbor.cars[0].origin.z - before.z) > 10, "Stationary traffic")
	if DisplayServer.get_name() != "headless":
		check(cars.get_instance_transform(0).origin == harbor.cars[0].origin, "Traffic out of sync")
	for boat in fleet.get_children():
		check(boat.position.distance_to(starts[boat.get_index()]) > 4, "Stationary vessel")
	# Sample the longest circuit at short intervals, including both turns.
	for step in 480:
		harbor._process(5.0)
		for boat in fleet.get_children():
			var p: Vector3 = boat.position
			if bay.height_at(p.x, p.z) > 0:
				check(false, "%s ran aground at %s" % [boat.name, p])
				break
		if failed:
			break
	if DisplayServer.get_name() != "headless":
		harbor.hide()
		harbor.set_process(false) # Freeze the wave clock as well as the weather.
		weather.set_process(false)
		await check_ocean_light(weather.ocean)
	print("Harbor: ", "FAILED" if failed else "OK")
	bay.free()
	quit(1 if failed else 0)


func check_ferries(fleet: Node3D) -> void:
	var mesh: Mesh = fleet.get_node("Ferry_1").mesh
	for i in range(2, 5):
		check(fleet.get_node("Ferry_%d" % i).mesh == mesh, "Share one model across all ferry routes")
	check(mesh.resource_path.begins_with("res://models/ferry.glb::"), "Bundled Blender ferry")
	var bounds := mesh.get_aabb()
	check(absf(bounds.size.x - 15) < 0.2 and absf(bounds.size.z - 52) < 0.2
			and absf(bounds.get_center().z) < 0.1, "Centre ferry on wake and reflection")
	check(mesh.get_surface_count() == 1, "Single ferry surface")
	var arrays := mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var port := false
	var starboard := false
	var windows := false
	for i in colors.size():
		var c := colors[i]
		if c.a < 0.25:
			port = port or (points[i].x < -5 and c.r > 0.9 and c.b <= 0.005)
			starboard = starboard or (points[i].x > 5 and c.r < 0.02 and c.g > 0.92)
		windows = windows or absf(c.a - 0.5) < 0.02
	check(port and starboard and windows, "Ferry navigation lights and illuminated saloons")


func check_freighter(ship: MeshInstance3D, container: bool) -> void:
	var bounds := ship.mesh.get_aabb()
	check(absf(bounds.size.z - 224) < 1 and absf(bounds.size.x - 35) < 1,
		"Freighter fits the existing wake and reflection")
	check(bounds.position.y < -3 and bounds.end.y > 38, "Waterline below the bridge")
	check(ship.mesh.get_surface_count() == 1, "Single freighter surface")
	check(ship.mesh.resource_path.begins_with("res://models/freighters.glb::"), "Bundled ship model")
	var arrays := ship.mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var port := false
	var starboard := false
	var windows := false
	var boxes := false
	for i in colors.size():
		var color := colors[i]
		if color.a < .1:
			port = port or (points[i].x < -16 and color.r > color.g)
			starboard = starboard or (points[i].x > 16 and color.g > color.r)
		windows = windows or absf(color.a - .5) < .02
		boxes = boxes or absf(color.a - .9) < .02
	check(port and starboard and windows, "Navigation lights and cabin windows")
	check(boxes == container, "Container ship and bulk carrier in the correct lanes")
	check((ship.get_node("Trail").history[0].origin - ship.position).dot(ship.basis.z) > 0,
		"Foam trails the stern")


func check_ocean_light(ocean: ShaderMaterial) -> void:
	# Look down over open water. Keep distant water and a nearby exhaust
	# light in the same Forward+ depth slice, as in the chase camera.
	root.use_taa = false
	var camera := Camera3D.new()
	camera.environment = Environment.new()
	camera.far = 60000
	camera.position = Vector3(-8000, 220, 0)
	camera.rotation.x = -PI / 2
	root.add_child(camera)
	var spill := OmniLight3D.new()
	spill.omni_range = 5.2
	spill.light_energy = 4.2
	spill.light_color = Color("ff9952")
	root.add_child(spill)
	var frames := []
	for height in [-1.0, 205.0, 2.0]:
		spill.visible = height > 0
		spill.position = Vector3(-8000, height, 0)
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		frames.append(root.get_texture().get_image().get_data())
	check(frames[0] == frames[1], "High exhaust light must not brighten distant water")
	check(frames[0] != frames[2], "A nearby light must still illuminate the water")
	# Keep the real mesh out of the viewport. Only the reflected silhouette
	# should change when a low aircraft passes below the camera.
	spill.hide()
	ocean.set_shader_parameter("aircraft_right", Vector3.RIGHT)
	ocean.set_shader_parameter("aircraft_aft", Vector3.BACK)
	ocean.set_shader_parameter("aircraft_origin", Vector3(-8000, 12, 0))
	ocean.set_shader_parameter("aircraft_tip", Vector3(5, 0, 2))
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	check(frames[0] != root.get_texture().get_image().get_data(), "A low aircraft reflects on open water")
