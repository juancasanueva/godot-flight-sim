extends SceneTree

var failed := false


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func run() -> void:
	var bay := preload("res://scenery/bay.gd").new()
	var weather := preload("res://sky/weather.gd").new()
	var camera := Camera3D.new()
	camera.far = 60000
	root.add_child(camera)
	root.add_child(bay)
	root.add_child(weather)
	weather.set_process(false)
	weather.light_ground(bay.ground, bay.peninsula)
	weather.seek_weather(90, 12, 1, true)
	check(weather.shafts.get_shader_parameter("storm") == weather.storm
		and weather.shafts.get_shader_parameter("field") == weather.atmosphere.get_shader_parameter("field")
		and weather.shafts.get_shader_parameter("drift") == 90.0,
		"Near shafts project the same moving rain-cloud gaps as the sky")
	for state in [[23, 0], [12, 2]]:
		weather.seek_weather(90, state[0], state[1], true)
		check(weather.shafts.get_shader_parameter("strength") == 0.0, "No rays at night or in a thunderstorm")
	weather.seek_weather(0, 12, 0, true)
	check(weather.shafts.get_shader_parameter("strength") > 0.9, "Fair daylight restores sunbeams")

	# Zoom-16 over the southern city, where the base photo is coarser.
	camera.position = Vector3(34 * 256, 0, 60 * 256) * (bay.PIXEL / 16)
	camera.position -= Vector3(bay.ORIGIN.x, -2700, bay.ORIGIN.y)
	await process_frame
	await process_frame
	var page: Texture2D = bay.ground.get_shader_parameter("page_0")
	check(page != null and page.resource_path.ends_with("32_58.jpg")
		and page == bay.peninsula.get_shader_parameter("page_0"),
		"Balanced should retain the nearest local photo over the city at 2.7 km")

	var cliff := Vector3(-3200, 34, -650)
	camera.position = cliff + Vector3(9100, 220, 0)
	camera.look_at(cliff)
	await process_frame
	await process_frame
	var spacing := INF
	for patch in bay.get_children():
		if patch is MeshInstance3D and patch.mesh is PlaneMesh and patch.custom_aabb.has_point(cliff - patch.position):
			spacing = patch.mesh.size.x / (patch.mesh.subdivide_width + 1)
	check(spacing <= 31.0, "Retain the 30 m mesh at the Marin ridge from 9.1 km")
	check(absf(bay.height_at(cliff.x, cliff.z) - 34.10) < 0.1, "Rendering must not move collision")

	var overlay: MeshInstance3D
	for child in weather.get_children():
		if child is MeshInstance3D and child.material_override == weather.cloud_tops:
			overlay = child
	check(overlay != null, "Missing depth-clipped cloud layer")
	if overlay:
		for height in [60, 1350, 1351, 2000, 3500, 5700, 230]:
			camera.position.y = height
			weather.seek_weather(75, 8, 0, false)
			check(overlay.visible == (height > 1350), "Depth pass at %d m" % height)
			check(weather.atmosphere.get_shader_parameter("field") == weather.cloud_tops.get_shader_parameter("field")
				and weather.cloud_tops.get_shader_parameter("drift") == 75.0, "Keep wind during culling")
	print("Sky and relief: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
