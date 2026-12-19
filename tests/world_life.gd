extends SceneTree
## Mixed vector tile through simulated HTTP completion and replay from disk.

const Stream := preload("res://scenery/world/stream.gd")
const Vectors := preload("res://scenery/world/vectors.gd")
const Cache := preload("res://scenery/world/cache.gd")
const TILE := Vector3i(2685,6345,14)
const PHOTO := TILE + Stream.Source.PHOTO
const GROUND := Vector3i(671,1586,12)
const SIDE := 1932.0
const FAR := Vector3i(3000,6600,14)
var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func field(tag: int, data: PackedByteArray) -> PackedByteArray:
	return PackedByteArray([tag, data.size()]) + data


func piece(name: String, kind: int, label: String, geometry: Array) -> PackedByteArray:
	var tags := field(18, PackedByteArray([0,0]))
	var feature := tags + PackedByteArray([24,kind]) + field(34, PackedByteArray(geometry))
	var layer := field(10, name.to_ascii_buffer()) + field(18, feature)
	layer += field(26, "class".to_ascii_buffer()) + field(34, field(10, label.to_ascii_buffer()))
	return field(26, layer + PackedByteArray([40,64,120,2]))


func limits(road: PackedByteArray, park: PackedByteArray, flat: Callable) -> void:
	var vectors := Vectors.new()
	var grid := PackedByteArray()
	for i in 64:
		grid += piece("transportation", 2, "motorway", [9,0,i*2,10,120,0])
	for i in 60:
		grid += piece("transportation", 2, "primary", [9,i*2,0,10,0,120])
	check(vectors.build(grid, SIDE, flat), "Dense grid")
	var tile := Node3D.new()
	vectors.streets.mount(tile)
	check(vectors.arrays[Mesh.ARRAY_VERTEX].size() == Vectors.ROAD_BUDGET
			and tile.get_node("Traffic").multimesh.instance_count <= 192
			and tile.get_node("Streetlights").multimesh.instance_count <= 640, "Bound tile resources")
	tile.free()
	check(not vectors.build(road.slice(0,-2), SIDE, flat) and not vectors.canopy
			and not vectors.streets and vectors.arrays.is_empty(), "Reject bad primary data")
	check(vectors.build(park, SIDE, flat) and vectors.arrays.is_empty()
			and vectors.canopy.build(null, flat, TILE) != null, "Park without architecture")
	var broken := piece("park", 3, "park", [9,1,1,26])
	check(vectors.build(broken + road, SIDE, flat) and not vectors.canopy
			and vectors.streets and not vectors.arrays.is_empty(), "Invalid vegetation preserves roads")


