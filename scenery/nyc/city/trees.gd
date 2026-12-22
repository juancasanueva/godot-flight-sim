extends SceneTree
## Place the city's trees by district: rows along the kerbs of its streets,
## and every crown that can be told apart in the photograph of the core.

const Geo := preload("res://scenery/nyc/geo.gd")
const River := preload("res://scenery/paris/terrain/river.gd")
const Groves := preload("res://scenery/paris/terrain/groves.gd")
const Reserves := preload("res://scenery/nyc/landmarks/reserves.gd")
const Billboards := preload("res://scenery/nyc/life/billboards.gd")
const PACK := "res://scenery/nyc/terrain/"
const CORE := Rect2i(10, 6, 6, 8) # Districts inside the detailed photograph.
const SIDE := Geo.WIDTH / 4.0
const RASTER := 2.0
const PITCH := 7.4 # Spacing of the crowns read from the photograph, metres.
const LIMIT := 3600
const CROWDED := 9500 # In the core, where Central Park needs them.

var _survey: Dictionary
var _region := Image.new()
var _photo := Image.new()
var _harbor: River
var _lakes: Dictionary
var _spans: Dictionary # Elevated track, as MultiMesh rows.
var _decks: Array[PackedVector2Array] = [] # Ground without trees, map metres.
var _keys: Array
var _rows: Array[PackedVector4Array] = []


func _initialize() -> void:
	_region.load_jpg_from_buffer(FileAccess.get_file_as_bytes(PACK + "region.jpg"))
	_photo.load_jpg_from_buffer(FileAccess.get_file_as_bytes(PACK + "manhattan.jpg"))
	if _region.get_size() != Vector2i(7168, 6144) or _photo.get_size() != CORE.size * 1024:
		push_error("Trees need the original regional and core mosaics")
		quit(1)
		return
	var shore: Resource = load(PACK + "shore.res")
	_harbor = River.new(shore.get_meta("fields"), Geo)
	_lakes = shore.get_meta("lakes")
	_spans = load(PACK + "rails.res").get_meta("spans")
	for bridge: Array in Reserves.BRIDGES:
		_deck(Geo.project(bridge[0], bridge[1]), Geo.project(bridge[2], bridge[3]), bridge[4] * 0.5 + 6.0)
	# Times Square is paved from wall to wall.
	_deck(Geo.project(Billboards.SOUTH.x, Billboards.SOUTH.y), Geo.project(Billboards.NORTH.x, Billboards.NORTH.y), 42.0)
	_survey = load(PACK + "blocks.res").get_meta("cells").duplicate()
	_survey.merge(load(PACK + "south.res").get_meta("cells"))
	_keys = _survey.keys()
	_rows.resize(_keys.size())
	var job := WorkerThreadPool.add_group_task(_plant, _keys.size(), 6)
	WorkerThreadPool.wait_for_group_task_completion(job)
	var trees := {}
	var count := 0
	for i in _keys.size():
		if not _rows[i].is_empty():
			trees[_keys[i]] = _rows[i]
			count += _rows[i].size()
	var pack := Resource.new()
	pack.set_meta("trees", trees)
	print(count, " trees in ", trees.size(), " districts")
	quit(ResourceSaver.save(pack, PACK + "trees.res", ResourceSaver.FLAG_COMPRESS))


func _deck(a: Vector2, b: Vector2, half: float) -> void:
	var side := a.direction_to(b).orthogonal() * half
	_decks.append(PackedVector2Array([a + side, b + side, b - side, a - side]))


func _plant(index: int) -> void:
	var key: Vector2i = _keys[index]
	var records: Array = _survey[key]
	var origin := Geo.BOUNDS.position + Vector2(key) * SIDE
	var size := ceili(SIDE / RASTER)
	var walls := PackedByteArray()
	walls.resize(size * size)
	for shapes: PackedVector3Array in [records[0], records[4]]:
		var i := 0
		while i < shapes.size():
			var count := int(shapes[i].x)
			var ring := PackedVector2Array()
			for j in count:
				ring.append(Vector2(shapes[i + 1 + j].x, shapes[i + 1 + j].y) / RASTER)
			fill(walls, size, ring)
			i += count + 1
	var shrink := Transform2D.IDENTITY.scaled(Vector2.ONE / RASTER)
	for deck in _decks:
		fill(walls, size, shrink * (Transform2D(0.0, -origin) * deck))
	var spans: PackedFloat32Array = _spans.get(key, PackedFloat32Array())
	for i in range(0, spans.size(), 12):
		var p := Vector2(spans[i + 3], spans[i + 11])
		var reach := Vector2(6.0, 6.0)
		fill(walls, size, shrink * PackedVector2Array([p - reach, p + Vector2(reach.x, -reach.y), p + reach,
				p + Vector2(-reach.x, reach.y)]))
	if _lakes.has(key):
		var points: PackedVector3Array = _lakes[key][Mesh.ARRAY_VERTEX]
		var faces: PackedInt32Array = _lakes[key][Mesh.ARRAY_INDEX]
		for i in range(0, faces.size(), 3):
			var ring := PackedVector2Array()
			for k in 3:
				var p := points[faces[i + k]] / RASTER
				ring.append(Vector2(p.x, p.z))
			fill(walls, size, ring)
	var inside := CORE.has_point(key)
	var found := []
	var taken := {}
	_line_streets(records[1], key, origin, inside, walls, size, taken, found)
	if inside:
		_read_crowns(records[1], key, origin, walls, size, taken, found)
	# A shuffled list lets the renderer thin distant streets evenly.
	found.sort_custom(func(a, b): return a[0] < b[0])
	var row := PackedVector4Array()
	for i in mini(found.size(), CROWDED if inside else LIMIT):
		row.append(found[i][1].snapped(Vector4(0.25, 0.25, 0.5, 1.0)))
	_rows[index] = row


