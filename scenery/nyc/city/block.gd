extends "res://scenery/paris/terrain/block.gd"
## New York's roofscape: parapets around tarred roofs, water tanks, stair
## bulkheads and cooling plant, with pitched roofs only on the outer houses.

const NewYork := preload("res://scenery/nyc/geo.gd")
const Styles := preload("res://scenery/nyc/city/styles.gd")
const Rooftops := preload("res://scenery/nyc/city/rooftops.gd")
const Style := Styles.Kind
const CORE := Rect2i(10, 6, 6, 8) # Districts whose every crown is in trees.res.
const BOX := [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]

## MultiMesh rows for each of the rooftop models, transform and colour.
var fittings: Array[PackedFloat32Array] = []


func build_tile(records: Array, heights: Heights) -> void:
	for i in Rooftops.NAMES.size():
		fittings.append(PackedFloat32Array())
	super(records, heights)
	# The towers' walls belong to the permanent skyline; their roofs are
	# furnished along with the streets below.
	if records.size() > 4:
		var shapes: PackedVector3Array = records[4]
		var i := 0
		while i < shapes.size():
			var count := int(shapes[i].x)
			_crown(shapes, i, count)
			i += count + 1


func _crown(shapes: PackedVector3Array, head: int, count: int) -> void:
	var ring := PackedVector2Array()
	var high := -INF
	var area := 0.0
	for i in count:
		ring.append(Vector2(shapes[head + 1 + i].x, shapes[head + 1 + i].y))
		high = maxf(high, _height.call(ring[i].x, ring[i].y))
	for i in count:
		area += (ring[i - 1] - ring[0]).cross(ring[i] - ring[0]) * 0.5
	var code := int(shapes[head + 1].z) >> 3
	_furnish(ring, high + shapes[head].y - 1.1, area, shapes[head].y, Styles.kind(code), Styles.tint(code),
			Styles.identity(ring, _size, origin))


func _raise(shapes: PackedVector3Array, head: int, count: int) -> void:
	if _vertices.size() + 13 * count > building_budget:
		skipped += 1
		return
	var height := clampf(shapes[head].y, 2.5, 1000.0)
	var base := shapes[head].z if shapes[head].z < height else 0.0
	var code := int(shapes[head + 1].z) >> 3
	var kind := Styles.kind(code)
	var ring := PackedVector2Array()
	var edges := PackedByteArray()
	ring.resize(count)
	edges.resize(count)
	var low := INF
	var high := -INF
	for i in count:
		var corner := shapes[head + 1 + i]
		var p := Vector2(corner.x, corner.y)
		ring[i] = p
		edges[i] = int(corner.z) & 7
		var y: float = _height.call(p.x, p.y)
		low = minf(low, y)
		high = maxf(high, y)
	var axis := Vector2.RIGHT * 0.001
	var area := 0.0
	var center := Vector2.ZERO
	for i in count:
		var edge := ring[i] - ring[i - 1]
		if edge.length_squared() > axis.length_squared() and edges[i] != Survey.Edge.SEAM:
			axis = edge
		area += (ring[i - 1] - ring[0]).cross(ring[i] - ring[0]) * 0.5
		center += ring[i]
	axis = axis.normalized()
	center /= count
	var dice := Styles.identity(ring, _size, origin)
	var tint := Styles.tint(code)
	tint.a = kind / 7.0
	# A negative identity marks a part that stands on another roof.
	var style := Vector2((1 + ((dice >> 3) & 0x3fff)) / 16400.0 * (1.0 if base == 0 else -1.0), height - base)
	var top := high + height
	var bottom := high + base if base > 0 else low - 1.0
	var eaves := top
	var roof := ring
	var level := top
	var pitched := kind == Style.HOUSE and base == 0 and area > 36.0 and area < 700.0
	if pitched:
		var extent := _extent(ring, axis)
		var run := clampf(minf(extent.x, extent.y) * 0.46, 1.2, 5.4)
		var rise := minf(run * (0.55 + 0.35 * (dice >> 7 & 3) / 3.0), height * 0.5)
		roof = _inset(ring, edges, run)
		if roof.is_empty():
			run *= 0.5
			rise *= 0.5
			roof = _inset(ring, edges, run)
		if roof.is_empty():
			roof = ring
			pitched = false
		else:
			eaves = top - rise
	if not pitched and height - base > 6.0:
		# The wall carries on past the roof as its parapet.
		level = top - (1.1 if height > 11.0 else 0.6)
	var cap := Geometry2D.triangulate_polygon(Transform2D(0.0, -roof[0]) * roof)
	if cap.is_empty() and pitched:
		roof = ring
		pitched = false
		eaves = top
		cap = Geometry2D.triangulate_polygon(Transform2D(0.0, -roof[0]) * roof)
	if cap.is_empty():
		skipped += 1
		return
	var frame := Transform2D(axis, -axis.orthogonal(), center).affine_inverse()
	var start := _vertices.size()
	for p in roof:
		_vertex(p, level, Vector3.UP, tint, frame * p, style)
	for index in cap:
		_indices.append(start + index)

	var datum := bottom - high - base
	var blind := tint
	blind.a = 0.0
	for i in count:
		if edges[i] == Survey.Edge.SEAM:
			continue
		var a := ring[i - 1]
		var b := ring[i]
		var span := a.distance_to(b)
		if span < 0.05:
			continue
		var normal := Vector3(b.y - a.y, 0, a.x - b.x) / span
		if edges[i] != Survey.Edge.FREE and base == 0 and height < 60.0:
			_wall(a, b, bottom, top, normal, blind, 0.0, span, datum, style)
			continue
		_wall(a, b, bottom, eaves, normal, tint, 0.0, span, datum, style)
		if pitched:
			_slope(a, b, roof[i], roof[i - 1], eaves, top, normal, tint, a, b, span, false, 0.0, style)
	if height >= 40.0:
		_penthouse(ring, axis, level, area, height, tint, style, dice)
	elif not fittings.is_empty() and not pitched:
		_furnish(ring, level, area, height, kind, tint, dice)


