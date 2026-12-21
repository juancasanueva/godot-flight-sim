extends "res://scenery/nyc/terrain/block.gd"
## Rio's divided highways and bridge approaches. All geometry is in district metres.

const MAJOR := 6.0
const LINK := 4.0
const BIN := 64.0

var approaches: Dictionary
var _arms := {}
var _pavement := {}
var _traffic_only := false


# Use the same grid on both sides of a district boundary. Buffer endpoints
# outside their source tile are clipping artefacts, not bridge abutments.
static func bridge_grades(survey: Dictionary, side: float) -> Dictionary:
	var floors := {}
	var bounds := Rect2(Vector2.ZERO, Vector2.ONE * side)
	for key: Vector2i in survey:
		var roads: PackedVector2Array = survey[key][1]
		var i := 0
		while i < roads.size():
			var end := i + int(roads[i].x)
			if roads[i].y < 0:
				for p: Vector2 in [roads[i + 1], roads[end]]:
					if bounds.has_point(p):
						_approach(floors, Vector2(key * 64) + p * (64.0 / side))
			i = end + 1
	return floors


static func _approach(floors: Dictionary, end: Vector2) -> void:
	# Cover all vertices of triangles touching the end, then taper down
	# over two more terrain cells. The deck floor in Block is 5.5 m.
	var center := Vector2i(end.round())
	for y in range(-4, 5):
		for x in range(-4, 5):
			var node := center + Vector2i(x, y)
			var floor_m := 5.5 * (1.0 - smoothstep(1.7, 3.7, end.distance_to(Vector2(node))))
			if floor_m > 0:
				floors[node] = maxf(floors.get(node, 0.0), floor_m)


func _node(point: Vector2) -> float:
	return maxf(super(point), approaches.get(cell * 64 + Vector2i(point), 0.0))


func build_tile(records: Array, heights: Heights) -> void:
	# Allocate the bounded route and lamp buffers to through roads first.
	# Keep whole paths so phase, spacing and the bridge flag survive.
	var roads: PackedVector2Array = records[1]
	var main := PackedVector2Array()
	var links := PackedVector2Array()
	var local := PackedVector2Array()
	var i := 0
	while i < roads.size():
		var end := i + int(roads[i].x)
		var radius := absf(roads[i].y)
		if radius >= LINK:
			if radius >= MAJOR:
				main.append_array(roads.slice(i, end + 1))
			else:
				links.append_array(roads.slice(i, end + 1))
			for j in range(i + 1, end):
				var a := roads[j]
				var b := roads[j + 1]
				if a != b:
					_arms.get_or_add(a, []).append(b)
					_arms.get_or_add(b, []).append(a)
		else:
			local.append_array(roads.slice(i, end + 1))
		i = end + 1
	var ordered := records.duplicate()
	main.append_array(links)
	main.append_array(local)
	ordered[1] = main
	super(ordered, heights)


# Intersect the two outside edges at a bend. Limit the extension for short
# segments and hairpins so the left and right sides cannot fold over.
func _side(p: Vector2, q: Vector2, radius: float) -> Vector2:
	var axis := p.direction_to(q)
	var normal := axis.orthogonal()
	var arms: Array = _arms.get(p, [])
	if arms.size() != 2:
		return normal * radius
	var other: Vector2 = arms[1] if arms[0] == q else arms[0]
	var back := p.direction_to(other)
	var limit := minf(radius, minf(p.distance_to(q), p.distance_to(other)) * .45)
	var shift := radius * normal.dot(back) / maxf(.001, 1.0 - axis.dot(back))
	return normal * radius + axis * clampf(shift, -limit, limit)


