extends SceneTree
## Exercise real cache reads, worker builds and flight without live HTTP.

const Cache := preload("res://scenery/world/cache.gd")
const World := preload("res://flight/gunnery/world.gd")
const EAST := Vector3i(658, 1582, 12)
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _run() -> void:
	var game = load("res://flight.tscn").instantiate()
	game.settings.path = "user://world-test-%d.json" % Time.get_ticks_usec()
	root.add_child(game)
	await process_frame
	var bay = game.bay
	var menu = game.settings
	var original: float = bay.height_at(-1000,-2200)
	check(bay.stream == null, "Default Bay flight stays offline")
	menu.open()
	menu.focus = menu.WORLD
	menu.change(-1)
	check(menu.values[menu.WORLD] == 2 and bay.stream == null, "No downloads during preview")
	menu.done(false)
	menu.open()
	menu.focus = menu.WORLD
	menu.change(1)
	menu.done(true)
	bay.set_world_mode(0)
	menu.restore()
	check(bay.stream != null and not bay.stream.source.online, "Apply cache-only mode")

	var size: float = 256 * bay.PIXEL
	var edge: Vector2 = -bay.ORIGIN + Vector2.ONE * bay.PIXEL * .5 + Vector2(5,2) * size
	var position := Vector3(edge.x + 500, 1750, edge.y + 500)
	var stream = bay.stream
	check(stream.key_at(position, 12) == EAST, "Outer tile coordinates")
	check(stream.key_at(Vector3.ZERO, 12) == Vector3i(654,1582,12), "Golden Gate projection")
	check(stream.key_at(position, 14) == Vector3i(2632,6328,14), "Vector subdivision")
	var cache := Cache.new("user://fixture-%d" % Time.get_ticks_usec())
	stream.source._cache = cache
	var png := Image.create_empty(256,256,false,Image.FORMAT_RGB8)
	png.fill(Color8(132, 176, 0)) # 1200 m mountain
	cache.store(EAST, png.save_png_to_buffer())
	# Transportation layer, one primary road from (10,10) to (30,10).
	var feature := PackedByteArray([18,2,0,0,24,2,34,6,9,20,20,10,40,0])
	var layer := PackedByteArray([10,14]) + "transportation".to_ascii_buffer()
	layer += PackedByteArray([18,feature.size()]) + feature + PackedByteArray([26,5]) + "class".to_ascii_buffer()
	layer += PackedByteArray([34,9,10,7]) + "primary".to_ascii_buffer() + PackedByteArray([40,100,120,2])
	var vector := Vector3i(2632,6328,14)
	cache.store(vector, PackedByteArray([26,layer.size()]) + layer)
	var photo := Vector3i(EAST.x, EAST.y, 112)
	var inset := Vector3i(vector.x, vector.y, 114)
	png.fill(Color8(72, 92, 54))
	cache.store(photo, png.save_jpg_to_buffer())
	cache.store(inset, png.save_jpg_to_buffer())

	game.start(0, game.FLYING)
	game.plane.position = Vector3(22000,1750,1000)
	await physics_frame
	await physics_frame
	check(game.state == game.FLYING, "Pass previous flight limit")
	game.plane.position = position
	game.place_jet()
	for i in 500:
		await process_frame
		if stream.resident.has(vector) and stream.resident[EAST].material_override.get_shader_parameter("detail_mask") == 1:
			break
	check(stream.resident.has(vector) and stream.get_child_count() >= 3, "Road and mountain rendered")
	var land: ShaderMaterial = stream.resident[EAST].material_override
	check(land.get_shader_parameter("has_base") == true and land.get_shader_parameter("detail_mask") == 1,
			"Cached USGS imagery applied to the correct terrain and quadrant")
	var architecture = stream.resident[vector].material_override
	check(architecture is ShaderMaterial and architecture.shader.resource_path.ends_with("architecture.gdshader"),
			"Detailed surfaces use the architecture shader")
	check(bay.height_at(position.x,position.z) == 1200, "Flight samples streamed mountain")
	check(game.state == game.FLYING and game.plane.position.distance_to(position) > 0, "Flight resumes over cached tile")
	check(is_equal_approx(original, bay.height_at(-1000,-2200)), "Preserve the Bay")
	check(absf(bay.height_at(edge.x-.1, edge.y+size*.5) - bay.height_at(edge.x+.1, edge.y+size*.5)) < 3, "Stitch eastern seam")
	if DisplayServer.get_name() != "headless" and OS.has_environment("BAY_CAPTURE"):
		game.camera.look_at(position + Vector3(800,-550,500))
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(OS.get_environment("BAY_CAPTURE").path_join("world.png"))
	var hit := World.trace(game, position, position - Vector3.UP*600)
	check(hit.get("surface") == "ground", "Terrain hit above old height ceiling")
	game.plane.position = Vector3(position.x,1199,position.z)
	await physics_frame
	await physics_frame
	check(game.state == game.CRASH, "Mountain contact")

	game.start(0,game.FLYING)
	game.plane.position = Vector3(350000,2000,350000)
	game.place_jet()
	for i in 6:
		await process_frame
	check(not stream.resident.has(EAST) and not stream.resident.has(vector), "Evict distant terrain and roads")
	check(game.plane.position == Vector3(350000,2000,350000), "Do not fly through missing tiles")
	game.plane.position = Vector3(0,5900,0)
	await physics_frame
	await physics_frame
	check(game.state == game.LIMIT, "Keep altitude limit")
	bay.set_world_mode(0)
	check(bay.stream == null and bay.height_at(position.x, position.z) == 0, "Restore local bounds")
	cache.invalidate(EAST)
	cache.invalidate(vector)
	cache.invalidate(photo)
	cache.invalidate(inset)
	DirAccess.remove_absolute(cache._directory)
	DirAccess.remove_absolute(menu.path)
	game.queue_free()
	await process_frame
	await process_frame
	print("World streaming: ", "FAILED" if failed else "OK")
	quit(int(failed))
