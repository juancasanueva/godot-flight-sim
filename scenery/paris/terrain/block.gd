extends "res://scenery/rio/terrain/highways.gd"
## Haussmann's roofscape. Street walls stop at the cornice, a steep zinc
## mansard and a low upper slope rise behind it, and chimney stacks stand on
## the walls shared with the neighbours. Houses get hipped tile roofs.

const Paris := preload("res://scenery/paris/geo.gd")
const Survey := preload("res://scenery/paris/terrain/survey.gd")
const Groves := preload("res://scenery/paris/terrain/groves.gd")
const River := preload("res://scenery/paris/terrain/river.gd")

# Vertex alpha tells the facade shader what it is painting.
enum Kind { BLIND, HOUSE, FLATS, STONE }
const ALPHA := [0.0, 0.25, 0.5, 0.75]
const STONE_WALLS := [Color(0.50, 0.43, 0.325), Color(0.545, 0.475, 0.37), Color(0.455, 0.385, 0.285),
	Color(0.565, 0.505, 0.41), Color(0.48, 0.42, 0.33), Color(0.52, 0.44, 0.34)]
const RENDER := [Color(0.50, 0.45, 0.36), Color(0.54, 0.51, 0.45), Color(0.43, 0.36, 0.27),
	Color(0.38, 0.29, 0.21), Color(0.30, 0.17, 0.115), Color(0.47, 0.41, 0.33)]
const MODERN := [Color(0.50, 0.49, 0.46), Color(0.40, 0.385, 0.36), Color(0.45, 0.40, 0.33),
	Color(0.33, 0.24, 0.18), Color(0.55, 0.54, 0.52), Color(0.36, 0.37, 0.38)]
const WALLS := 620000
const CENTER := Vector2(2.340, 48.862)
const LEAF := [Color(0.062, 0.079, 0.031), Color(0.047, 0.068, 0.027), Color(0.052, 0.071, 0.033)]
const SPACING := 6.5 # Clearance of inferred trees from mapped ones, metres.

var river: River
## MultiMesh rows of the chimney stacks: transform and colour.
var stacks := PackedFloat32Array()
var stone_share := 1.0
## Solid footprints left without walls: beyond the budget or impossible to roof.
var skipped := 0
## Mapped trees: east, south, height and crown (see avenues.gd).
var avenues := PackedVector4Array()


func build_tile(records: Array, heights: Heights) -> void:
	building_budget = WALLS
	var middle := origin + Vector2.ONE * (_size * 0.5)
	var range_m := middle.distance_to(Paris.project(CENTER.x, CENTER.y))
	stone_share = lerpf(0.93, 0.22, smoothstep(2600.0, 8200.0, range_m))
	var start := origin # A function that used the block's own origin would keep it in memory.
	var ground := func(x: float, z: float) -> float: return heights.sample(start.x + x, start.y + z)
	_height = ground
	var shapes: PackedVector3Array = records[0]
	var i := 0
	while i < shapes.size():
		var count := int(shapes[i].x)
		_raise(shapes, i, count)
		i += count + 1
	var rest := records.duplicate()
	rest[0] = PackedVector3Array()
	super(rest, heights)
	_height = ground
	_plant_trees()


