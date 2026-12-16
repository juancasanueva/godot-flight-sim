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
	viewport.msaa_3d = Viewport.MSAA_2X
	root.add_child(viewport)
	var scene = load("res://flight.tscn").instantiate()
	viewport.add_child(scene)
	for i in 12:
		await process_frame
	check(scene.state == scene.READY and scene.jet.visible, "flight ready")
	check(scene.bay.height_at(0,0) == 0, "Golden Gate water")
	check(scene.bay.height_at(-1000,-2200) > 100, "Marin Headlands")
	check(scene.bay.height_at(0,2000) > 10, "Presidio")
	capture(viewport,"arrival")
	for i in 3:
		key(scene, KEY_1+i)
		check(scene.route == i and scene.clearance > 50, "safe starting location")
		key(scene,KEY_SPACE)
		var before: Vector3 = scene.plane.position
		for j in 12:
			await physics_frame
		check(scene.plane.position.distance_to(before) > 10, "moving after launch")
		capture(viewport,"route%d" % i)
		key(scene,KEY_ESCAPE)
		check(scene.state == scene.PAUSED, "pause")
	key(scene, KEY_R)
	key(scene, KEY_C)
	key(scene, KEY_C)
	await process_frame
	check(not scene.jet.visible,"forward view")
	key(scene,KEY_T)
	check(scene.sun_preset == 1, "lighting preset")
	scene.plane.position.y = 3600
	for j in 8:
		await process_frame
	capture(viewport,"clouds")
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