func _road(a: Vector2, b: Vector2, radius: float) -> void:
	if a.distance_squared_to(b) < .000001 or _roads_full:
		return
	var through := radius >= LINK
	if not through and _pavement.is_empty():
		super(a, b, radius)
		return
	var bounds := Rect2(a, Vector2.ZERO).expand(b).grow(radius * 1.5)
	var first := Vector2i((bounds.position / BIN).floor())
	var last := Vector2i((bounds.end / BIN).floor())
	var nearby := {}
	for y in range(first.y, last.y + 1):
		for x in range(first.x, last.x + 1):
			var key := Vector2i(x, y)
			if _pavement.has(key):
				for strip in _pavement[key]:
					if not through and strip.radius < MAJOR:
						continue
					if strip.bounds.intersects(bounds):
						nearby[strip.id] = strip
	if not through and nearby.is_empty():
		super(a, b, radius)
		return

	# Widen before clipping. At a tile edge the centreline may be outside
	# while part of the carriageway is still visible inside the district.
	var normal := a.direction_to(b).orthogonal() * radius
	var left := _side(a, b, radius) if through else normal
	var right := -_side(b, a, radius) if through else normal
	var quad := PackedVector2Array([a + left, b + right, b - right, a - left])
	var outline := _clip(quad)
	if outline.size() < 3:
		return
	var pieces := [outline]
	for strip in nearby.values():
		var remaining := []
		for part in pieces:
			_subtract(part, strip.quad, strip.height, remaining)
		pieces = remaining
	var first_index := _indices.size()
	if not _emit(pieces, a, b, radius):
		return
	if through and _indices.size() > first_index:
		var strip := {"id": first_index, "bounds": bounds, "quad": quad,
			"height": _height, "radius": radius}
		for y in range(first.y, last.y + 1):
			for x in range(first.x, last.x + 1):
				_pavement.get_or_add(Vector2i(x, y), []).append(strip)
	# Clip the traffic centreline independently of the visible pavement.
	_traffic_only = true
	super(a, b, radius)
	_traffic_only = false


func _road_segment(a: Vector2, b: Vector2, radius: float) -> void:
	if not _traffic_only:
		super(a, b, radius)
		return
	var length := a.distance_to(b)
	var steps := ceili(length / 20.0)
	var start := a
	var h := _surface(start) + LIFT
	for i in steps:
		var end := a.lerp(b, (i + 1.0) / steps)
		var next := _surface(end) + LIFT
		streets.record(start, end, radius, h, next)
		start = end
		h = next
	_along += length


func _emit(pieces: Array, a: Vector2, b: Vector2, radius: float) -> bool:
	var corners := {}
	var first := _indices.size()
	for part in pieces:
		RoadCuts.split(part, _size / 64.0, _vertices.size(), corners, _indices)
	if _road_vertices + corners.size() > DRAPED_BUDGET:
		_indices.resize(first)
		_roads_full = true
		return false
	var along := a.direction_to(b)
	var across := along.orthogonal()
	for p: Vector2 in corners:
		var uv := Vector2(clampf((p - a).dot(across), -radius, radius), _along + (p - a).dot(along))
		_vertex(p, _surface(p) + LIFT, Vector3.UP, ROAD, uv, Vector2(0, radius))
	_road_vertices += corners.size()
	return true


# Earlier ribbons own their markings. Subtract their convex footprint one
# half-plane at a time; each outside piece stays convex for RoadCuts.split.
func _subtract(poly: PackedVector2Array, quad: PackedVector2Array, height: Callable, result: Array) -> void:
	var start := result.size()
	var inside := poly
	for edge in 4:
		var a := quad[edge - 1]
		var normal := a.direction_to(quad[edge]).orthogonal()
		# Joined bends and adjacent lanes can share an edge without
		# sharing area. Do not fragment a strip along these seams.
		var depth := 0.0
		var outside := PackedVector2Array()
		var rest := PackedVector2Array()
		for j in inside.size():
			var p := inside[j - 1]
			var q := inside[j]
			var h := normal.dot(p - a)
			var k := normal.dot(q - a)
			depth = minf(depth, k)
			if h * k < 0:
				var cross := p.lerp(q, h / (h - k))
				outside.append(cross)
				rest.append(cross)
			if k >= 0:
				outside.append(q)
			if k <= 0:
				rest.append(q)
		if rest.size() < 3 or depth >= -.0001:
			result.resize(start)
			result.append(poly)
			return
		if outside.size() >= 3:
			result.append(outside)
		inside = rest
	# Only remove shared pavement. A deck and a street can overlap in plan
	# without meeting, except where the approach lifts the street to deck level.
	if height != _height:
		var center := Vector2.ZERO
		for p in inside:
			center += p
		center /= inside.size()
		var grid := (center * (64.0 / _size)).round()
		var floor_m: float = approaches.get(cell * 64 + Vector2i(grid), 0.0)
		var sample := grid * (_size / 64.0)
		var other := maxf(floor_m, height.call(sample.x, sample.y))
		if absf(_node(grid) - other) > .1:
			result.resize(start)
			result.append(poly)
