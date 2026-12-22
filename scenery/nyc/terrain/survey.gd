extends RefCounted
## Offline MVT compiler. Coordinates stay local to a z14 tile to preserve precision.

const Block := preload("res://scenery/nyc/terrain/block.gd")
const Geo := preload("res://scenery/nyc/geo.gd")
const MVT := Block.MVT
const SITES := [
	[-74.04450, 40.68925, 56], [-74.01338, 40.71274, 39],
	[-73.98566, 40.74844, 44], [-73.97537, 40.75162, 33],
]
const BRIDGES := [
	[-74.00417, 40.71191, -73.98964, 40.70040, 27],
	[-73.99464, 40.71448, -73.98538, 40.69782, 37],
	[-73.98580, 40.71773, -73.96110, 40.71025, 39],
	[-73.96262, 40.76036, -73.94081, 40.75088, 32],
	[-73.96065, 40.85323, -73.94139, 40.84944, 47],
	[-74.05929, 40.60191, -74.03180, 40.61076, 34],
]

var tile: Block
var towers := PackedVector3Array()
var buildings := PackedVector3Array()
var roads := PackedVector2Array()
var relief := Image.create_empty(64, 64, false, Image.FORMAT_RGBA8)
var cover: Block.Canopy
var _geo: GDScript
var _landmarks: Array
var _bridges: Array
var _side: float
var _grid: float
var records: Array
var water := PackedInt32Array()
var rivers_only := false
# Taller buildings stay visible beyond the detailed districts.
var skyline_from := 40.0
var lights := Image.create_empty(64, 64, false, Image.FORMAT_L8)
var count := 0
var _bins: Array[PackedInt32Array] = []
var _reserved := []
var _sites := []
var _spans := []
var _decks: Array[PackedVector2Array] = []


func _init(geo: GDScript = Geo, landmarks := SITES, bridges := BRIDGES) -> void:
	_geo = geo
	_landmarks = landmarks
	_bridges = bridges
	_side = geo.WIDTH / 4.0
	_grid = _side / 64.0
	cover = Block.Canopy.new(_side)


func _reserve_bridges(bounds: Rect2) -> void:
	for span in _bridges:
		var a: Vector2 = _geo.project(span[0], span[1])
		var b: Vector2 = _geo.project(span[2], span[3])
		if not Rect2(a, Vector2.ZERO).expand(b).intersects(bounds):
			continue
		a -= tile.origin
		b -= tile.origin
		_spans.append([a, b, span[4]])
		# Include the tower supports outside the deck and a short runout at
		# each abutment. A large building may cross even if its centre doesn't.
		var axis := a.direction_to(b)
		var side: Vector2 = axis.orthogonal() * (span[4] * 0.5 + 6.0)
		a -= axis * 6.0
		b += axis * 6.0
		_decks.append(PackedVector2Array([a + side, b + side, b - side, a - side]))


func compile(index: Vector2i, dir: String, zones: Array) -> bool:
	water.resize(64 * 64)
	_bins.resize(Block.BINS * Block.BINS)
	tile = Block.new(index, _geo)
	var bounds := Rect2(tile.origin, Vector2.ONE * _side).grow(120.0)
	for zone in zones:
		if zone.bounds.intersects(bounds):
			_reserved.append(zone)
	for site in _landmarks:
		var p: Vector2 = _geo.project(site[0], site[1])
		if bounds.has_point(p):
			_sites.append([p - tile.origin, site[2]])
	_reserve_bridges(bounds)
	var key: Vector2i = _geo.TILES.position * 4 + index
	var path := dir.path_join("%d-%d." % [key.x, key.y])
	var decoder := _decoder()
	var data := FileAccess.get_file_as_bytes(path + "pbf")
	if data.is_empty() or not decoder.decode(data, _side, _collect, true) or not decoder.cover_valid:
		return false
	var image := _photo(path)
	if not image:
		return false
	# Reserve the playable airport polygons even where OpenStreetMap differs.
	for zone in _reserved:
		var h: Vector2 = zone.half + Vector2.ONE * 9.0
		var shape := PackedVector2Array([h, Vector2(-h.x,h.y), -h, Vector2(h.x,-h.y)])
		var local: Transform2D = Transform2D(0.0, -tile.origin) * zone.local.affine_inverse()
		cover.record(MVT.POLYGON, local * shape, {"layer": "building"})
	# Much of Central Park is labelled only as grass in the source. Promote
	# dark green crowns, not bright lawns, paved paths or excluded footprints.
	for i in cover._mask.size():
		if cover._mask[i] != Block.Canopy.Cover.NONE:
			continue
		var rgb := image.get_pixel(i % 128, i / 128)
		if rgb.g < 0.44 and rgb.g > rgb.r + 0.025 and rgb.g > rgb.b + 0.05:
			cover._mask[i] = Block.Canopy.Cover.WOOD
	records = [buildings, roads, cover._mask, image.save_jpg_to_buffer(0.82), towers, _collision_index()]
	return true


## The tile's aerial view at half size, or null when it is missing.
func _photo(path: String) -> Image:
	var image := Image.new()
	var bytes := FileAccess.get_file_as_bytes(path + "jpg")
	if bytes.is_empty():
		return null
	var error := image.load_png_from_buffer(bytes) if bytes[0] == 137 else image.load_jpg_from_buffer(bytes)
	if error != OK or image.get_size() != Vector2i(256, 256):
		return null
	image.convert(Image.FORMAT_RGB8)
	image.shrink_x2()
	return image


