extends SceneTree
## Cross each edge of the real pack with cached neighbours, without live HTTP.

const Geo := preload("res://scenery/paris/geo.gd")
const City := preload("res://scenery/paris/terrain/city.gd")
const Source := preload("res://scenery/world/source.gd")
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _run() -> void:
	var city := City.new()
	root.add_child(city)
	city.set_world_mode(1)
	var stream := city.stream
	check(not stream.source.online, "Cache mode")
	check(city.facades.shader.resource_path == "res://scenery/paris/terrain/facades.gdshader", "Paris zinc roofs offline")
	check(stream._material.get_shader_parameter("paris") == true, "Paris finish continues online")
	var cache := Source.Cache.new("user://paris-test-%d" % Time.get_ticks_usec())
	stream.source._cache = cache
	var png := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	png.fill(Color8(128, 85, 0))
	for normal in [Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK]:
		var edge: Vector3 = normal * Geo.BOUNDS.end.x + normal.cross(Vector3.UP) * 500
		var camera: Vector3 = edge + normal * 500
		var key := stream.key_at(camera, 12)
		check(not stream.covered(camera), "Missing outer tile")
		cache.store(key, png.save_png_to_buffer())
		for frame in 500:
			stream.update(camera, camera, 1)
			if stream.covered(camera):
				break
			await process_frame
		check(is_equal_approx(city.height_at(camera.x, camera.z), 85), "Worker publication at %s" % key)
		var inside: Vector3 = edge - normal * 0.1
		var outside: Vector3 = edge + normal * 0.1
		check(absf(city.height_at(inside.x, inside.z) - city.height_at(outside.x, outside.z)) < 2, "Seam at %s" % key)
		for tile in stream.resident:
			check(not Geo.TILES.has_point(Vector2i(tile.x, tile.y)), "No online overlays")
	# A USGS tile at the same XYZ must not satisfy a Paris request. Cache
	# hits emit synchronously and always carry the original stream address.
	var photo := Vector3i(2079, 1409, 12) + Source.PHOTO
	var events := []
	stream.source.received.connect(func(k, data): events.append([k, data]))
	cache.store(photo, PackedByteArray([1]))
	check(stream.source.request_tile(photo), "Cache request accepted")
	check(events == [[photo, PackedByteArray()]], "USGS tile ignored")
	var detail := Vector3i(8316, 5636, 14) + Source.PHOTO
	var jpeg := png.save_jpg_to_buffer()
	cache.store(stream.source._cache_key(detail), jpeg)
	check(stream.source.request_tile(detail) and events.back() == [detail, jpeg], "IGN cache hit")
	city.set_world_mode(2)
	var source := city.stream.source
	check(source.online and city.stream.covered(Vector3.ZERO), "Online honours bundled area")
	var url := source._tile_url(photo)
	check(url.begins_with("https://data.geopf.fr/wmts?") and url.ends_with("TILEMATRIX=12&TILECOL=2079&TILEROW=1409"), "IGN base")
	check(source._tile_url(detail).ends_with("TILEMATRIX=14&TILECOL=8316&TILEROW=5636"), "IGN detail")
	var us := Source.new()
	check(us._tile_url(photo).begins_with("https://basemap.nationalmap.gov/"), "US destination unchanged")
	us.free()
	city.set_world_mode(0)
	check(not city.stream, "Return to offline")
	city.free()
	quit(int(failed))
