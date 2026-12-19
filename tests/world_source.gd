extends SceneTree

const DEM := Vector3i(655, 1581, 12)
const VECTOR := Vector3i(2622, 6325, 14)
const PLANET := "https://tiles.openfreemap.org/planet"
const TEMPLATE := PLANET + "/20261212_001/{z}/{x}/{y}.pbf"

class FakeSource extends "res://scenery/world/source.gd":
	var requests := {}
	var reject := false

	func _start(http: HTTPRequest, url: String) -> Error:
		requests[url] = http
		if reject:
			return ERR_CANT_CONNECT
		return OK

	func reply(url: String, data: PackedByteArray, status := 200) -> void:
		var http: HTTPRequest = requests.get(url)
		if not http:
			push_error("Unexpected URL: " + url)
			get_tree().failed = true
			return
		requests.erase(url)
		http.request_completed.emit(HTTPRequest.RESULT_SUCCESS, status, [], data)

var failed := false
var events := []
var directory := "user://world-source-test-%d-%d" % [OS.get_process_id(), Time.get_ticks_usec()]


func _initialize() -> void:
	_run.call_deferred()


func _check(condition: bool, message: String) -> void:
	if not condition:
		push_error(message)
		failed = true


func _source() -> FakeSource:
	var source := FakeSource.new()
	source._cache = preload("res://scenery/world/cache.gd").new(directory, 8)
	root.add_child(source)
	source.received.connect(func(key, data): events.append([key, data]))
	events.clear()
	return source


func _run() -> void:
	var data := PackedByteArray([10, 2, 13, 0])
	var source := _source()
	_check(source.request_tile(DEM) and source.requests.is_empty(), "Offline miss contacted network")
	_check(events == [[DEM, PackedByteArray()]], "Missing offline completion")
	source.free()

	source = _source()
	source.online = true
	_check(source.requests.is_empty(), "Network access before demand")
	_check(source.request_tile(VECTOR) and not source.request_tile(VECTOR), "Duplicate request")
	_check(not source.request_tile(VECTOR + Vector3i.RIGHT), "Duplicate metadata lookup")
	_check(source.request_tile(DEM) and source.request_tile(DEM + Vector3i.RIGHT), "Missing DEM")
	_check(not source.request_tile(DEM + Vector3i.DOWN), "Exceeded connection limit")
	var metadata: HTTPRequest = source.requests.get(PLANET)
	_check(metadata != null and metadata.timeout > 0 and metadata.max_redirects == 0
			and metadata.body_size_limit > 0,
			"Unbounded TileJSON request")
	source.reply(PLANET, JSON.stringify({"tiles": [TEMPLATE]}).to_utf8_buffer())
	var terrain := "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/"
	source.reply(terrain + "655/1581.png", data)
	source.reply(PLANET + "/20261212_001/14/2622/6325.pbf", data.compress(FileAccess.COMPRESSION_GZIP))
	source.reply(terrain + "656/1581.png", data, 503)
	_check(events == [[DEM, data], [VECTOR, data], [DEM + Vector3i.RIGHT, PackedByteArray()]],
			"Incorrect out-of-order responses, decompression or HTTP failure")
	_check(not source.request_tile(DEM + Vector3i.RIGHT), "No retry cooldown")
	source.free()

	source = _source()
	_check(source.request_tile(VECTOR) and source.request_tile(DEM), "Cache hits rejected")
	_check(events == [[VECTOR, data], [DEM, data]] and source.requests.is_empty(),
			"Fresh offline source could not reload disk cache")
	source.invalidate(VECTOR)
	_check(not source.request_tile(VECTOR), "Bad decode did not enter cooldown")
	source.free()

	source = _source()
	source.online = true
	_check(source.request_tile(VECTOR), "Invalidated tile not retried on restart")
	var other_origin := TEMPLATE.replace(".org/", ".org.example/")
	source.reply(PLANET, JSON.stringify({"tiles": [other_origin]}).to_utf8_buffer())
	_check(events == [[VECTOR, PackedByteArray()]] and source.requests.is_empty(),
			"Followed untrusted TileJSON template")
	_check(not source.request_tile(VECTOR + Vector3i.RIGHT), "No metadata cooldown")
	source.reject = true
	_check(source.request_tile(DEM + Vector3i.DOWN) and events.size() == 2 and events.back()[1].is_empty(),
			"Immediate transport failure stranded a request")
	source.reply(terrain + "655/1580.png", data)
	_check(events.size() == 2, "Late transport signal completed the same request twice")
	source.free()

	source = _source()
	source.online = true
	for x in [656, 657]:
		_check(source.request_tile(Vector3i(x, 1581, 12)), "Failed to fetch replacement")
		source.reply(terrain + str(x) + "/1581.png", data)
	source.free()
	source = _source()
	_check(source.request_tile(DEM) and events == [[DEM, PackedByteArray()]], "Oldest not evicted")
	_check(source.request_tile(DEM + Vector3i.RIGHT) and events.back()[1] == data,
			"Newer tile missing after eviction")
	source.free()

	var aerial := "https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/"
	var photo := Vector3i(656, 1581, 112)
	var inset := Vector3i(2624, 6324, 114)
	source = _source()
	source.online = true
	_check(not source.request_tile(Vector3i(4096, 1581, 112)), "Validate real photo zoom")
	_check(source.request_tile(photo) and source.request_tile(inset), "Accept photo keys")
	_check(source.requests.has(aerial + "12/1581/656") and source.requests.has(aerial + "14/6324/2624"),
			"USGS URLs use row before column and do not alias terrain or vectors")
	if not failed:
		source.reply(aerial + "14/6324/2624", data)
		source.reply(aerial + "12/1581/656", data)
	source.free()
	source = _source()
	_check(source.request_tile(photo) and source.request_tile(inset)
			and events == [[photo, data], [inset, data]] and source.requests.is_empty(), "Offline photos")
	source.free()
	quit(1 if failed else 0)
