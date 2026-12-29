extends SceneTree

var failed := false

func _initialize() -> void:
	call_deferred("test")

func check(ok: bool, msg: String) -> void:
	if not ok:
		failed = true
		push_error(msg)

func test() -> void:
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1600,900)
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	viewport.use_taa = true
	root.add_child(viewport)
	var scene = load("res://flight.tscn").instantiate()
	viewport.add_child(scene)
	for i in 12:
		await process_frame
	check(scene.state == scene.READY and scene.jet.visible, "flight ready")
	# Compare the fair Bay view at the same altitude as the other cities.
	var sky = scene.weather
	var initial_hour: float = sky.hour
	for hour in 24:
		sky.set_hour(hour)
		sky.visibility_at(Vector3.ZERO)
		check(absf(sky.env.fog_density - 0.000014) < 0.0000001,
				"Fair-weather Bay haze at %02d:00" % hour)
	sky.set_hour(initial_hour)
	for mode in [1, 2]:
		sky.set_weather(mode)
		sky.visibility_at(Vector3.ZERO)
		var aerosol: float = sky.storm * lerpf(0.25, 1.0, sky.local_front)
		check(absf(sky.env.fog_density - (0.000046 + aerosol * 0.000122)) < 0.0000001,
				"Rain and storm visibility keep the original density")
	sky.set_weather(0)
	sky.visibility_at(scene.camera.global_position)
	check(scene.bay.height_at(0,0) == 0, "Golden Gate water")
	check(scene.bay.height_at(-1000,-2200) > 100, "Marin Headlands")
	check(scene.bay.height_at(0,2000) > 10, "Presidio")
	capture(viewport,"arrival")
	for i in 4:
		key(scene, KEY_1+i)
		check(scene.route == i and scene.clearance > 50, "safe starting location")
		if i == 3:
			for j in 5:
				await process_frame
			capture(viewport, "cloud_route")
			check(scene.plane.position.y > 2900, "route above cloud layer")
		key(scene,KEY_SPACE)
		var before: Vector3 = scene.plane.position
		for j in 12:
			await physics_frame
		check(scene.plane.position.distance_to(before) > 10, "moving after launch")
		capture(viewport,"route%d" % i)
		key(scene,KEY_ESCAPE)
		check(scene.state == scene.PAUSED, "pause")
	key(scene, KEY_R) # Asks,
	key(scene, KEY_R) # and does it.
	check(scene.route == 3 and scene.plane.position.y > 2900, "retry over cloud layer")
	key(scene, KEY_C)
	key(scene, KEY_C)
	await process_frame
	check(not scene.jet.visible,"forward view")
	key(scene,KEY_U)
	check(scene.sun_preset == 1, "lighting preset")
	scene.plane.position.y = 3600
	for j in 8:
		await process_frame
	capture(viewport,"clouds")
	key(scene, KEY_V)
	key(scene, KEY_H)
	for j in 6:
		await process_frame
	var side = scene.jet.to_local(scene.camera.position)
	check(scene.jet.visible and abs(side.x) > abs(side.z)*3.0, "side tracking shot")
	check(not scene.hud.visible, "clean frame")
	capture(viewport, "side")
	key(scene, KEY_H)
	key(scene, KEY_V)
	check(not scene.jet.visible, "return to forward view")
	key(scene, KEY_U)
	key(scene, KEY_3)
	for j in 8:
		await process_frame
	capture(viewport, "sunset")
	scene.plane.position.y = 0
	await physics_frame
	await physics_frame
	check(scene.state == scene.CRASH, "water impact")
	for point in [Vector3(0, 70, 0), Vector3(7157, 240, 3362)]:
		key(scene, KEY_R)
		scene.plane.position = point
		await physics_frame
		await physics_frame
		check(scene.state == scene.CRASH, "obstacle contact at " + str(point))
	key(scene, KEY_R)
	scene.plane.position.x = -10500
	await physics_frame
	await physics_frame
	check(scene.state == scene.LIMIT, "return at coverage edge")
	print("Scene checks: ", "FAILED" if failed else "OK")
	viewport.queue_free()
	await process_frame
	await process_frame
	quit(1 if failed else 0)

func key(scene: Node, code: int) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	scene._unhandled_input(event)

func capture(viewport: SubViewport, name: String) -> void:
	var folder := OS.get_environment("BAY_CAPTURE")
	if not folder.is_empty() and DisplayServer.get_name() != "headless":
		viewport.get_texture().get_image().save_png(folder.path_join(name+".png"))
