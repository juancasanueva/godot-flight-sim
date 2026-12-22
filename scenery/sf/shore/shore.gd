extends "res://scenery/nyc/city/shore.gd"
## Sea walls, riprap and salt marsh around the port side of the Bay, its piers
## on timber piles, and the marinas with their moored boats.
##
## The Pacific beaches, the Golden Gate, Marin and the wooded islands keep the
## natural slope of the terrain.

const Bay := preload("res://scenery/sf/geo.gd")
const Local := preload("res://scenery/sf/shore/survey.gd")
const Port := preload("res://scenery/sf/shore/port.gd")

# Working waterfront held by walls: west, south, east, north.
const WALLS := [[-122.4490, 37.7440, -122.3700, 37.8160], [-122.3480, 37.7780, -122.2380, 37.8180],
	[-122.3920, 37.9000, -122.3480, 37.9240], [-122.3300, 37.7770, -122.2900, 37.7900]]
# Tidal flats: Hayward, the South Bay, Arrowhead Marsh and San Pablo Bay.
const FLATS := [[-122.2700, 37.4000, -121.9000, 37.7000], [-122.3400, 37.4000, -121.9000, 37.5800],
	[-122.2300, 37.7300, -122.1900, 37.7560], [-122.4400, 37.9350, -121.9000, 37.9900]]
const JETTY := 3.0 # Deck of the narrow piers, metres above the sea.
const FLOAT := 0.55

var docks: Array
## Moored boats: east, south, heading, and kind with length in the last digit.
var boats := PackedVector4Array()
var _taken := {}


static func edge_at(world: Vector2) -> Edge:
	var at := Bay.lon_lat(world)
	for box in WALLS:
		if at.x > box[0] and at.x < box[2] and at.y > box[1] and at.y < box[3]:
			return Edge.WALL
	for box in FLATS:
		if at.x > box[0] and at.x < box[2] and at.y > box[1] and at.y < box[3]:
			return Edge.MARSH
	return Edge.ROCK


func trace(survey: Local, height: Callable, depth: Callable) -> void:
	var origin: Vector2 = survey.tile.origin
	var frame := Rect2(Vector2.ZERO, Vector2.ONE * survey._side)
	for line in survey.shorelines():
		_follow(line[0], line[1], line[2], origin, frame, height)
	walls = _take()
	for path in survey.jetties:
		_jetty(path, origin, frame)
	for dock in survey.docks:
		_dock(dock[0], dock[1], origin, frame, depth)
	docks = _take()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(survey.tile.cell)
	for dock in survey.docks:
		_moor(dock[0], origin, frame, depth, rng)


func _follow(path: PackedVector2Array, flags: PackedByteArray, pier: bool, origin: Vector2,
		frame: Rect2, height: Callable) -> void:
	var count := path.size()
	# Land lies outside a water outline and inside a pier.
	var facing := -1.0 if pier else 1.0
	var along := 0.0
	for i in count:
		var a := path[i - 1]
		var b := path[i]
		var length := a.distance_to(b)
		if flags[i]:
			var m := _corner(path[i - 2], a, b) * facing
			var n := _corner(a, b, path[(i + 1) % count]) * facing
			var pieces := ceili(length / PIECE)
			for k in pieces:
				var t := float(k) / pieces
				var u := float(k + 1) / pieces
				var middle := a.lerp(b, (t + u) * 0.5)
				# One district owns each piece, even on the boundary itself.
				if middle.x < 0.0 or middle.y < 0.0 or not frame.has_point(middle) or not Port.sheltered(middle + origin):
					continue
				_wall(a.lerp(b, t), a.lerp(b, u), m.lerp(n, t), m.lerp(n, u), origin, along + length * t,
						along + length * u, height, Edge.PILES if pier else edge_at(middle + origin))
		along += length


func _wall(p: Vector2, q: Vector2, m: Vector2, n: Vector2, origin: Vector2, start: float, end: float,
		height: Callable, finish: Edge) -> void:
	# Read the ground clear of the edge, where the water is already at zero.
	var back := origin + p + m * 5.0
	var ground_p: float = maxf(1.5, height.call(back.x, back.y))
	back = origin + q + n * 5.0
	var ground_q: float = maxf(1.5, height.call(back.x, back.y))
	if finish == Edge.ROCK or finish == Edge.MARSH:
		var run := 6.0 if finish == Edge.ROCK else 10.0
		_strip(_at(p + m * 2.0, ground_p + 0.15), _at(q + n * 2.0, ground_q + 0.15),
				_at(q - n * run, -1.2), _at(p - m * run, -1.2), start, end, 0.0, run + 3.0, _tag(finish))
		return
	var top_p := ground_p + DECK
	var top_q := ground_q + DECK
	_strip(_at(p, top_p), _at(q, top_q), _at(q, -1.4), _at(p, -1.4), start, end, 0.0, top_p + 1.4, _tag(finish))
	_strip(_at(p + m * 0.7, top_p), _at(q + n * 0.7, top_q), _at(q, top_q), _at(p, top_p),
			start, end, 0.0, 0.7, _tag(Edge.COPING))
	_strip(_at(p + m * 0.7, ground_p - 0.3), _at(q + n * 0.7, ground_q - 0.3),
			_at(q + n * 0.7, top_q), _at(p + m * 0.7, top_p), start, end, 0.0, 0.5, _tag(Edge.COPING))


