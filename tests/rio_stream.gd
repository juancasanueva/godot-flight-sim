extends SceneTree
## Cross each edge of the real pack with cached neighbours, without live HTTP.

const Geo := preload("res://scenery/rio/geo.gd")
const City := preload("res://scenery/rio/terrain/city.gd")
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
	var cache := Source.Cache.new("user://rio-test-%d" % Time.get_ticks_usec())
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
			var dem := stream._ground_key(tile)
			check(not Geo.TILES.has_point(Vector2i(dem.x, dem.y)), "No online overlays")
		check(stream._requests.has(key + Source.PHOTO), "Plan satellite coverage at %s" % key)
	var base := Vector3i(1559, 2316, 12) + Source.PHOTO
	var detail := Vector3i(6236, 9264, 14) + Source.PHOTO
	var events := []
	stream.source.received.connect(func(k, data): events.append([k, data]))
	cache.store(base, PackedByteArray([1]))
	cache.store(base + Source.PHOTO, PackedByteArray([2]))
	check(stream.source.request_tile(base) and events == [[base, PackedByteArray()]],
			"Neither USGS nor IGN photos can satisfy Rio cache requests")
	var jpeg := png.save_jpg_to_buffer()
	cache.store(stream.source._cache_key(detail), jpeg)
	check(stream.source.request_tile(detail) and events.back() == [detail, jpeg], "EOX cache hit")
	city.set_world_mode(2)
	var source := city.stream.source
	check(source.online and city.stream.covered(Vector3.ZERO), "Online honours bundled area")
	check(source._tile_url(base - Source.PHOTO).ends_with("/terrarium/12/1559/2316.png"), "Online terrain")
	var path := "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/"
	check(source._tile_url(base) == path + "12/2316/1559.jpg", "2016 base photo row before column")
	check(source._tile_url(detail) == path + "14/9264/6236.jpg", "2016 detail photo")
	city.set_world_mode(0)
	check(not city.stream, "Return to offline")
	city.free()
	quit(int(failed))
