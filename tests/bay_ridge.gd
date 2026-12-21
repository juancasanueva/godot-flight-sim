extends SceneTree
## The East Bay wildfire must sit on a visible ridge from the Golden Gate.

const Wildfire := preload("res://scenery/life/wildfire.gd")


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	if DisplayServer.get_name() == "headless":
		print("Bay ridge pixel check requires a display")
		quit()
		return
	var view := SubViewport.new()
	view.size = Vector2i(1050, 390)
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	view.use_taa = true
	root.add_child(view)
	var scene = load("res://flight.tscn").instantiate()
	view.add_child(scene)
	scene.bay.set_world_mode(0)
	for i in 12:
		await process_frame
	scene.set_process(false)
	scene.weather.set_process(false)
	scene.jet.visible = false
	scene.hud.visible = false
	scene.beacon.visible = false
	var camera: Camera3D = scene.camera
	camera.position = Vector3(-1640, 310, -250)
	camera.rotation = Vector3(deg_to_rad(-2.2), deg_to_rad(-86), 0)
	camera.fov = 19
	var site: Vector2 = Wildfire.SITES["EastBay"]
	var fire := Vector3(site.x, scene.bay.height_at(site.x, site.y), site.y)
	var pixel := Vector2i(camera.unproject_position(fire))
	var failed := false
	for hour in [7.0, 12.0, 17.65]:
		scene.weather.seek_weather(0, hour, 0, true)
		scene.sync_lights()
		for i in 7:
			await RenderingServer.frame_post_draw
		var contrast := ridge_contrast(view.get_texture().get_image(), pixel)
		print("East Bay ridge contrast at ", hour, ": ", contrast)
		if contrast < 0.04:
			push_error("Missing East Bay ridge under the wildfire at %s" % hour)
			failed = true
	# Check both sides of the final 47–50 km fade at noon.
	scene.weather.seek_weather(0, 12, 0, true)
	scene.sync_lights()
	for distance_km in [32, 37, 42, 47, 52]:
		camera.position.x = site.x - distance_km * 1000.0
		for i in 7:
			await RenderingServer.frame_post_draw
		pixel = Vector2i(camera.unproject_position(fire))
		var distant := ridge_contrast(view.get_texture().get_image(), pixel)
		print("East Bay ridge contrast at ", distance_km, " km: ", distant)
		if distance_km <= 47 and distant < 0.02:
			push_error("East Bay ridge vanished before the final haze fade")
			failed = true
		if distance_km == 52 and absf(distant) > 0.02:
			push_error("East Bay ridge is still visible beyond the haze cutoff")
			failed = true
	view.free()
	quit(int(failed))


func ridge_contrast(frame: Image, pixel: Vector2i) -> float:
	# Stay clear of the smoke and sample above the water and bridge.
	var contrast := 0.0
	var samples := 0
	for offset in range(-24, 25):
		if absi(offset) < 12:
			continue
		var x := pixel.x + offset
		for row in range(2, 6):
			contrast += frame.get_pixel(x, pixel.y - 16 + row).get_luminance()
			contrast -= frame.get_pixel(x, pixel.y + row).get_luminance()
			samples += 1
	return contrast / samples