func _raise(shapes: PackedVector3Array, head: int, count: int) -> void:
	if _vertices.size() + 13 * count > building_budget:
		skipped += 1
		return
	var height := clampf(shapes[head].y, 2.5, 1000.0)
	var base := shapes[head].z if shapes[head].z < height else 0.0
	var ring := PackedVector2Array()
	var edges := PackedByteArray()
	ring.resize(count)
	edges.resize(count)
	var low := INF
	var high := -INF
	var axis := Vector2.RIGHT * 0.001
	var area := 0.0
	var center := Vector2.ZERO
	for i in count:
		var corner := shapes[head + 1 + i]
		var p := Vector2(corner.x, corner.y)
		ring[i] = p
		edges[i] = int(corner.z)
		var y: float = _height.call(p.x, p.y)
		low = minf(low, y)
		high = maxf(high, y)
		center += p
	for i in count:
		var edge := ring[i] - ring[i - 1]
		if edge.length_squared() > axis.length_squared() and edges[i] != Survey.Edge.SEAM:
			axis = edge
		area += (ring[i - 1] - ring[0]).cross(ring[i] - ring[0])
	area *= 0.5
	center /= count
	axis = axis.normalized()
	var place := center + origin
	var dice := hash(Vector2i(place * 2.0))
	var share := (dice & 1023) / 1023.0
	var tone := ((dice >> 10) & 255) / 255.0
	var seed_value := (1 + ((dice >> 3) & 0x3fff)) / 16400.0
	var kind := Kind.HOUSE
	var tints := RENDER
	if height >= 10.0:
		var stone := height <= 33.0 and base == 0 and share < stone_share and area < 9000.0
		# The palace and its peers are far larger than any apartment block.
		stone = stone or (height <= 33.0 and area >= 9000.0 and stone_share > 0.9 and count > 60)
		kind = Kind.STONE if stone else Kind.FLATS
		tints = STONE_WALLS if stone else MODERN
	elif area > 700.0:
		kind = Kind.FLATS
		tints = MODERN
	var tint: Color = tints[(dice >> 18) % tints.size()] * lerpf(0.88, 1.12, tone)
	tint.a = ALPHA[kind]
	var style := Vector2(seed_value, height - base)
	var top := high + height
	var bottom := high + base if base > 0 else low - 1.0

	# Lower slope, then upper slope: run and rise in metres.
	var runs := PackedFloat32Array()
	var rises := PackedFloat32Array()
	if kind == Kind.STONE:
		var storey := height / maxf(1.0, roundf(height / 3.1))
		runs.append_array([0.42 * storey, 2.7])
		rises.append_array([storey, 0.95])
	elif kind == Kind.HOUSE and area > 36.0 and base == 0:
		var extent := _extent(ring, axis)
		var run := clampf(minf(extent.x, extent.y) * 0.44, 1.2, 5.2)
		runs.append(run)
		rises.append(minf(run * 0.78, height * 0.52))
	var rings: Array[PackedVector2Array] = [ring]
	var levels := PackedFloat32Array([top])
	for step in runs.size():
		var inner := _inset(rings[-1], edges, runs[step])
		if inner.is_empty() and step == 0:
			inner = _inset(ring, edges, runs[step] * 0.5)
			rises[step] *= 0.5 if kind == Kind.HOUSE else 1.0
		if inner.is_empty():
			break
		rings.append(inner)
		levels.append(top)
		for i in levels.size() - 1:
			levels[i] -= rises[step]
	var cap := Geometry2D.triangulate_polygon(Transform2D(0.0, -rings[-1][0]) * rings[-1])
	while cap.is_empty() and rings.size() > 1:
		rings.pop_back()
		levels.remove_at(levels.size() - 1)
		levels[-1] = top
		cap = Geometry2D.triangulate_polygon(Transform2D(0.0, -rings[-1][0]) * rings[-1])
	if cap.is_empty():
		skipped += 1
		return
	var frame := Transform2D(axis, -axis.orthogonal(), center).affine_inverse()
	var start := _vertices.size()
	for p in rings[-1]:
		_vertex(p, top, Vector3.UP, tint, frame * p, style)
	for index in cap:
		_indices.append(start + index)

	var datum := bottom - high - base
	var blind := tint
	blind.a = ALPHA[Kind.BLIND]
	for i in count:
		if edges[i] == Survey.Edge.SEAM:
			continue
		var a := ring[i - 1]
		var b := ring[i]
		var span := a.distance_to(b)
		if span < 0.05:
			continue
		var normal := Vector3(b.y - a.y, 0, a.x - b.x) / span
		if edges[i] != Survey.Edge.FREE and base == 0 and height >= 6.0:
			# Shared walls have no windows and carry on up to the ridge.
			_wall(a, b, bottom, top, normal, blind, 0.0, span, datum, style)
			if edges[i] == Survey.Edge.STACK and span > 5.5 and kind != Kind.FLATS:
				_chimney(a, b, span, top, dice + i)
			continue
		_wall(a, b, bottom, levels[0], normal, tint, 0.0, span, datum, style)
		for step in range(1, rings.size()):
			var c := rings[step][i - 1]
			var d := rings[step][i]
			var e := rings[step - 1][i - 1]
			var f := rings[step - 1][i]
			_slope(e, f, d, c, levels[step - 1], levels[step], normal, tint, a, b, span,
					step == 1 and kind == Kind.STONE, levels[0] - high - base, style)


func _wall(a: Vector2, b: Vector2, bottom: float, top: float, normal: Vector3, tint: Color,
		from: float, to: float, foot: float, style: Vector2) -> void:
	var rise := foot + top - bottom
	_vertex(a, bottom, normal, tint, Vector2(from, foot), style)
	_vertex(b, bottom, normal, tint, Vector2(to, foot), style)
	_vertex(b, top, normal, tint, Vector2(to, rise), style)
	_vertex(a, top, normal, tint, Vector2(from, rise), style)
	_quad()


# Mansards continue the facade's window grid; tiled and zinc slopes measure
# their courses down from the ridge.
func _slope(a: Vector2, b: Vector2, c: Vector2, d: Vector2, low: float, high: float, out: Vector3,
		tint: Color, left: Vector2, right: Vector2, span: float, attic: bool, storey: float, style: Vector2) -> void:
	var run := maxf(0.01, absf((d - a).dot(Vector2(out.x, out.z))))
	var rise := high - low
	var normal := (out * rise + Vector3.UP * run).normalized()
	var along := left.direction_to(right)
	var length := Vector2(run, rise).length()
	var first := _vertices.size()
	var level := 0
	for p: Vector2 in [a, b, c, d]:
		var x := clampf((p - left).dot(along), -4.0, span + 4.0)
		var upper := level >= 2
		var uv := Vector2(x, storey + (rise if upper else 0.0)) if attic else Vector2(x, 0.3 + (0.0 if upper else length))
		_vertex(p, high if upper else low, normal, tint, uv, style)
		level += 1
	_quad()


