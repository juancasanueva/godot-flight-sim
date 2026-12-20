extends SceneTree
## Exercise the same tile-local path and clock interfaces as the vector stream.

const Streets := preload("res://scenery/world/streets.gd")
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func road(streets: Streets, start: Vector2, step: Vector2, count: int, radius: float) -> void:
	streets.begin_path()
	for i in count:
		var p := start + step * i
		var q := p + step
		streets.record(p, q, radius, 10.0 + p.x / 100, 10.0 + q.x / 100)


func check_junction() -> void:
	var streets := Streets.new()
	road(streets, Vector2(0, 40), Vector2(20, 0), 4, 5)
	road(streets, Vector2(40, 40), Vector2(0, 20), 2, 3)
	var tile := Node3D.new()
	streets.mount(tile)
	var lights: MultiMeshInstance3D = tile.get_node("Streetlights")
	check(lights.multimesh.instance_count == 4, "Three street lamps plus a glow at the T-junction")
	tile.free()


func check_dense_tile() -> void:
	var streets := Streets.new()
	for i in 64:
		road(streets, Vector2(0, i * 30), Vector2(20, 0), 20, 6.5)
	var tile := Node3D.new()
	streets.mount(tile)
	var traffic: MultiMeshInstance3D = tile.get_node("Traffic")
	var lamps: MultiMeshInstance3D = tile.get_node("Streetlights")
	check(tile.get_child_count() == 2, "One batch per effect, not per road")
	check(traffic.multimesh.instance_count == Streets.MAX_CARS, "Bounded highway traffic")
	check(lamps.multimesh.instance_count == Streets.MAX_LAMPS, "Bounded highway lighting")
	tile.free()


func check_traffic() -> void:
	var streets := Streets.new()
	road(streets, Vector2(0, 80), Vector2(20, 0), 20, 5)
	var tile := Node3D.new()
	streets.mount(tile)
	var traffic: MultiMeshInstance3D = tile.get_node("Traffic")
	var lights: MultiMeshInstance3D = tile.get_node("Streetlights")
	var paint: ShaderMaterial = traffic.material_override
	check(paint.shader == preload("res://scenery/terrain/motorway.gdshader"), "Moving lights shader")
	check(traffic.multimesh.instance_count == 16, "Two 200 m segments at 48 m spacing in both directions")
	check(lights.multimesh.instance_count == 11, "Regular lamp spacing across segment boundaries")
	var routes: ImageTexture = paint.get_shader_parameter("routes")
	check(routes.get_width() == 17 and routes.get_height() > 0, "Route atlas")
	# Dummy rendering drops instance data and texture contents.
	if DisplayServer.get_name() != "headless":
		var image := routes.get_image()
		for x in image.get_width():
			var p := image.get_pixel(x, 0)
			check(absf(p.g - 10.0 - p.r / 100) < 0.1 and is_equal_approx(p.b, 80), "Draped lane")
		var speeds := Vector2.ZERO
		for i in traffic.multimesh.instance_count:
			var lane := traffic.multimesh.get_instance_custom_data(i)
			speeds.x = minf(speeds.x, lane.b)
			speeds.y = maxf(speeds.y, lane.b)
			check(lane.a * lane.b > 0.0, "Opposite lanes must be separated")
		check(speeds.x < 0 and speeds.y > 0, "Opposing traffic")
	streets.sync(12.0, 0.0)
	check(not lights.visible and traffic.visible, "Daytime traffic without street lighting")
	streets.sync(13.0, 0.75)
	check(lights.visible and lights.material_override.get_shader_parameter("night") == 0.75,
			"Street lamps at dusk")
	check(paint.get_shader_parameter("night") == 0.75 and paint.get_shader_parameter("elapsed") == 13.0,
			"Traffic clock and head/tail lights at dusk")
	tile.free()


func road_strip(local: bool) -> MeshInstance3D:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for uv in [Vector2(-4, 0), Vector2(4, 0), Vector2(-4, 76),
			Vector2(-4, 76), Vector2(4, 0), Vector2(4, 76)]:
		surface.set_normal(Vector3.UP)
		surface.set_uv(uv)
		surface.set_uv2(Vector2(4, 10) if local else Vector2.ZERO)
		surface.add_vertex(Vector3(uv.y - 38, 0, -uv.x))
	var road := MeshInstance3D.new()
	road.mesh = surface.commit()
	var paint := ShaderMaterial.new()
	paint.shader = (preload("res://scenery/region/roads.gdshader") if local
			else preload("res://scenery/world/architecture.gdshader"))
	paint.set_shader_parameter("night", 1.0)
	road.material_override = paint
	return road


