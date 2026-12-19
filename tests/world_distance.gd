extends SceneTree
## Stationary changes must resize the view without changing flight coverage.

const Stream := preload("res://scenery/world/stream.gd")
const Cache := preload("res://scenery/world/cache.gd")
const PHOTO := Stream.Source.PHOTO
const JET := Vector3i(2684, 6344, 14)
const CAMERA := Vector3i(3003, 6603, 14)
const OUTER := JET + Vector3i(7, 0, 0)
const WIDTH := 7728.0
const SCALES := [1.0, 1.5, 2.0, 3.0]
var failed := false


class FixtureSource extends "res://scenery/world/source.gd":
	var fixtures := {}
	var attempts := 0

	func _start(http: HTTPRequest, url: String) -> Error:
		attempts += 1
		if not fixtures.has(url):
			return ERR_CANT_CONNECT
		http.request_completed.emit(HTTPRequest.RESULT_SUCCESS, 200, [], fixtures[url])
		return OK


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _initialize() -> void:
	run.call_deferred()


func location(stream: Stream, key: Vector3i) -> Vector3:
	var p := stream._corner(key)
	return Vector3(p.x + 100, 120, p.y + 100)


func check_windows() -> void:
	var stream := Stream.new(Vector2.ZERO, WIDTH, Callable(), false)
	stream.source._cache = Cache.new("user://empty-%d" % Time.get_ticks_usec())
	root.add_child(stream)
	var camera := location(stream, CAMERA)
	var jet := location(stream, JET)
	for quality in 3:
		var diameters := [3, 5, 7, 9] if quality == 0 else [5, 7, 11, 15]
		var horizon := 2 * quality + 5
		# Check all 16 detail-tile offsets within a parent elevation tile.
		for x in 4:
			for z in 4:
				var offset := Vector3i(x, z, 0)
				for i in SCALES.size():
					var a := location(stream, JET + offset)
					var b := location(stream, CAMERA + offset)
					stream.update(b, a, quality, SCALES[i])
					var side: int = diameters[i]
					check(stream._requests.size() == 4 * (horizon * horizon + side * side),
							"Full imagery and vector coverage at offset %s" % offset)
		for i in SCALES.size():
			stream.update(camera, jet, quality, SCALES[i])
			var side: int = diameters[i]
			var count := 2 * (horizon * horizon + side * side)
			check(stream._wanted.size() == count and stream._requests.size() == 2 * count,
					"Both windows resize without growing the DEM horizon")
			var seen := {}
			for key: Vector3i in stream._wanted:
				if key.z == Stream.DETAIL:
					check(seen.has(stream._parent(key)), "Parent precedes detail")
				check(stream._requests.has(key + PHOTO), "Matching imagery")
				seen[key] = true
			for focus: Vector3i in [JET, CAMERA]:
				var edge := focus + Vector3i(side / 2, side / 2, 0)
				check(seen.has(edge) and not seen.has(edge + Vector3i.RIGHT), "Exact detail boundary")
			check(seen.keys()[0] == stream._parent(JET) and seen.keys()[1] == stream._parent(CAMERA),
					"Both ground tiles before detail")

	# With just the DEMs cached, a small cooldown table can recycle near
	# misses forever before accepting the last detail tile in a split view.
	var page := Stream.Aerial.new(WIDTH)
	for key: Vector3i in stream._wanted:
		if key.z == Stream.DEM:
			stream.resident[key] = null
			stream._terrain[key] = Stream.Terrain.new()
			stream._pages[key] = page
	var last: Vector3i = stream._requests.keys().back()
	stream.source._cache.store(last, PackedByteArray([1]))
	for i in stream._requests.size() / 4 + 1:
		stream._request()
		if stream._ready_bytes.has(last):
			break
	check(stream._ready_bytes.has(last), "Sparse cache reaches the outermost tile")
	stream.source._cache.invalidate(last)
	DirAccess.remove_absolute(stream.source._cache._directory)
	stream.free()


