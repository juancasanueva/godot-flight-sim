extends SceneTree

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var bay = load("res://scenery/bay.gd").new()
	root.add_child(bay)
	var obstacles := preload("res://flight/obstacles.gd").new()
	obstacles.build(bay)
	for site in ["OraclePark", "PalaceOfFineArts"]:
		var model = bay.get_node_or_null(site)
		check(model is MeshInstance3D and model.mesh.get_faces().size() > 2000, site)
	check(not obstacles.contact(Vector3(7800, 10, 4620), bay), "Open diamond")
	check(obstacles.contact(Vector3(7724, 17, 4620), bay), "Grandstand")
	check(obstacles.contact(Vector3(2629, 37, 1889), bay), "Dome")
	check(not obstacles.contact(Vector3(2629, 12, 1889), bay), "Open rotunda")
	var courts := 0
	var street: ShaderMaterial
	for child in bay.get_children():
		courts += child.get_meta("courts", 0)
		if child.get_meta("district", "") == "Street":
			street = child.material_override
	check(courts > 10, "Open courtyard blocks")
	check(street.get_shader_parameter("streets") != null
		and street.get_shader_parameter("streets") == bay.ground.get_shader_parameter("streets"),
		"Detailed roads share the terrain's night light map")
	check(bay.has_method("set_street_weather"), "Rain response")
	if bay.has_method("set_street_weather"):
		bay.set_street_weather(0.7, 0.9)
		check(is_equal_approx(street.get_shader_parameter("wetness"), 0.7)
			and is_equal_approx(street.get_shader_parameter("night"), 0.9), "Wet street lighting")
	check(bay.has_method("set_traffic_time"), "Freeway replay clock")
	if bay.has_method("set_traffic_time"):
		bay.set_traffic_time(15)
		bay.set_traffic_time(2)
		for road in ["CityFreeway", "AirportFreeway"]:
			var paint = bay.get_node(road + "/FreewayTraffic").material_override
			check(paint.get_shader_parameter("elapsed") == 2, "Freeway rewind")
	var camera := Camera3D.new()
	root.add_child(camera)
	bay.set_quality(2)
	camera.position = Vector3(4014, 120, 4857)
	for i in 12:
		await process_frame
	check(bay.get_node_or_null("StreetFurniture") != null
		and bay.get_node("StreetFurniture").get_child_count() > 0, "Street furniture near Alamo Square")
	camera.position = Vector3(5200, 100, 14500)
	for i in 12:
		await process_frame
	check(bay.ground.get_shader_parameter("page_5") != null, "Ultra corridor coverage")
	camera.position.y = 7000
	for i in 3:
		await process_frame
	check(bay.peninsula.get_shader_parameter("page_5") == null, "Release at altitude")
	if bay.has_node("StreetFurniture"):
		check(bay.get_node("StreetFurniture").get_child_count() == 0, "Street furniture at altitude")
	print("Open courtyards: ", courts)
	bay.queue_free()
	camera.queue_free()
	await process_frame
	quit(1 if failed else 0)
