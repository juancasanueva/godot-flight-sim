extends RefCounted
## Quays, natural banks, lakes and berths, compiled from the mapped shoreline.

const Survey := preload("res://scenery/paris/terrain/survey.gd")
const Paris := preload("res://scenery/paris/geo.gd")
const RoadCuts := preload("res://scenery/terrain/road_cuts.gd")
const Heights := preload("res://scenery/nyc/terrain/heights.gd")
const PIECE := 12.0
const PARAPET := 0.8
const TOWPATH := 4.0 # Width of the lower quay, a metre above the river.
# Masonry banks: Paris and its inner suburbs, west, south, east, north.
const STONE := [2.215, 48.812, 2.420, 48.905]

var walls: Array
var lakes: Array
## Position east and south, heading east and south, in world metres.
var berths := PackedVector4Array()

var _points := PackedVector3Array()
var _normals := PackedVector3Array()
var _uv := PackedVector2Array()
var _tints := PackedColorArray()
var _faces := PackedInt32Array()


static func masonry(p: Vector2) -> bool:
	var at := Paris.lon_lat(p)
	return at.x > STONE[0] and at.x < STONE[2] and at.y > STONE[1] and at.y < STONE[3]


func build(survey: Survey, heights: Heights, depth: Callable) -> void:
	var origin: Vector2 = survey.tile.origin
	var side: float = survey._side
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(survey.tile.cell)
	for path in survey.rivers:
		_bank(path, origin, side, heights, depth, rng)
	walls = _take()
	if not survey.lakes.is_empty():
		_lakes(survey, heights)
		lakes = _take()


func _take() -> Array:
	var arrays := []
	if not _points.is_empty():
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = _points
		arrays[Mesh.ARRAY_NORMAL] = _normals
		arrays[Mesh.ARRAY_TEX_UV] = _uv
		arrays[Mesh.ARRAY_COLOR] = _tints
		arrays[Mesh.ARRAY_INDEX] = _faces
	_points = PackedVector3Array()
	_normals = PackedVector3Array()
	_uv = PackedVector2Array()
	_tints = PackedColorArray()
	_faces = PackedInt32Array()
	return arrays


func _bank(path: PackedVector2Array, origin: Vector2, side: float, heights: Heights,
		depth: Callable, rng: RandomNumberGenerator) -> void:
	var count := path.size()
	var miters := PackedVector2Array()
	for i in count:
		var before := _landward(path[i - 1], path[i])
		var after := _landward(path[i], path[(i + 1) % count])
		var sum := before + after
		miters.append(sum / maxf(0.35, 0.5 * sum.length_squared()) if sum.length_squared() > 0.01 else after)
	var along := 0.0
	var next_berth := rng.randf_range(20.0, 90.0)
	for i in count:
		var a := path[i - 1]
		var b := path[i]
		var length := a.distance_to(b)
		if length < 0.01 or _artificial(a, b, side):
			continue
		var pieces := ceili(length / PIECE)
		for k in pieces:
			var t := float(k) / pieces
			var u := float(k + 1) / pieces
			var p := a.lerp(b, t)
			var q := a.lerp(b, u)
			var middle := p.lerp(q, 0.5)
			if Rect2(Vector2.ZERO, Vector2.ONE * side).grow(PIECE * 0.5).has_point(middle):
				var m: Vector2 = miters[i - 1].lerp(miters[i], t)
				var n: Vector2 = miters[i - 1].lerp(miters[i], u)
				var world := middle + origin
				var city := masonry(world)
				var broad: bool = depth.call(world - _landward(a, b) * 34.0) > 20.0
				_piece(p, q, m, n, origin, along + length * t, along + length * u, heights, city, broad)
				if along + length * u > next_berth:
					next_berth = along + length * u + rng.randf_range(48.0, 130.0) * (1.0 if city else 6.0)
					_berth(world, a.direction_to(b), _landward(a, b), depth, rng)
		along += length


static func _landward(a: Vector2, b: Vector2) -> Vector2:
	return Vector2(b.y - a.y, a.x - b.x).normalized()


static func _artificial(a: Vector2, b: Vector2, side: float) -> bool:
	for axis in 2:
		if absf(a[axis] - b[axis]) < 0.05 and (a[axis] < -Survey.DROP or a[axis] > side + Survey.DROP):
			return true
	return false


