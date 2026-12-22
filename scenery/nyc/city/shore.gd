extends "res://scenery/paris/terrain/banks.gd"
## The harbour's edge: bulkheads around the port, riprap and salt marsh
## beyond it, and piers on timber piles. Atlantic beaches keep their slope.

const NewYork := preload("res://scenery/nyc/geo.gd")
const DECK := 0.35 # Kerb along a pier, metres above the deck.

enum Edge { WALL, COPING, ROCK, MARSH, PILES }

# Open to the swell, from Staten Island round to the Rockaways.
const SURF := [-74.265, 40.470, -73.730, 40.470, -73.730, 40.5945, -73.800, 40.5865, -73.880, 40.5680,
	-73.9400, 40.5480, -73.9400, 40.5790, -74.0120, 40.5780, -74.0350, 40.5950, -74.0560, 40.6020,
	-74.1000, 40.5760, -74.1600, 40.5350, -74.2300, 40.5080]
# Working and residential waterfront held by walls: west, south, east, north.
const BULKHEADS := [[-74.0560, 40.6350, -73.9250, 40.7900], [-73.9800, 40.7850, -73.9180, 40.8780],
	[-74.0300, 40.7500, -73.9600, 40.8300], [-73.9250, 40.7950, -73.8900, 40.8150]]


static func outline(numbers: Array) -> PackedVector2Array:
	var ring := PackedVector2Array()
	for i in range(0, numbers.size(), 2):
		ring.append(Vector2(numbers[i], numbers[i + 1]))
	return ring


static func exposed(world: Vector2) -> bool:
	return Geometry2D.is_point_in_polygon(NewYork.lon_lat(world), outline(SURF))


static func finish_at(world: Vector2) -> Edge:
	var at := NewYork.lon_lat(world)
	for box in BULKHEADS:
		if at.x > box[0] and at.x < box[2] and at.y > box[1] and at.y < box[3]:
			return Edge.WALL
	# The meadows of Jamaica Bay, the Hackensack and Staten Island's west shore.
	if (at.x > -73.93 and at.y < 40.660) or (at.x < -74.06 and at.y > 40.715) or at.x < -74.180:
		return Edge.MARSH
	return Edge.ROCK


## A raster of the sheltered water for the ocean shader: 1 has no surf.
static func havens() -> ImageTexture:
	var size: Vector2i = NewYork.TILES.size * 32
	var image := Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	for y in size.y:
		for x in size.x:
			var world: Vector2 = NewYork.BOUNDS.position + (Vector2(x, y) + Vector2.ONE * 0.5) * (NewYork.WIDTH / 32.0)
			image.set_pixel(x, y, Color.BLACK if exposed(world) else Color.WHITE)
	for i in 2:
		image.resize(size.x / 4, size.y / 4, Image.INTERPOLATE_BILINEAR)
		image.resize(size.x, size.y, Image.INTERPOLATE_CUBIC)
	return ImageTexture.create_from_image(image)


func build(survey: Survey, heights: Heights, _depth: Callable) -> void:
	var origin: Vector2 = survey.tile.origin
	var side: float = survey._side
	var frame := Rect2(Vector2.ZERO, Vector2.ONE * side)
	for line in survey.shorelines():
		_line(line[0], line[1], line[2], origin, frame, heights)
	walls = _take()
	if not survey.lakes.is_empty():
		_lakes(survey, heights)
		lakes = _take()


func _line(path: PackedVector2Array, flags: PackedByteArray, pier: bool, origin: Vector2, frame: Rect2, heights: Heights) -> void:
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
				if middle.x < 0.0 or middle.y < 0.0 or not frame.has_point(middle) or exposed(middle + origin):
					continue
				var p := a.lerp(b, t)
				var q := a.lerp(b, u)
				_edge(p, q, m.lerp(n, t), m.lerp(n, u), origin, along + length * t, along + length * u, heights,
						Edge.PILES if pier else finish_at(middle + origin))
		along += length


static func _corner(a: Vector2, b: Vector2, c: Vector2) -> Vector2:
	var before := _landward(a, b)
	var after := _landward(b, c)
	var sum := before + after
	return sum / maxf(0.5, 0.5 * sum.length_squared()) if sum.length_squared() > 0.05 else after


func _edge(p: Vector2, q: Vector2, m: Vector2, n: Vector2, origin: Vector2, start: float, end: float,
		heights: Heights, finish: Edge) -> void:
	var ground_p := heights.sample(origin.x + p.x + m.x, origin.y + p.y + m.y)
	var ground_q := heights.sample(origin.x + q.x + n.x, origin.y + q.y + n.y)
	if finish == Edge.ROCK or finish == Edge.MARSH:
		var run := 5.5 if finish == Edge.ROCK else 9.0
		_strip(_at(p + m * 1.2, ground_p + 0.12), _at(q + n * 1.2, ground_q + 0.12),
				_at(q - n * run, -1.0), _at(p - m * run, -1.0), start, end, 0.0, run + 2.0, _tag(finish))
		return
	var top_p := ground_p + DECK
	var top_q := ground_q + DECK
	_strip(_at(p, top_p), _at(q, top_q), _at(q, -1.4), _at(p, -1.4), start, end, 0.0, top_p + 1.4, _tag(finish))
	_strip(_at(p + m * 0.7, top_p), _at(q + n * 0.7, top_q), _at(q, top_q), _at(p, top_p),
			start, end, 0.0, 0.7, _tag(Edge.COPING))
	_strip(_at(p + m * 0.7, ground_p - 0.3), _at(q + n * 0.7, ground_q - 0.3),
			_at(q + n * 0.7, top_q), _at(p + m * 0.7, top_p), start, end, 0.0, 0.5, _tag(Edge.COPING))


static func _tag(finish: Edge) -> Color:
	return Color(finish / 7.0, 0, 0, 1)
