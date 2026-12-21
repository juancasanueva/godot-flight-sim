extends SceneTree
## Top-down projections keep the road footprint identical with and without relief.
## Check the real draw calls, including the interiors of triangles and rounded ends.
const Bay := preload("res://scenery/bay.gd")
const ALAMO := Vector2(3978.893, 4810.654)
const MARIN := Vector2(-5512.74, -16793.56)
const SOUTH := Vector2(13356.22, 28515.81)
var failed := false
var bay := Bay.new()
var camera := Camera3D.new()
var terrain: Array[MeshInstance3D] = []
var roads_only: Array[Node3D] = []


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func run() -> void:
	root.use_taa = false
	root.add_child(bay)
	bay.set_process(false)
	for node in bay.get_children():
		if node is MeshInstance3D and node.mesh is PlaneMesh and node.mesh.material in [bay.ground, bay.peninsula]:
			terrain.append(node)
		elif node is Node3D:
			node.visible = node.get_meta("district", "") in ["Street", "StreetFar"]
			if node.visible:
				roads_only.append(node)
	var roads := bay._region._roads
	var materials := [bay.street, roads._asphalt]
	for cell in [Vector2i(6, 2), Vector2i(25, 49), Vector2i(12, 21)]:
		var parent := Node3D.new()
		root.add_child(parent)
		roads_only.append(parent)
		var data = roads.build(cell, bay.height_at)
		roads.mount(parent, data)
		var arrays: Array = parent.get_node("Roads").mesh.surface_get_arrays(0)
		var offsets: PackedFloat32Array = arrays[Mesh.ARRAY_CUSTOM0]
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		check(offsets.size() == points.size(), "Missing lift on road edges or caps")
		for i in offsets.size():
			var p := points[i]
			if offsets[i] < 0.18 or offsets[i] > 0.32 or absf(p.y - bay.height_at(p.x, p.z) - offsets[i]) > 0.002:
				check(false, "Pavement must keep its original crossing offset at %s" % p)
				break
		materials.append(parent.get_node("Traffic").material_override)
		parent.get_node("Traffic").visible = false
	bay.set_quality(0)
	var focus := Vector3(ALAMO.x, 700.0, ALAMO.y)
	bay.set_aircraft_focus(focus)
	for mat in materials:
		check(mat.get_shader_parameter("south") == bay.peninsula.get_shader_parameter("south"), "Peninsula DEM")
		for param in ["relief", "gate", "lod_limits", "aircraft_limits", "city_bounds", "aircraft_focus", "aircraft_scale"]:
			check(mat.get_shader_parameter(param) == bay.ground.get_shader_parameter(param),
				"%s must follow ground %s" % [mat.shader.resource_path, param])
	if DisplayServer.get_name() != "headless":
		root.add_child(camera)
		camera.set_orthogonal(110, 0.1, 15000.0)
		camera.rotation.x = -PI / 2
		camera.environment = Environment.new()
		camera.environment.background_mode = Environment.BG_COLOR
		camera.environment.background_color = Color.GREEN
		camera.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		camera.environment.ambient_light_color = Color.WHITE
		await compare(ALAMO, 4000, focus)
		await compare(ALAMO, 2700)
		await compare(ALAMO, 4000)
		await compare(MARIN, 220)
		await compare(SOUTH, 450)
		camera.size = 1000
		await compare(Vector2(730, 1150), 310)
	else:
		camera.free()
	bay.free()
	quit(int(failed))


func compare(site: Vector2, height: float, focus := Vector3.ONE * 100000.0) -> void:
	camera.position = Vector3(site.x, height, site.y)
	bay.set_aircraft_focus(focus)
	bay._tiles.update(camera.position, focus, bay._aircraft_scale)
	for node in terrain:
		node.visible = false
	await RenderingServer.frame_post_draw
	var reference := root.get_texture().get_image()
	for node in terrain:
		node.visible = true
	await RenderingServer.frame_post_draw
	var actual := root.get_texture().get_image()
	for node in roads_only:
		node.visible = false
	await RenderingServer.frame_post_draw
	var ground := root.get_texture().get_image()
	for node in roads_only:
		node.visible = true
	var samples := 0
	var buried := 0
	for y in reference.get_height():
		for x in reference.get_width():
			var road := reference.get_pixel(x, y)
			if road.g > road.r + 0.25:
				continue
			samples += 1
			# At overlaps, a draw-order change between two strips isn't a hole.
			var pixel := actual.get_pixel(x, y)
			if pixel != road and pixel == ground.get_pixel(x, y):
				buried += 1
	print(site, " at ", height, " m: ", buried, " / ", samples, " road pixels occluded")
	check(samples > 1000 and buried == 0, "Road disappeared under relief at %s" % site)