func _extent(ring: PackedVector2Array, axis: Vector2) -> Vector2:
	var box := Rect2(Vector2(ring[0].dot(axis), ring[0].cross(axis)), Vector2.ZERO)
	for p in ring:
		box = box.expand(Vector2(p.dot(axis), p.cross(axis)))
	return box.size


# Move every free edge inwards and keep the shared ones in place. Returns
# nothing when the roof would fold over itself.
static func _inset(ring: PackedVector2Array, edges: PackedByteArray, run: float) -> PackedVector2Array:
	var count := ring.size()
	var result := PackedVector2Array()
	result.resize(count)
	for i in count:
		var p := ring[i]
		var before := p - ring[i - 1]
		var after := ring[(i + 1) % count] - p
		var m := Vector2(-before.y, before.x).normalized()
		var n := Vector2(-after.y, after.x).normalized()
		var k := run if edges[i] == Survey.Edge.FREE else 0.0
		var l := run if edges[(i + 1) % count] == Survey.Edge.FREE else 0.0
		var det := m.cross(n)
		var shift: Vector2
		if absf(det) < 0.12:
			shift = (m + n).normalized() * minf(k, l)
		else:
			shift = Vector2(k * n.y - l * m.y, l * m.x - k * n.x) / det
			if shift.length_squared() > 7.0 * run * run:
				return PackedVector2Array()
		result[i] = p + shift
	var before_area := 0.0
	var after_area := 0.0
	for i in count:
		var old := ring[i] - ring[i - 1]
		var new := result[i] - result[i - 1]
		if old.dot(new) < 0.0 and old.length_squared() > 0.01:
			return PackedVector2Array()
		before_area += (ring[i - 1] - ring[0]).cross(ring[i] - ring[0])
		after_area += (result[i - 1] - ring[0]).cross(result[i] - ring[0])
	if after_area < 0.03 * before_area:
		return PackedVector2Array()
	return result


func _chimney(a: Vector2, b: Vector2, span: float, top: float, dice: int) -> void:
	var along := a.direction_to(b)
	var count := clampi(roundi(span / 9.0), 1, 3)
	for i in count:
		var p := a.lerp(b, (i + 0.5) / count) + along * (((dice >> (i * 3)) & 7) * 0.12 - 0.42)
		var tall := 0.82 + 0.05 * ((dice >> (i * 4)) & 7)
		var tone := 0.72 + 0.05 * ((dice >> (i * 2 + 3)) & 7)
		var side := along.orthogonal()
		stacks.append_array(PackedFloat32Array([
			along.x, 0, side.x, p.x, 0, tall, 0, top, along.y, 0, side.y, p.y,
			tone, tone * 0.97, tone * 0.92, 1]))


# The central districts already hold every crown seen in the photograph.
func _complete() -> bool:
	return Groves.CORE.has_point(cell)


# Mapped trees come first, so thinning by distance removes the inferred ones
# around them before it touches an avenue.
func _plant_trees() -> void:
	var grown := [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
	var taken := {}
	for tree in avenues:
		var dice := hash(Vector2(tree.x, tree.y))
		var spread: float = tree.z * [0.70, 0.62, 0.52][int(tree.w)]
		_grow(grown[int(tree.w)], Vector2(tree.x, tree.y), clampf(spread, 3.4, 13.0), tree.z, dice, int(tree.w))
		taken[Vector2i((Vector2(tree.x, tree.y) / SPACING).floor())] = true
	for source: PackedFloat32Array in stands if stands and not _complete() else []:
		for i in range(0, source.size(), 16):
			var p := Vector2(source[i + 3], source[i + 11])
			if river and river.depth(origin + p) > -2.5:
				continue
			var cell := Vector2i((p / SPACING).floor())
			var crowded := false
			for y in range(-1, 2):
				for x in range(-1, 2):
					crowded = crowded or taken.has(cell + Vector2i(x, y))
			if crowded:
				continue
			var dice := hash(p)
			var share := (dice & 1023) / 1023.0
			var kind := 2 if share < 0.05 else (0 if share < 0.45 else 1)
			var height := 10.0 + 8.5 * ((dice >> 10) & 255) / 255.0
			_grow(grown[kind], p, height * [0.94, 0.88, 0.5][kind], height, dice, kind)
	stands = grown if grown[0].size() + grown[1].size() + grown[2].size() > 0 else null


func _grow(rows: PackedFloat32Array, p: Vector2, width: float, height: float, dice: int, kind: int) -> void:
	var angle := (dice >> 5 & 255) * TAU / 256.0
	var c := cos(angle) * width
	var s := sin(angle) * width
	var tone := 0.74 + 0.52 * ((dice >> 18) & 255) / 255.0
	var warm := 0.88 + 0.30 * ((dice >> 13) & 31) / 31.0
	var leaf: Color = LEAF[kind]
	rows.append_array(PackedFloat32Array([
		c, 0, s, p.x, 0, height, 0, _height.call(p.x, p.y), -s, 0, c, p.y,
		leaf.r * tone * warm, leaf.g * tone, leaf.b * tone, 1]))
