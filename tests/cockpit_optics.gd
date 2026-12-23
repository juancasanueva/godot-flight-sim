extends SceneTree

var failed := false
var scene := SubViewport.new()

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true

func _initialize() -> void:
	call_deferred("test")

func test() -> void:
	scene.size = Vector2i(1280, 720)
	scene.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(scene)
	var camera := Camera3D.new()
	camera.fov = 66
	camera.far = 60000
	scene.add_child(camera)
	var interior = preload("res://flight/cockpit/interior.gd").new()
	scene.add_child(interior)
	var optics = interior.optics
	check(interior.find_children("RearView", "SubViewport", true, false).size() == 1,
			"Both mirrors use the cockpit's single rear viewport")
	var rear: SubViewport = optics.get_node("RearView")
	var lens := rear.get_camera_3d()
	var goggles: ColorRect = optics.get_node("NightVision")
	var washes = optics.find_children("*", "OmniLight3D", true, false)
	check(rear.render_target_update_mode == SubViewport.UPDATE_DISABLED, "no initial render")
	check(not goggles.visible and goggles.mouse_filter == Control.MOUSE_FILTER_IGNORE, "NV inactive")
	check(washes.size() == 2, "one instrument wash per console")
	var original_mask := camera.cull_mask
	for id in ["Falcon", "Kurnass", "Barak"]:
		interior.select_aircraft(id)
		camera.position.x += 1
		var previous_eye := lens.global_position
		optics.sync(camera, .1, true, .5, true)
		check(lens.global_position == (camera.position if id == "Kurnass" else previous_eye),
			id + ": only mirror-equipped jets track the eye with the rear camera")
		for side in ["Left", "Right"]:
			check(optics.get_node(side).is_visible_in_tree() == (id == "Kurnass"), id + ": mirror housing")
		if id != "Kurnass":
			check(rear.render_target_update_mode == SubViewport.UPDATE_DISABLED, id + ": rear feed off")
			check(washes[0].visible and goggles.visible, id + ": night optics still work")
	camera.position = Vector3.ZERO
	interior.select_aircraft("Kurnass")
	check(interior.dashboard != null and interior.dashboard.name == "Kurnass", "dashboard replaced")
	optics.sync(camera, 0.1, false, 1.0, false)
	check(scene.get_camera_3d() == camera and camera.cull_mask == original_mask, "pilot view intact")
	check(rear.find_world_3d() == scene.find_world_3d(), "mirrors see live scenery")
	for side in ["Left", "Right"]:
		var face: MeshInstance3D = optics.get_node(side + "/Glass")
		var finish := face.material_override as ShaderMaterial
		check(finish.get_shader_parameter("aft") == rear.get_texture(), side + " shares live feed")
	for mesh in interior.find_children("*", "MeshInstance3D", true, false):
		check((mesh.layers & lens.cull_mask) == 0, "no cockpit in rear camera: " + mesh.name)
		check((mesh.layers & camera.cull_mask) != 0, "cockpit remains visible")
	for wash in washes:
		check(not wash.visible, "wash off in daylight")
	if DisplayServer.get_name() != "headless":
		await check_render(camera, optics)

	interior.transform = Transform3D(Basis.from_euler(Vector3(.3, 1.2, -.8)), Vector3(3, 260, 900))
	camera.global_position = interior.to_global(Vector3(.02, -.01, 0))
	camera.rotation.y = -1.5
	optics.sync(camera, .01, true, 0.0, false)
	check(not lens.global_position.is_equal_approx(camera.global_position), "throttled rear feed")
	optics.sync(camera, 0.2, true, .35, true)
	check(lens.global_position.is_equal_approx(camera.global_position), "rear camera follows eye")
	check(lens.global_basis.z.is_equal_approx(-interior.global_basis.z), "looks aft during free look")
	check(lens.global_basis.y.is_equal_approx(interior.global_basis.y), "banks with the plane")
	check(goggles.visible, "NV enabled")
	var dim: float = washes[0].light_energy
	check(washes[0].visible and dim > 0, "dim wash")
	optics.sync(camera, 0.01, true, 1.0, false)
	check(not goggles.visible and washes[0].light_energy > dim, "bright wash without NV")
	optics.sync(camera, 0.01, true, 0.0, true)
	check(not washes[0].visible and goggles.visible, "NV independent of wash")
	optics.suspend()
	optics.suspend()
	check(not goggles.visible and not washes[0].is_visible_in_tree(), "no bleed into overlays")
	check(rear.render_target_update_mode == SubViewport.UPDATE_DISABLED, "no suspended renders")
	print("Cockpit optics: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func check_render(camera: Camera3D, optics: Node3D) -> void:
	# Two targets behind the pilot must appear on the corresponding mirrored side.
	for s in [-1, 1]:
		var target := MeshInstance3D.new()
		target.mesh = BoxMesh.new()
		target.scale = Vector3(3, 3, 1)
		target.position = Vector3(4 * s, 0, 8)
		var paint := StandardMaterial3D.new()
		paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		paint.albedo_color = Color.RED if s < 0 else Color.BLUE
		target.material_override = paint
		scene.add_child(target)
	for i in 5:
		optics.sync(camera, .1, false, 1.0, false)
		await RenderingServer.frame_post_draw
	var view := scene.get_texture().get_image()
	for side in ["Left", "Right"]:
		var glass: MeshInstance3D = optics.get_node(side + "/Glass")
		var uv := camera.unproject_position(glass.global_position) / scene.get_visible_rect().size
		var point := Vector2i(uv * Vector2(view.get_size()))
		var pixel := view.get_pixelv(point)
		check(pixel.r > pixel.b + .35 if side == "Left" else pixel.b > pixel.r + .35,
				side + " reflects rear target: " + str(pixel))
	optics.sync(camera, .1, true, 1.0, true)
	await RenderingServer.frame_post_draw
	var enhanced := scene.get_texture().get_image()
	var center := view.get_size() / 2
	var green := enhanced.get_pixelv(center)
	check(green.g > green.r and green.g > view.get_pixelv(center).g, "NV amplifies dark scenery")