# A narrow pier: planks on top, an apron and the gloom of its piles below.
func _jetty(path: PackedVector2Array, origin: Vector2, frame: Rect2) -> void:
	var center := Vector2.ZERO
	for p in path:
		center += p
	center /= path.size()
	if not frame.has_point(center) or not Port.sheltered(center + origin):
		return
	_plank(path, JETTY)
	var along := 0.0
	for i in path.size():
		var a := path[i - 1]
		var b := path[i]
		var length := a.distance_to(b)
		_strip(_at(b, JETTY), _at(a, JETTY), _at(a, -1.4), _at(b, -1.4), along + length, along, 0.0, JETTY + 1.4, _tag(Edge.PILES))
		along += length


func _plank(path: PackedVector2Array, level: float) -> void:
	var cap := Geometry2D.triangulate_polygon(path)
	var first := _points.size()
	for p in path:
		_points.append(_at(p, level))
		_normals.append(Vector3.UP)
		_uv.append(Vector2(p.x + p.y * 0.6, 0.8))
		_tints.append(_tag(Edge.PILES))
	for i in cap:
		_faces.append(first + i)


func _dock(path: PackedVector2Array, width: float, origin: Vector2, frame: Rect2, depth: Callable) -> void:
	for i in range(1, path.size()):
		var a := path[i - 1]
		var b := path[i]
		var length := a.distance_to(b)
		var axis := a.direction_to(b)
		for k in ceili(length / 6.0):
			_taken[Vector2i(((a + axis * k * 6.0) / 3.0).floor())] = true
		var middle := (a + b) * 0.5
		if length < 1.0 or not frame.has_point(middle) or depth.call(middle + origin) < 0.5 or not Port.sheltered(middle + origin):
			continue
		var side := axis.orthogonal() * width * 0.5
		var ring := [a + side, b + side, b - side, a - side]
		_plank(PackedVector2Array(ring), FLOAT)
		for j in 4:
			_strip(_at(ring[j - 1], FLOAT), _at(ring[j], FLOAT), _at(ring[j], -0.4), _at(ring[j - 1], -0.4),
					0.0, length, 0.5, 1.1, _tag(Edge.PILES))


# Short fingers hold a boat on each side; the bare edge of a long walkway
# holds a row of them, bows in.
func _moor(path: PackedVector2Array, origin: Vector2, frame: Rect2, depth: Callable, rng: RandomNumberGenerator) -> void:
	for i in range(1, path.size()):
		var a := path[i - 1]
		var b := path[i]
		var length := a.distance_to(b)
		var axis := a.direction_to(b)
		if length < 6.5:
			continue
		if length < 26.0:
			for side in [-1.0, 1.0]:
				var size := clampf(length * rng.randf_range(0.75, 0.98), 6.5, 19.0)
				_berth_at((a + b) * 0.5 + axis.orthogonal() * side * (1.2 + size * 0.15), axis * side, size, origin, frame, depth, rng)
			continue
		var at := rng.randf_range(3.0, 6.0)
		while at < length - 2.0:
			for side in [-1.0, 1.0]:
				var size := rng.randf_range(8.0, 13.0)
				_berth_at(a + axis * at + axis.orthogonal() * side * (1.8 + size * 0.5), axis.orthogonal() * -side, size, origin, frame, depth, rng)
			at += 5.4


func _berth_at(at: Vector2, heading: Vector2, size: float, origin: Vector2, frame: Rect2,
		depth: Callable, rng: RandomNumberGenerator) -> void:
	if rng.randf() < 0.14 or not frame.has_point(at) or not Port.sheltered(at + origin):
		return
	var spots := []
	for t in [-0.45, -0.2, 0.0, 0.2, 0.45]:
		var p: Vector2 = at + heading * size * t
		var spot := Vector2i((p / 3.0).floor())
		if _taken.has(spot) or depth.call(p + origin) < 2.5:
			return
		spots.append(spot)
	for spot in spots:
		_taken[spot] = true
	boats.append(Vector4(at.x, at.y, heading.angle(), (1 if rng.randf() < 0.62 else 2) * 100.0 + size))