func render_lighting() -> void:
	# A fixed orthographic footprint exposes any distance-driven halo growth.
	var screen := SubViewport.new()
	screen.size = Vector2i(384, 192)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	var camera := Camera3D.new()
	camera.set_orthogonal(48, 0.1, 6000)
	camera.rotation.x = -PI / 2
	camera.environment = Environment.new()
	camera.environment.background_mode = Environment.BG_COLOR
	camera.environment.background_color = Color.BLACK
	screen.add_child(camera)
	var streets := Streets.new()
	road(streets, Vector2(-38, 0), Vector2(19, 0), 4, 2.4)
	road(streets, Vector2.ZERO, Vector2(0, 8), 1, 2.4)
	var tile := Node3D.new()
	screen.add_child(tile)
	streets.mount(tile)
	streets.sync(0, 1)
	var brightness: Array[float] = []
	for altitude in [120, 800, 4000]:
		camera.position.y = altitude
		await RenderingServer.frame_post_draw
		var image := screen.get_texture().get_image()
		var light := 0.0
		for x in image.get_width():
			for y in image.get_height():
				light += image.get_pixel(x, y).r
		brightness.append(light)
	check(brightness[0] > 0 and brightness[0] < 100, "Small visible bulbs and a restrained intersection")
	check(brightness[1] > 0 and brightness[1] < brightness[0], "Lamp glow fades with range")
	check(brightness[2] == 0, "No floating lights or junction haze from altitude")
	# Sample the same fixture in two neighbourhoods with the camera following.
	camera.position.y = 120
	var tones: Array[Color] = []
	for offset in [0, 115]:
		camera.position.x = offset
		tile.position.x = offset
		await RenderingServer.frame_post_draw
		var image := screen.get_texture().get_image()
		var bulb := Color.BLACK
		for x in range(75, 85):
			for y in range(82, 110):
				var sample := image.get_pixel(x, y)
				if sample.r > bulb.r:
					bulb = sample
		tones.append(bulb)
	check(tones[0].r > tones[0].b * 1.4 and tones[1].b > tones[1].r * 0.8, "Amber and soft white districts")
	streets.sync(0, 0)
	await compare_pavement(screen, camera)
	screen.free()


func compare_pavement(screen: SubViewport, camera: Camera3D) -> void:
	camera.position = Vector3(0, 4000, 0)
	# Two metres per pixel: compare road lighting, not close-up lane paint.
	camera.set_orthogonal(384, 0.1, 6000)
	var local := road_strip(true)
	var streamed := road_strip(false)
	local.position.z = -8
	streamed.position.z = 8
	screen.add_child(local)
	screen.add_child(streamed)
	await RenderingServer.frame_post_draw
	var frame := screen.get_texture().get_image()
	# Compare the two 76 m strips over a full period, not individual lamps:
	# they alternate sides at the same spacing but have different offsets.
	var bay := Vector3.ZERO
	var world := Vector3.ZERO
	for x in range(173, 211):
		for y in range(-2, 2):
			var a := frame.get_pixel(x, 92 + y)
			var b := frame.get_pixel(x, 100 + y)
			bay += Vector3(a.r, a.g, a.b)
			world += Vector3(b.r, b.g, b.b)
	check(bay.length() > 0 and world.distance_to(bay) < bay.length() * 0.1,
			"Distant pavement matches Bay road brightness and colour")
	print("Distant pavement: ", bay, " / ", world)


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var tile := Node3D.new()
	var streets := Streets.new()
	road(streets, Vector2.ZERO, Vector2(20, 0), 12, 1.5)
	streets.mount(tile)
	check(tile.get_child_count() == 0, "No lamps or cars on tracks")
	tile.free()
	check_junction()
	check_dense_tile()
	check_traffic()
	if DisplayServer.get_name() != "headless":
		await render_lighting()
	quit(1 if failed else 0)
