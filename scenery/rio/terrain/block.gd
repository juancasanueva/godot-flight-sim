extends "res://scenery/nyc/terrain/block.gd"
## Match the footprint of every road to the triangles of the relief mesh.
## Grid intersections, not DEM pixel centres, are the visible ground vertices.

# Offline strips gain shared vertices at relief creases. Keep a separate cap
# for these fixed survey cells; streamed vectors retain their original budget.
# The densest of the 576 bundled districts uses 32,416 vertices.
const DRAPED_BUDGET := 36000
const LIFT := 0.35
const AXES := [Vector2.RIGHT, Vector2.DOWN, Vector2.ONE]
var _grids := {}
var _grid: Dictionary


func _road_segment(a: Vector2, b: Vector2, radius: float) -> void:
	var length := a.distance_to(b)
	if length < 0.001 or _road_vertices >= DRAPED_BUDGET:
		return
	# The inherited block supplies distinct samplers for streets and raised decks.
	if not _grids.has(_height):
		_grids[_height] = {}
	_grid = _grids[_height]
	var along := a.direction_to(b)
	var across := along.orthogonal()
	var side := across * radius
	var outline := _clip(PackedVector2Array([a + side, b + side, b - side, a - side]))
	if outline.size() < 3:
		return
	var corners := {}
	var first := _indices.size()
	_drape(outline, 0, corners)
	if _road_vertices + corners.size() > DRAPED_BUDGET:
		_indices.resize(first)
		return
	_road_vertices += corners.size()
	for p: Vector2 in corners:
		var uv := Vector2((p - a).dot(across), _along + (p - a).dot(along))
		_vertex(p, _surface(p) + LIFT, Vector3.UP, ROAD, uv, Vector2(0, radius))
	# Keep the traffic and lamp spacing independent of the triangle count.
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


# Clip convex strips along grid lines x, z, then x+z (the PlaneMesh diagonal).
# Split near the middle so even a long motorway has shallow recursion.
func _drape(poly: PackedVector2Array, axis: int, corners: Dictionary) -> void:
	var step := _size / 64.0
	while axis < AXES.size():
		var normal: Vector2 = AXES[axis]
		var lo := INF
		var hi := -INF
		for p in poly:
			var d := normal.dot(p)
			lo = minf(lo, d)
			hi = maxf(hi, d)
		var cut := roundf((lo + hi) * 0.5 / step) * step
		if cut <= lo + 0.001 or cut >= hi - 0.001:
			axis += 1
			continue
		var left := PackedVector2Array()
		var right := PackedVector2Array()
		for i in poly.size():
			var a := poly[i - 1]
			var b := poly[i]
			var da := normal.dot(a) - cut
			var db := normal.dot(b) - cut
			if da * db < 0.0:
				var cross := a.lerp(b, da / (da - db))
				left.append(cross)
				right.append(cross)
			if db <= 0.0:
				left.append(b)
			if db >= 0.0:
				right.append(b)
		_drape(left, axis, corners)
		_drape(right, axis, corners)
		return
	var base := _vertices.size()
	var fan := PackedInt32Array()
	for p in poly:
		if not corners.has(p):
			corners[p] = base + corners.size()
		fan.append(corners[p])
	for i in range(2, fan.size()):
		_indices.append_array([fan[0], fan[i - 1], fan[i]])


func _surface(p: Vector2) -> float:
	var grid := p * (64.0 / _size)
	var cell := grid.floor().min(Vector2(63, 63))
	var f := grid - cell
	var east := _node(cell + Vector2.RIGHT)
	var south := _node(cell + Vector2.DOWN)
	if f.x + f.y <= 1.0:
		return _node(cell) * (1.0 - f.x - f.y) + east * f.x + south * f.y
	return _node(cell + Vector2.ONE) * (f.x + f.y - 1.0) + south * (1.0 - f.x) + east * (1.0 - f.y)


func _node(cell: Vector2) -> float:
	if not _grid.has(cell):
		var p := cell * (_size / 64.0)
		_grid[cell] = _height.call(p.x, p.y)
	return _grid[cell]