# Lift machinery behind the parapet: part of the skyline, so never hidden.
func _penthouse(ring: PackedVector2Array, axis: Vector2, level: float, area: float, height: float,
		tint: Color, style: Vector2, dice: int) -> void:
	if area < 260.0:
		return
	var across := -axis.orthogonal()
	var extent := _extent(ring, axis)
	var middle := _middle(ring)
	var half := Vector2(minf(extent.x * 0.24, 17.0), minf(extent.y * 0.25, 13.0)) * (0.8 + 0.3 * (dice >> 9 & 7) / 7.0)
	var corners := PackedVector2Array()
	for corner: Vector2 in BOX:
		var p := middle + axis * corner.x * half.x + across * corner.y * half.y
		if not Geometry2D.is_point_in_polygon(p, ring):
			return
		corners.append(p)
	var rise := clampf(height * 0.045, 3.6, 9.0) + 1.1
	var blind := tint
	blind.a = 0.0
	var first := _vertices.size()
	for p in corners:
		_vertex(p, level + rise, Vector3.UP, tint, p - middle, style)
	for index in Geometry2D.triangulate_polygon(Transform2D(0.0, -middle) * corners):
		_indices.append(first + index)
	for i in 4:
		var a := corners[i - 1]
		var b := corners[i]
		var normal := Vector3(b.y - a.y, 0, a.x - b.x).normalized()
		_wall(a, b, level, level + rise, normal, blind, 0.0, a.distance_to(b), 0.0, style)


# The middle of the outline if it lies inside, or of its largest triangle.
static func _middle(ring: PackedVector2Array) -> Vector2:
	var center := Vector2.ZERO
	for p in ring:
		center += p
	center /= ring.size()
	if Geometry2D.is_point_in_polygon(center, ring):
		return center
	var cap := Geometry2D.triangulate_polygon(Transform2D(0.0, -ring[0]) * ring)
	var best := 0.0
	for i in range(0, cap.size(), 3):
		var a := ring[cap[i]]
		var b := ring[cap[i + 1]]
		var c := ring[cap[i + 2]]
		var area := absf((b - a).cross(c - a))
		if area > best:
			best = area
			center = (a + b + c) / 3.0
	return center


# Tanks on anything too tall for the mains, a stair bulkhead on nearly every
# walk-up, fans and cooling towers on offices and shops.
func _furnish(ring: PackedVector2Array, level: float, area: float, height: float, kind: int, tint: Color, dice: int) -> void:
	if area < 60.0 or height < 8.0 or kind == Style.HOUSE:
		return
	var axis := Vector2.RIGHT * 0.001
	for i in ring.size():
		var edge := ring[i] - ring[i - 1]
		if edge.length_squared() > axis.length_squared():
			axis = edge
	axis = axis.normalized()
	var middle := _middle(ring)
	var extent := _extent(ring, axis)
	var tall := height > 19.0 and height < 150.0
	var old := kind == Style.BRICK or kind == Style.MASONRY or kind == Style.LOFT
	if tall and old and area > 170.0 and dice >> 4 & 15 < 11:
		var spots := 1 + int(area > 900.0 and dice >> 8 & 1) + int(area > 2200.0)
		for i in spots:
			_fit(Rooftops.TANK, ring, middle, axis, extent, dice + i * 7919, level,
					0.86 + 0.34 * (dice >> 11 & 7) / 7.0, Color(0.23, 0.155, 0.10) * (0.7 + 0.6 * (dice >> 14 & 7) / 7.0))
	if height < 60.0 and kind != Style.GLASS and dice >> 5 & 7 < 6:
		for i in 1 + int(area > 700.0):
			_fit(Rooftops.HUT, ring, middle, axis, extent, dice * 3 + i * 104729, level, 1.0, tint * 0.92)
	if area > 340.0 or kind == Style.GLASS or kind == Style.SLAB:
		for i in clampi(int(area / 650.0), 1, 5):
			_fit(Rooftops.PLANT, ring, middle, axis, extent, dice * 5 + i * 15485863, level,
					0.85 + 0.5 * (dice >> (i + 3) & 7) / 7.0, Color(0.36, 0.37, 0.37))


func _fit(model: int, ring: PackedVector2Array, middle: Vector2, axis: Vector2, extent: Vector2,
		seed_value: int, level: float, size: float, tint: Color) -> void:
	var dice := hash(seed_value)
	var across := axis.orthogonal()
	var reach: float = Rooftops.RADIUS[model] * size
	for attempt in 3:
		var spread := Vector2((dice & 255) / 255.0 - 0.5, (dice >> 8 & 255) / 255.0 - 0.5) * (0.78 - 0.26 * attempt)
		var p := middle + axis * spread.x * extent.x + across * spread.y * extent.y
		var clear := true
		for corner: Vector2 in BOX:
			clear = clear and Geometry2D.is_point_in_polygon(p + (axis * corner.x + across * corner.y) * reach, ring)
		if clear:
			var along := axis * size
			var side := across * size
			fittings[model].append_array(PackedFloat32Array([
				along.x, 0, side.x, p.x, 0, size, 0, level, along.y, 0, side.y, p.y,
				tint.r, tint.g, tint.b, 1]))
			return
		dice = hash(dice)


func _complete() -> bool:
	return CORE.has_point(cell)
