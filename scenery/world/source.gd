extends Node
## One source per mode. Accepted requests emit once, including synchronous cache hits.

signal received(key: Vector3i, data: PackedByteArray)

const Cache := preload("res://scenery/world/cache.gd")
const PLANET := "https://tiles.openfreemap.org/planet"
const TERRARIUM := "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/%d/%d.png"
const IMAGERY := "https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/%d/%d/%d"
const EOX := "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/%d/%d/%d.jpg"
const IGN := "https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0" + \
	"&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&STYLE=normal&TILEMATRIXSET=PM&FORMAT=image/jpeg" + \
	"&TILEMATRIX=%d&TILECOL=%d&TILEROW=%d"
# Distinct cache addresses for photos at the same XYZ as geometry.
const PHOTO := Vector3i(0, 0, 100)
const MAX_ACTIVE := 3
const MAX_METADATA := 256 * 1024
const RETRY_MS := 30000
# Cover both disjoint Ultra/Extreme windows, including photos. Otherwise
# repeated near misses can starve the far end of a sparse cache.
const MAX_COOLDOWNS := 2 * (9 * 9 + 15 * 15) * 2

var online := false
var french_ortho := false
var sentinel_2016 := false
var _cache := Cache.new()
var _active := {}
var _retry_at := {}
var _template := ""
var _discovering := false
var _metadata_retry := 0


func request_tile(key: Vector3i) -> bool:
	var zoom := key.z - PHOTO.z if key.z >= PHOTO.z else key.z
	if zoom not in [12, 14] or mini(key.x, key.y) < 0 or maxi(key.x, key.y) >= 1 << zoom:
		return false
	var now := Time.get_ticks_msec()
	if _active.has(key) or now < _retry_at.get(key, 0):
		return false
	_retry_at.erase(key)
	var data := _cache.read(_cache_key(key))
	if not data.is_empty():
		received.emit(key, data)
		return true
	if not online:
		_fail(key)
		return true
	if _active.size() >= MAX_ACTIVE:
		return false
	if key.z == 14 and _template.is_empty():
		if _discovering or now < _metadata_retry:
			return false
		_discovering = true
		_active[key] = true
		_fetch(key, PLANET)
	else:
		_active[key] = true
		_fetch(key, _tile_url(key))
	return true


# The same coordinate can be requested by different imagery providers.
# Keep the existing USGS and IGN addresses; only EOX gets a new offset.
func _cache_key(key: Vector3i) -> Vector3i:
	if key.z < PHOTO.z:
		return key
	if sentinel_2016:
		return key + PHOTO * 2
	return key + PHOTO if french_ortho else key


func _tile_url(key: Vector3i) -> String:
	if key.z >= PHOTO.z:
		if sentinel_2016:
			return EOX % [key.z - PHOTO.z, key.y, key.x]
		if french_ortho:
			return IGN % [key.z - PHOTO.z, key.x, key.y]
		return IMAGERY % [key.z - PHOTO.z, key.y, key.x]
	if key.z == 12:
		return TERRARIUM % [key.x, key.y]
	return _template.format({"z": key.z, "x": key.x, "y": key.y})


func _fetch(key: Vector3i, url: String) -> void:
	var http := HTTPRequest.new()
	http.timeout = 12.0
	http.body_size_limit = MAX_METADATA if url == PLANET else Cache.MAX_BYTES
	if key.z >= PHOTO.z:
		http.body_size_limit = 512 * 1024
	http.max_redirects = 0
	add_child(http)
	var callback := _complete.bind(http, key, url)
	http.request_completed.connect(callback, CONNECT_ONE_SHOT)
	if _start(http, url) != OK:
		http.request_completed.disconnect(callback)
		callback.call(HTTPRequest.RESULT_REQUEST_FAILED, 0, PackedStringArray(), PackedByteArray())


func _start(http: HTTPRequest, url: String) -> Error:
	return http.request(url)


func _complete(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray,
		http: HTTPRequest, key: Vector3i, url: String) -> void:
	http.queue_free()
	if is_queued_for_deletion():
		return
	var limit := http.body_size_limit
	if result != HTTPRequest.RESULT_SUCCESS or code != 200 or body.size() > limit:
		body = PackedByteArray()
	elif body.size() >= 2 and body[0] == 0x1f and body[1] == 0x8b:
		# HTTPRequest handles Content-Encoding; some PBF files are themselves gzip.
		body = body.decompress_dynamic(limit, FileAccess.COMPRESSION_GZIP)

	if url == PLANET:
		_discovering = false
		_template = _read_template(body)
		if _template.is_empty():
			_metadata_retry = Time.get_ticks_msec() + RETRY_MS
			_fail(key)
		else:
			_fetch(key, _tile_url(key))
		return
	if body.is_empty():
		if key.z == 14 and code in [404, 410] and url == _tile_url(key):
			_template = ""
		_fail(key)
		return
	_cache.store(_cache_key(key), body)
	_active.erase(key)
	received.emit(key, body)


func _read_template(data: PackedByteArray) -> String:
	if data.is_empty():
		return ""
	var info = JSON.parse_string(data.get_string_from_utf8())
	if not info is Dictionary or not info.get("tiles") is Array or info.tiles.is_empty():
		return ""
	var url = info.tiles[0]
	if not url is String or not url.begins_with(PLANET + "/"):
		return ""
	var pattern := RegEx.create_from_string(r"^[a-zA-Z0-9_-]{1,128}/\{z\}/\{x\}/\{y\}\.pbf\z")
	return url if pattern.search(url.trim_prefix(PLANET + "/")) else ""


func _fail(key: Vector3i) -> void:
	_active.erase(key)
	_cool_down(key)
	received.emit(key, PackedByteArray())


func invalidate(key: Vector3i) -> void:
	_cache.invalidate(_cache_key(key))
	_cool_down(key)


func _cool_down(key: Vector3i) -> void:
	if _retry_at.size() >= MAX_COOLDOWNS:
		_retry_at.erase(_retry_at.keys()[0])
	_retry_at[key] = Time.get_ticks_msec() + RETRY_MS