func _berth(world: Vector2, axis: Vector2, land: Vector2, depth: Callable, rng: RandomNumberGenerator) -> void:
	var at := world - land * (TOWPATH + 3.6)
	# Straight quay, both ends afloat and a wide fairway outside.
	for end in [-18.0, 18.0]:
		var d: float = depth.call(at + axis * end)
		if absf(d - (TOWPATH + 3.6)) > 1.4:
			return
	if depth.call(at - land * 26.0) < 30.0:
		return
	var heading := axis if rng.randf() < 0.5 else -axis
	berths.append(Vector4(at.x, at.y, heading.x, heading.y))


func _piece(p: Vector2, q: Vector2, m: Vector2, n: Vector2, origin: Vector2, start: float, end: float,
		heights: Heights, city: bool, broad: bool) -> void:
	var ground_p := heights.sample(origin.x + p.x + m.x, origin.y + p.y + m.y)
	var ground_q := heights.sample(origin.x + q.x + n.x, origin.y + q.y + n.y)
	if not city:
		# Grassed earth slopes into the water.
		_strip(_at(p + m * 0.6, ground_p + 0.1), _at(q + n * 0.6, ground_q + 0.1),
				_at(q - n * 5.0, -1.2), _at(p - m * 5.0, -1.2), start, end, 0.0, 8.0, Color(0, 0, 0, 0))
		return
	var top_p := ground_p + PARAPET
	var top_q := ground_q + PARAPET
	var foot := -1.6
	if broad:
		foot = 1.0
		_strip(_at(p, foot), _at(q, foot), _at(q - n * TOWPATH, foot), _at(p - m * TOWPATH, foot),
				start, end, 0.0, TOWPATH, Color(0, 1, 0, 1))
		_strip(_at(p - m * TOWPATH, foot), _at(q - n * TOWPATH, foot), _at(q - n * TOWPATH, -1.6), _at(p - m * TOWPATH, -1.6),
				start, end, foot, -1.6, Color(1, 0, 0, 1))
	_strip(_at(p, top_p), _at(q, top_q), _at(q, foot), _at(p, foot), start, end, top_p, foot, Color(1, 0, 0, 1))
	_strip(_at(p + m * 0.55, top_p), _at(q + n * 0.55, top_q), _at(q, top_q), _at(p, top_p),
			start, end, 0.0, 0.55, Color(0, 0, 1, 1))
	_strip(_at(p + m * 0.55, ground_p - 0.4), _at(q + n * 0.55, ground_q - 0.4),
			_at(q + n * 0.55, top_q), _at(p + m * 0.55, top_p), start, end, ground_p - 0.4, top_p, Color(1, 0, 0, 1))


static func _at(p: Vector2, height: float) -> Vector3:
	return Vector3(p.x, height, p.y)


# Red marks a wall, green the paved towpath and blue the coping. Alpha zero
# is an earth bank.
func _strip(a: Vector3, b: Vector3, c: Vector3, d: Vector3, start: float, end: float,
		high: float, low: float, tint: Color) -> void:
	var first := _points.size()
	var normal := (c - a).cross(b - a).normalized()
	_points.append_array([a, b, c, d])
	_uv.append_array([Vector2(start, high), Vector2(end, high), Vector2(end, low), Vector2(start, low)])
	for i in 4:
		_normals.append(normal)
		_tints.append(tint)
	_faces.append_array([first, first + 1, first + 2, first, first + 2, first + 3])


func _lakes(survey: Survey, heights: Heights) -> void:
	var tile := survey.tile
	tile._grid = {}
	tile._height = func(x: float, z: float) -> float: return heights.sample(tile.origin.x + x, tile.origin.y + z)
	var step: float = survey._side / 64.0
	for path in survey.lakes:
		var cap := Geometry2D.triangulate_polygon(Transform2D(0.0, -path[0]) * path)
		var corners := {}
		var base := _points.size()
		for i in range(0, cap.size(), 3):
			RoadCuts.split(PackedVector2Array([path[cap[i]], path[cap[i + 1]], path[cap[i + 2]]]),
					step, base, corners, _faces)
		for p: Vector2 in corners:
			_points.append(_at(p, tile._surface(p) + 0.14))
			_normals.append(Vector3.UP)
			_uv.append(p + tile.origin)
			_tints.append(Color.WHITE)