func fixtures(stream: Stream) -> Dictionary:
	var image := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	image.fill(Color8(128, 83, 0))
	var dem := image.save_png_to_buffer()
	image.fill(Color8(25, 82, 39))
	var inset := image.save_jpg_to_buffer()
	# One primary road with room for trees on both sides.
	var road := PackedByteArray([10,14]) + "transportation".to_ascii_buffer()
	road += PackedByteArray([18,14,18,2,0,0,24,2,34,6,9,20,20,10,40,0,26,5]) + "class".to_ascii_buffer()
	road += PackedByteArray([34,9,10,7]) + "primary".to_ascii_buffer() + PackedByteArray([40,100,120,2])
	var tile := PackedByteArray([26, road.size()]) + road
	return {stream._parent(JET): dem, stream._parent(OUTER): dem,
			JET: tile, OUTER: tile, JET + PHOTO: inset, OUTER + PHOTO: inset}


func load_tile(stream: Stream, key: Vector3i, scale: float) -> bool:
	var jet := location(stream, JET)
	for i in 500:
		stream._next_request = 0
		stream.update(jet, jet, 1, scale)
		if stream._groves.has(key) and stream._streets.has(key):
			return true
		await process_frame
	check(false, "Timed out publishing %s" % key)
	return false


func check_publication(online: bool, cache: Cache) -> void:
	var stream := Stream.new(Vector2.ZERO, WIDTH, Callable(), false)
	var source := FixtureSource.new()
	stream.source.free()
	stream.source = source
	source.received.connect(stream._receive)
	source.online = online
	source._cache = cache
	source._template = "fixture://{z}/{x}/{y}"
	stream.add_child(source)
	root.add_child(stream)
	var data := fixtures(stream)
	for key in data:
		source.fixtures[source._tile_url(key)] = data[key]
	stream.sync_streets(12.0, 0.0, 0.75)
	if await load_tile(stream, JET, 1.0):
		var fleet: MultiMeshInstance3D = stream.resident[JET].get_node("Traffic")
		check(fleet.visibility_range_end == 4000 and not stream._wanted.has(OUTER), "Normal range")
		var jet := location(stream, JET)
		for scale: float in [1.5, 2.0]:
			stream.update(jet, jet, 1, scale)
			check(fleet.visibility_range_end == 4000 * scale, "Stationary traffic range change")
		if await load_tile(stream, OUTER, 3.0):
			var outer: Node3D = stream.resident[OUTER]
			var ground := stream._parent(OUTER)
			var page: Stream.Aerial = stream._pages[ground]
			check(fleet.visibility_range_end == 12000 and outer.get_node("Traffic").visibility_range_end == 12000,
					"Existing and newly published traffic use the selected distance")
			check(outer.get_node("Streetlights").visible and outer.has_node("Trees")
					and page.has_photo(stream._cell(OUTER)), "Outer road, lamps, trees and detail photo")
			stream.update(jet, jet, 1)
			source.received.emit(OUTER, data[OUTER])
			await process_frame
			check(not is_instance_valid(outer) and not stream._groves.has(OUTER)
					and not stream._streets.has(OUTER) and not stream._ready_bytes.has(OUTER),
					"Contraction evicts outer geometry and rejects late responses")
			check(stream._terrain.has(ground) and page.previews.is_empty() and not page._detail,
					"Contraction frees whole distant insets without losing the underlying DEM")
			check(fleet.visibility_range_end == 4000, "Surviving traffic returns to Normal")
	check((source.attempts > 0) == online, "Cache-only replay never starts a download")
	stream.free()
	if not online:
		for key in data:
			cache.invalidate(key)
		DirAccess.remove_absolute(cache._directory)


func run() -> void:
	check_windows()
	var directory := "user://distance-%d" % Time.get_ticks_usec()
	await check_publication(true, Cache.new(directory))
	await check_publication(false, Cache.new(directory))
	print("Streamed scenery distance: ", "FAILED" if failed else "OK")
	quit(int(failed))
