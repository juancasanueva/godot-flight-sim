extends SceneTree
## Run with a renderer: an oblique flyby of overlapping NYC building parts.
## A mixed depth result changes with the camera, even at constant lighting.

func _initialize() -> void:
	if DisplayServer.get_name() == "headless":
		print("NYC facade pixel comparison requires a display")
		quit()
		return
	_test.call_deferred()


func _wall(width: float, seed: float, foot := NAN) -> MeshInstance3D:
	var mesh := QuadMesh.new()
	mesh.size = Vector2(width, 110)
	var arrays := mesh.get_mesh_arrays()
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var style := PackedVector2Array()
	for i in uv.size():
		uv[i] *= mesh.size
		if not is_nan(foot):
			uv[i].y = foot if arrays[Mesh.ARRAY_VERTEX][i].y < 0 else mesh.size.y
		style.append(Vector2(seed, mesh.size.y))
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_TEX_UV2] = style
	var node := MeshInstance3D.new()
	node.mesh = ArrayMesh.new()
	node.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://scenery/world/architecture.gdshader")
	mat.set_shader_parameter("avenues", true)
	node.material_override = mat
	node.position = Vector3(12520, 112, 13944)
	root.add_child(node)
	return node


func _sample() -> Image:
	await process_frame
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	var size := Vector2i.ONE * mini(48, image.get_height() / 10)
	return image.get_region(Rect2i((image.get_size() - size) / 2, size))


func _test() -> void:
	# TAA would blend the comparison frames together.
	root.use_taa = false
	var camera := Camera3D.new()
	camera.near = 0.045
	camera.far = 60000.0
	root.add_child(camera)
	root.add_child(DirectionalLight3D.new())
	var a := _wall(78, -0.003845)
	var b := _wall(90, -0.714767)
	for i in 8:
		camera.position = a.position + Vector3(120.0 + i * 0.42, 3.8, 84.5)
		camera.look_at(a.position)
		a.visible = false
		var reference := await _sample()
		a.visible = true
		var both := await _sample()
		b.visible = false
		var other := await _sample()
		b.visible = true
		if reference.get_data() == other.get_data():
			push_error("Expected two distinct facade finishes")
			quit(1)
			return
		if reference.get_data() != both.get_data():
			push_error("Facade changed when a coplanar part was added at frame %d" % i)
			quit(1)
			return
	# A buried edge can bridge a dip, but an elevated section must leave
	# the opening beneath it clear. Look five metres below the wall.
	a.visible = false
	b.visible = false
	camera.position = a.position + Vector3(0, -60, 20)
	camera.rotation = Vector3.ZERO
	# Keep the original bounds in view, before the shader extends the base.
	camera.fov = 50
	var empty := await _sample()
	for foot in [0.0, -1.0]:
		var wall := _wall(10, -0.5, foot)
		wall.material_override.set_shader_parameter("paris", true)
		var covered := (await _sample()).get_data() != empty.get_data()
		if covered != (foot < 0):
			push_error("Unexpected wall below Paris foundation with foot %s" % foot)
			quit(1)
			return
		wall.visible = false
	print("NYC facade flyby: OK")
	quit()