func _decoder() -> MVT:
	return MVT.new()


func _collision_index() -> PackedInt32Array:
	# One cumulative offset table followed by the lists for each 116 m bin.
	var index_data := PackedInt32Array()
	index_data.resize(_bins.size() + 1)
	for i in _bins.size():
		index_data[i] = index_data.size()
		index_data.append_array(_bins[i])
	index_data[_bins.size()] = index_data.size()
	return index_data


func _collect(kind: int, path: PackedVector2Array, props: Dictionary) -> void:
	if props.layer == "landuse" and props.get("class") in ["pitch", "track", "playground"]:
		cover.record(kind, path, {"layer": "building"})
	else:
		cover.record(kind, path, props)
	if props.layer == "water" and (not rivers_only or props.get("class") == "river"):
		_fill(path)
	elif props.layer == "building" and path.size() <= 128:
		_footprint(path, props)
	elif props.layer == "transportation" and props.get("brunnel") != "tunnel" and MVT.WIDTH.has(props.get("class")):
		_street(path, props)


func _blocked(path: PackedVector2Array) -> bool:
	if _reserved.is_empty():
		return false
	var world := Transform2D(0.0, tile.origin) * path
	for zone in _reserved:
		if zone.intersects(world, 0, path.size()):
			return true
	return false


func _footprint(path: PackedVector2Array, props: Dictionary) -> void:
	var ring := tile._clip(path)
	if ring.size() < 3 or _blocked(ring):
		return
	var bounds := Rect2(ring[0], Vector2.ZERO)
	var center := Vector2.ZERO
	var area := 0.0
	for i in ring.size():
		bounds = bounds.expand(ring[i])
		center += ring[i]
		area += ring[i-1].cross(ring[i])
	if area < 24:
		return
	center /= ring.size()
	for site in _sites:
		if center.distance_to(site[0]) < site[1]:
			return
	for deck in _decks:
		if not Geometry2D.intersect_polygons(ring, deck).is_empty():
			return
	var height := float(props.get("render_height", 8))
	var base := float(props.get("render_min_height", 0))
	var header := Vector3(ring.size(), height, base)
	var skyline := height >= skyline_from
	var address := ~towers.size() if skyline else buildings.size()
	var first := Block.bin_at(bounds.position, _side)
	var last := Block.bin_at(bounds.end, _side)
	for y in range(first.y, last.y + 1):
		for x in range(first.x, last.x + 1):
			_bins[y * Block.BINS + x].append(address)
	if skyline:
		towers.append(header)
	else:
		buildings.append(header)
	for p in ring:
		if skyline:
			towers.append(Vector3(p.x, p.y, 0))
		else:
			buildings.append(Vector3(p.x, p.y, 0))
	count += 1


func _street(path: PackedVector2Array, props: Dictionary) -> void:
	if _blocked(path):
		return
	var width: float = MVT.WIDTH[props["class"]]
	var bridge: bool = props.get("brunnel") == "bridge"
	if bridge:
		for span in _spans:
			for p in path:
				var foot := Geometry2D.get_closest_point_to_segment(p, span[0], span[1])
				if foot.distance_to(p) < span[2]:
					return
	roads.append(Vector2(path.size(), width * (-0.5 if bridge else 0.5)))
	roads.append_array(path)
	var color := Color.WHITE * minf(width * 0.09, 1.0)
	for i in range(1, path.size()):
		var n := ceili(path[i-1].distance_to(path[i]) / (_grid * 0.5))
		for j in n:
			var p := Vector2i((path[i-1].lerp(path[i], float(j) / n) / _grid).floor())
			if Rect2i(0,0,64,64).has_point(p):
				lights.set_pixelv(p, color)


# Even-odd within each ring. Sum winding across rings: the Hudson is
# tagged as both river and ocean, and islands subtract from both.
func _fill(path: PackedVector2Array) -> void:
	var signum := -1 if Geometry2D.is_polygon_clockwise(path) else 1
	for y in 64:
		var row := (y + 0.5) * _grid
		var crossings := PackedFloat32Array()
		for i in path.size():
			var a := path[i-1]
			var b := path[i]
			if (a.y > row) != (b.y > row):
				crossings.append(lerpf(a.x, b.x, inverse_lerp(a.y, b.y, row)) / _grid)
		crossings.sort()
		for i in range(0, crossings.size(), 2):
			for x in range(maxi(0, roundi(crossings[i])), mini(64, roundi(crossings[i + 1]))):
				water[y * 64 + x] += signum


func terrain(dem: Image) -> void:
	var start := (tile.cell % 4) * 64
	var liberty := Geo.project(SITES[0][0], SITES[0][1]) - tile.origin
	for y in 64:
		for x in 64:
			var p := Vector2i(x, y)
			var rgb := dem.get_pixelv(start + p)
			var h := maxf(2.5, rgb.r8 * 256 + rgb.g8 - 32768 + rgb.b8 / 256.0)
			if water[y * 64 + x] > 0:
				h = -4
			if _geo == Geo and liberty.distance_to((Vector2(x,y) + Vector2.ONE * 0.5) * _grid) < 48:
				h = 2.5
			var code := roundi((h + 16) * 16)
			relief.set_pixelv(p, Color8(code >> 8, code & 255, 0, lights.get_pixelv(p).r8))