# Even-odd scanlines over sample centres, in raster units.
static func fill(raster: PackedByteArray, size: int, ring: PackedVector2Array) -> void:
	var low := ring[0].y
	var high := ring[0].y
	for p in ring:
		low = minf(low, p.y)
		high = maxf(high, p.y)
	for y in range(maxi(0, roundi(low)), mini(size, roundi(high))):
		var row := y + 0.5
		var crossings := PackedFloat32Array()
		for i in ring.size():
			var a := ring[i - 1]
			var b := ring[i]
			if (a.y > row) != (b.y > row):
				crossings.append(lerpf(a.x, b.x, inverse_lerp(a.y, b.y, row)))
		crossings.sort()
		for i in range(0, crossings.size() - 1, 2):
			for x in range(maxi(0, roundi(crossings[i])), mini(size, roundi(crossings[i + 1]))):
				raster[y * size + x] = 1


func _clear(walls: PackedByteArray, size: int, p: Vector2, reach: float) -> bool:
	for offset: Vector2 in [Vector2.ZERO, Vector2(reach, 0), Vector2(-reach, 0), Vector2(0, reach), Vector2(0, -reach)]:
		var at := Vector2i(((p + offset) / RASTER).floor())
		if at.x < 0 or at.y < 0 or at.x >= size or at.y >= size or walls[at.y * size + at.x]:
			return false
	return true


func _crown(key: Vector2i, p: Vector2, inside: bool) -> bool:
	if inside:
		return Groves._crown(_photo, (key - CORE.position) * 1024 + Vector2i(p * (1024.0 / SIDE)), 4)
	return Groves._crown(_region, key * 256 + Vector2i(p * (256.0 / SIDE)), 1)


func _line_streets(roads: PackedVector2Array, key: Vector2i, origin: Vector2, inside: bool,
		walls: PackedByteArray, size: int, taken: Dictionary, found: Array) -> void:
	var i := 0
	while i < roads.size():
		var end := i + int(roads[i].x)
		var radius := roads[i].y
		# Streets, not bridges, motorways or driveways.
		if radius >= 2.5 and radius <= 5.0:
			var along := 0.0
			var next := 6.0
			for j in range(i + 1, end):
				var a := roads[j]
				var b := roads[j + 1]
				var length := a.distance_to(b)
				var axis := a.direction_to(b)
				while next < along + length:
					var center := a + axis * (next - along)
					for side: float in [-1.0, 1.0]:
						var p := center + axis.orthogonal() * side * (radius + 1.5)
						var dice := hash(Vector2i((p + origin) * 4.0))
						var share := (dice & 1023) / 1023.0
						var spot := Vector2i((p / 5.0).floor())
						if share > 0.82 or taken.has(spot) or not _clear(walls, size, p, 1.2):
							continue
						if share > (0.44 if radius < 4.0 else 0.22) and not _crown(key, p, inside):
							continue
						if _harbor.depth(origin + p) > -4.0:
							continue
						taken[spot] = true
						var height := 7.5 + 6.5 * (dice >> 10 & 255) / 255.0
						var kind := 0 if dice >> 20 & 7 < 4 else (1 if dice >> 20 & 7 < 7 else 2)
						found.append([dice, Vector4(p.x, p.y, height, kind)])
					next += 9.5 + 3.0 * (hash(Vector2i(center)) & 255) / 255.0
				along += length
		i = end + 1


func _read_crowns(roads: PackedVector2Array, key: Vector2i, origin: Vector2, walls: PackedByteArray,
		size: int, taken: Dictionary, found: Array) -> void:
	var lanes := PackedByteArray()
	lanes.resize(size * size)
	var i := 0
	while i < roads.size():
		var end := i + int(roads[i].x)
		var radius := absf(roads[i].y) + 1.4
		for j in range(i + 1, end):
			var side := roads[j].direction_to(roads[j + 1]).orthogonal() * radius
			fill(lanes, size, PackedVector2Array([(roads[j] + side) / RASTER, (roads[j + 1] + side) / RASTER,
					(roads[j + 1] - side) / RASTER, (roads[j] - side) / RASTER]))
		i = end + 1
	var across := int(SIDE / PITCH)
	for index in across * across:
		var dice := hash(Vector3i(key.x, key.y, index))
		var p := (Vector2(index % across, index / across) + Vector2(0.2, 0.2)
				+ Vector2(dice & 255, dice >> 8 & 255) / 425.0) * PITCH
		var spot := Vector2i((p / 5.0).floor())
		if taken.has(spot) or not _clear(walls, size, p, 2.2) or not _clear(lanes, size, p, 0.5):
			continue
		if _harbor.depth(origin + p) > -3.0 or not _crown(key, p, true):
			continue
		var height := 12.5 + 8.0 * (dice >> 16 & 255) / 255.0
		found.append([dice, Vector4(p.x, p.y, height, 0 if dice >> 24 & 7 < 5 else 1)])