func settle(stream: Stream, position: Vector3) -> void:
	for i in 300:
		stream.update(position, position, 0)
		if not stream._job and stream._ready_bytes.is_empty():
			return
		await process_frame
	check(false, "Timed out publishing tile")


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var road := piece("transportation", 2, "motorway", [9,0,20,18,40,0,80,40])
	var tee := piece("transportation", 2, "primary", [9,40,20,10,0,80])
	var park := piece("park", 3, "park", [9,80,0,26,40,0,0,120,39,0,15])
	var wood := piece("landcover", 3, "wood", [9,0,0,26,60,0,0,120,59,0,15])
	var water := piece("water", 3, "lake", [9,80,50,26,30,0,0,20,29,0,15])
	var runway := piece("aeroway", 2, "runway", [9,0,110,10,120,0])
	var building := piece("building", 3, "residential", [9,20,20,26,10,0,0,10,9,0,15])
	var flat := func(_x, _z): return 91.0
	limits(road, park, flat)
	var image := Image.create_empty(256,256,false,Image.FORMAT_RGB8)
	image.fill(Color8(128,91,0))
	var dem := image.save_png_to_buffer()
	image.fill(Color8(25,82,39))
	var fixtures := {GROUND:dem, PHOTO:image.save_jpg_to_buffer(), TILE:wood + road + park + water + runway + building + tee}
	var cache := Cache.new("user://life-%d" % Time.get_ticks_usec())
	var counts := []
	for live in [true, false]:
		var stream := Stream.new(Vector2.ZERO, SIDE * 4, flat, live)
		root.add_child(stream)
		stream.source._cache = cache
		var origin := stream._corner(TILE)
		var position := Vector3(origin.x + 250,95,origin.y + 250)
		stream._next_request = 9223372036854775807
		stream._last_focus = [TILE,TILE,0]
		stream._plan(TILE,TILE,0)
		stream.sync_streets(18.0,0.65,0.25)
		var order := [GROUND,PHOTO,TILE] if live else [GROUND,TILE,PHOTO]
		for key in order:
			if live:
				var http := HTTPRequest.new()
				http.body_size_limit = 512 * 1024
				stream.source.add_child(http)
				stream.source._complete(HTTPRequest.RESULT_SUCCESS,200,[],fixtures[key],http,key,"fixture")
			else:
				check(stream.source.request_tile(key), "Cache accepted")
			check(cache.read(key) == fixtures[key] and stream._ready_bytes.has(key), "Unchanged tile bytes")
			await settle(stream, position)
		var tile: Node3D = stream.resident[TILE]
		var count := 0
		for stand in tile.get_node("Trees").get_children():
			count += stand.multimesh.visible_instance_count
		counts.append(count)
		var lights: MultiMeshInstance3D = tile.get_node("Streetlights")
		var cars: MultiMeshInstance3D = tile.get_node("Traffic")
		var paint: ShaderMaterial = cars.material_override
		check(lights.visible and paint.get_shader_parameter("elapsed") == 18.0
				and paint.get_shader_parameter("night") == 0.25, "Inherit dusk and clock at publication")
		stream.sync_streets(3.0,0,0)
		check(not lights.visible and paint.get_shader_parameter("elapsed") == 3.0
				and paint.get_shader_parameter("night") == 0.0, "Day and rewind")
		var arrays := cars.multimesh.mesh.surface_get_arrays(0)
		var front := false
		var rear := false
		for i in arrays[Mesh.ARRAY_VERTEX].size():
			var c: Color = arrays[Mesh.ARRAY_COLOR][i]
			var p: Vector3 = arrays[Mesh.ARRAY_VERTEX][i]
			if c.a < 0.25:
				front = front or (p.z < 0 and c.g > 0.8)
				rear = rear or (p.z > 0 and c.g < 0.03)
		check(front and rear, "Headlight and taillight markers")
		stream._plan(FAR,FAR,0)
		await process_frame
		check(not is_instance_valid(tile) and stream._pages.is_empty() and stream._groves.is_empty()
				and stream._streets.is_empty() and stream._waiting_cover.is_empty(), "Full eviction")
		stream._plan(TILE,TILE,0)
		for key in [GROUND,TILE]:
			stream.source.received.emit(key, fixtures[key])
			await settle(stream, position)
		stream._build(PHOTO, fixtures[PHOTO])
		var away := TILE + Vector3i(2,0,0)
		stream._plan(away,away,0)
		stream._plan(TILE,TILE,0)
		await settle(stream, position)
		check(stream._pages[GROUND].previews.size() == 1 and stream._groves.is_empty(), "No late resurrection")
		stream.source.received.emit(TILE, fixtures[TILE])
		await settle(stream, position)
		check(stream.resident[TILE].has_node("Trees") and stream._waiting_cover.is_empty(), "Reuse late photo")
		stream.free()
	check(counts[0] > 0 and counts[0] == counts[1], "Same trees in either arrival order")
	for key in fixtures:
		cache.invalidate(key)
	DirAccess.remove_absolute(cache._directory)
	print("Streamed and cached tree counts: ", counts)
	quit(int(failed))
