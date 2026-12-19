extends SceneTree

var failed := false


func _initialize() -> void:
	call_deferred("run")


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func run() -> void:
	var bay = load("res://scenery/bay.gd").new()
	var weather = load("res://sky/weather.gd").new()
	var camera := Camera3D.new()
	camera.far = 30000
	root.add_child(camera)
	root.add_child(weather)
	root.add_child(bay)
	var harbor := preload("res://scenery/harbor/harbor.gd").new()
	root.add_child(harbor)
	harbor.setup(bay, weather)
	var south: ShaderMaterial = bay.get("peninsula")
	check(south != null, "Missing SFO shadow receiver")
	if south:
		weather.light_ground(bay.ground, south)
		for hour in [8, 15]:
			weather.set_hour(hour)
			check(south.get_shader_parameter("field") == weather.atmosphere.get_shader_parameter("field")
				and south.get_shader_parameter("sun") == weather.direction, "SFO cloud projection")
	check(weather.ocean.get_shader_parameter("shore_photo") == bay.BAY, "Missing reflected land color")
	check(weather.ocean.get_shader_parameter("field") == weather.atmosphere.get_shader_parameter("field"),
		"Water and sky must share a moving cloud field")
	for region in ["CityFreeway", "AirportFreeway"]:
		var cars := bay.get_node_or_null(region + "/FreewayTraffic") as MultiMeshInstance3D
		check(cars != null and cars.multimesh.instance_count > 1150, region + " traffic")
		if cars:
			var paths: Texture2D = cars.material_override.get_shader_parameter("routes")
			check(paths.get_height() >= 7 and cars.custom_aabb.size.y > 10, "Missing elevated lanes")
	for point in [Vector3(-3200, 130, -650), Vector3(100, 145, 1715), Vector3(6555, 120, 3094)]:
		camera.position = point
		camera.look_at(Vector3.ZERO)
		await process_frame
		await process_frame
		var spacing := INF
		for tile in bay.get_children():
			if tile is MeshInstance3D and tile.mesh is PlaneMesh and tile.custom_aabb.has_point(point - tile.position):
				spacing = tile.mesh.size.x / (tile.mesh.subdivide_width + 1)
		check(spacing < (8.0 if point.x > 6000 else 2.0), "Close terrain spacing at %s: %s" % [point, spacing])
	camera.position = Vector3(6700, 90, 21500)
	camera.look_at(Vector3(6600, 0, 20700))
	await process_frame
	await process_frame
	print("Bay cinema: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
