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
	var tile: Node3D = stream.resident[vector]
	var trees := tile.get_node_or_null("Trees")
	var cars := tile.get_node_or_null("Traffic")
	var lamps := tile.get_node_or_null("Streetlights")
	check(trees != null and trees.get_child_count() > 0, "Green inset adds trees after vector publication")
	check(cars != null and lamps != null, "Traffic and lamps belong to the cached road")
	bay.set_traffic_time(23.5)
	bay.set_street_weather(0.75, 0.9)
	check(architecture.get_shader_parameter("wetness") == 0.75, "Rain reaches streamed pavement")
	if cars and lamps:
		check(is_equal_approx(cars.material_override.get_shader_parameter("elapsed"), 23.5), "Simulation time drives traffic")
		check(is_equal_approx(lamps.material_override.get_shader_parameter("night"), 0.9), "Night activates streetlights")
		bay.set_street_weather(0.0, 0.0)
		check(lamps.material_override.get_shader_parameter("night") == 0.0, "Daylight switches off streetlights")
	if trees:
		var stand: MultiMesh = trees.get_child(0).multimesh
		stream.update(position, position, 1)
		var nearby := stand.visible_instance_count
		stream.update(position + Vector3.UP * 4000, position, 1)
		check(stand.visible_instance_count < nearby, "Thin crowns at altitude without changing focus tile")
	# Keep the DEM and inset resident but drop just this vector. Re-entry
	# now has the photo first, with no second copy available on disk.
	cache.invalidate(inset)
	var away := position + Vector3.RIGHT * size * 0.75
	stream.update(away, away, 1)
	check(not stream.resident.has(vector) and land.get_shader_parameter("detail_mask") == 1, "Evict only vector detail")
	stream.update(position, position, 1)
	for i in 500:
		await process_frame
		if stream.resident.has(vector):
			break
	check(not is_instance_valid(tile) and stream.resident.has(vector) and stream.resident[vector].has_node("Trees"),
			"Reuse resident photo after road, light, car and tree eviction")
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
	game.set_physics_process(false)
	check_ceiling(game, menu.FlightMode.RATE)
	bay.set_world_mode(0)
	check(bay.stream == null and bay.height_at(position.x, position.z) == 0, "Restore local bounds")
	check_ceiling(game, menu.FlightMode.LEVEL)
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


func check_ceiling(game: Node, mode: int) -> void:
	game.settings.values[game.settings.FLIGHT_CONTROLS] = mode
	game.start(0, game.FLYING)
	var plane = game.plane
	plane.position = Vector3(0, 5790, 0)
	plane.pitch = .45
	# Keep pulling after reaching the ceiling, then turn and push over.
	game.pad.axes.assign({JOY_AXIS_LEFT_Y: 1.0})
	for tick in 60:
		game._physics_process(1.0 / 60)
	check(game.state == game.FLYING and plane.position.y == 5800, "Keep flying at the ceiling")
	check(is_zero_approx(plane.pitch) and is_zero_approx(plane.climb), "Level nose and momentum")
	var level: Vector3 = plane.position
	var course: float = plane.yaw
	game.pad.axes.assign({JOY_AXIS_LEFT_X: 1.0})
	for tick in 30:
		game._physics_process(1.0 / 60)
	check(plane.position.y == 5800 and level.distance_to(plane.position) > 70, "Continue forward on release")
	check(plane.yaw != course, "Turn at the ceiling")
	game.pad.axes.assign({JOY_AXIS_LEFT_Y: -1.0})
	for tick in 20:
		game._physics_process(1.0 / 60)
	game.pad.axes.clear()
	check(plane.position.y < 5800 and plane.climb < 0, "Descend from the ceiling without a restart")
