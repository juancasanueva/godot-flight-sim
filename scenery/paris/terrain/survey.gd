extends "res://scenery/nyc/terrain/survey.gd"
## Paris keeps what makes its blocks read from the air: courtyards, party
## walls and the exact banks of the Seine.
##
## The spare third coordinate of each building corner describes the wall that
## ends there: free, shared with a neighbour, or shared and carrying the
## chimney stack of the pair.

enum Edge { FREE, PARTY, STACK, SEAM }

const MAX_RING := 2400 # The Louvre needs well over a thousand corners.
const COURTYARD := 16.0 # Smallest open well, square metres.
const FINE := 256 # River samples along each side of a district.
const REACH := 40.0 # Metres covered by the river's distance field.
const DROP := 8.0

var outlines: Array[PackedVector2Array] = []
var rivers: Array[PackedVector2Array] = []
var lakes: Array[PackedVector2Array] = []
## Signed distance to the bank, 128 at the wall and higher over the water.
var banks := PackedByteArray()
var _pending := PackedVector2Array()
var _wells: Array[PackedVector2Array] = []
var _height_tags := {}
var _drops: Array[PackedVector2Array] = []


func compile(index: Vector2i, dir: String, zones: Array) -> bool:
	var origin: Vector2 = _geo.BOUNDS.position + Vector2(index) * _side
	for outline in outlines:
		var local := Transform2D(0.0, -origin) * outline
		var box := Rect2(local[0], Vector2.ZERO)
		for p in local:
			box = box.expand(p)
		if box.intersects(Rect2(Vector2.ZERO, Vector2.ONE * _side)):
			_drops.append(local)
	if not super(index, dir, zones):
		return false
	_flush()
	_settle()
	buildings = _mark(buildings, false)
	towers = _mark(towers, true)
	records[0] = buildings
	records[4] = towers
	records[5] = _collision_index()
	banks = _distance_field()
	return true


## Every footprint is in place; the shared walls are not marked yet.
func _settle() -> void:
	pass


func _collect(kind: int, path: PackedVector2Array, props: Dictionary) -> void:
	if props.layer != "building":
		_flush()
		if props.layer == "water":
			if props.get("class") == "river":
				rivers.append(path)
			else:
				_lake(path)
		super(kind, path, props)
		return
	if path.size() > MAX_RING:
		return
	cover.record(kind, path, props)
	var area := 0.0
	for i in path.size():
		area += path[i - 1].cross(path[i])
	if area > 0:
		_flush()
		_pending = path
		_height_tags = props
	elif area < -2.0 * COURTYARD and not _pending.is_empty():
		_wells.append(path)


func _flush() -> void:
	var path := _pending
	_pending = PackedVector2Array()
	var wells := _wells
	_wells = []
	if path.is_empty():
		return
	var inside := Rect2(Vector2.ONE * 0.2, Vector2.ONE * (_side - 0.4))
	path = tile._clip(path)
	for well in wells:
		var whole := true
		for p in well:
			whole = whole and inside.has_point(p)
		if whole and path.size() + well.size() < MAX_RING:
			path = bridge(path, well)
	if path.size() < 3 or path.size() > MAX_RING or _dropped(path):
		return
	_footprint(path, _height_tags)


func _dropped(path: PackedVector2Array) -> bool:
	if _drops.is_empty():
		return false
	var center := Vector2.ZERO
	for p in path:
		center += p
	center /= path.size()
	for outline in _drops:
		if Geometry2D.is_point_in_polygon(center, outline):
			return true
		var inside := 0
		for p in path:
			inside += int(Geometry2D.is_point_in_polygon(p, outline))
		if inside * 3 > path.size() * 2:
			return true
	return false


## Join a courtyard to the outside ring along a hairline cut, so roofs and
## contact treat the pair as a single simple polygon.
static func bridge(ring: PackedVector2Array, well: PackedVector2Array) -> PackedVector2Array:
	var best := INF
	var from := 0
	var to := 0
	for i in ring.size():
		for j in well.size():
			var d := ring[i].distance_squared_to(well[j])
			if d < best and _clear(ring, well, i, j):
				best = d
				from = i
				to = j
	if best == INF:
		return ring
	var gap := ring[from].direction_to(well[to]).orthogonal() * 0.01
	var joined := ring.slice(0, from + 1)
	for k in well.size() + 1:
		joined.append(well[(to + k) % well.size()] + (gap if k == well.size() else Vector2.ZERO))
	joined.append(ring[from] + gap)
	joined.append_array(ring.slice(from + 1))
	return joined


static func _clear(ring: PackedVector2Array, well: PackedVector2Array, i: int, j: int) -> bool:
	var a := ring[i]
	var b := well[j]
	for path in [ring, well]:
		for k in path.size():
			var p: Vector2 = path[k - 1]
			var q: Vector2 = path[k]
			if p == a or q == a or p == b or q == b:
				continue
			if Geometry2D.segment_intersects_segment(a, b, p, q) != null:
				return false
	return true


# Test a point just outside each wall against the neighbours in its bin.
func _mark(source: PackedVector3Array, sky: bool) -> PackedVector3Array:
	var shapes := source.duplicate()
	var i := 0
	while i < shapes.size():
		var head := i
		var count := int(shapes[head].x)
		var top := shapes[head].y
		var base := shapes[head].z
		for k in count:
			var b := shapes[head + 1 + k]
			var a := shapes[head + 1 + (k + count - 1) % count]
			var p := Vector2(a.x, a.y)
			var q := Vector2(b.x, b.y)
			var edge := Edge.FREE
			if _cut(shapes, head, count, k):
				edge = Edge.SEAM
			elif _on_border(p, q):
				edge = Edge.PARTY
			elif base == 0 and p.distance_to(q) > 1.5:
				var out := Vector2(q.y - p.y, p.x - q.x).normalized() * 0.7
				edge = _beside(p.lerp(q, 0.5) + out, top, ~head if sky else head)
			shapes[head + 1 + k].z = edge
		i += count + 1
	return shapes


# Both sides of the hairline cut have a twin a centimetre away.
static func _cut(shapes: PackedVector3Array, head: int, count: int, k: int) -> bool:
	var b := shapes[head + 1 + k]
	var a := shapes[head + 1 + (k + count - 1) % count]
	for j in count:
		var c := shapes[head + 1 + (j + count - 1) % count]
		var d := shapes[head + 1 + j]
		if j != k and absf(a.x - d.x) < 0.03 and Vector2(a.x - d.x, a.y - d.y).length() < 0.03 and Vector2(b.x - c.x, b.y - c.y).length() < 0.03:
			return true
	return false


func _on_border(a: Vector2, b: Vector2) -> bool:
	for axis in 2:
		for edge: float in [0.0, _side]:
			if absf(a[axis] - edge) < 0.01 and absf(b[axis] - edge) < 0.01:
				return true
	return false


func _beside(point: Vector2, top: float, own: int) -> Edge:
	var bin := Block.bin_at(point, _side)
	var result := Edge.FREE
	for address in _bins[bin.y * Block.BINS + bin.x]:
		if address == own:
			continue
		var shapes := towers if address < 0 else buildings
		var head := ~address if address < 0 else address
		var height := shapes[head].y
		# A low annexe leaves the street wall above it open.
		if shapes[head].z > 0 or height < minf(top * 0.6, top - 5.0):
			continue
		var ring := PackedVector2Array()
		for k in int(shapes[head].x):
			ring.append(Vector2(shapes[head + k + 1].x, shapes[head + k + 1].y))
		if Geometry2D.is_point_in_polygon(point, ring):
			if height < top or (height == top and address > own):
				return Edge.STACK
			result = Edge.PARTY
	return result


func _lake(path: PackedVector2Array) -> void:
	var area := 0.0
	for i in path.size():
		area += path[i - 1].cross(path[i])
	if area > 240.0:
		var clipped := tile._clip(path)
		if clipped.size() >= 3:
			lakes.append(clipped)
	elif area < -240.0 and not lakes.is_empty():
		var inside := Rect2(Vector2.ONE * 0.2, Vector2.ONE * (_side - 0.4))
		for p in path:
			if not inside.has_point(p):
				return
		if Geometry2D.is_point_in_polygon(path[0], lakes[-1]):
			lakes[-1] = bridge(lakes[-1], path)


## Bank edges in local metres, without the cuts made by the tile's buffer.
func shores() -> Array[PackedVector2Array]:
	var result: Array[PackedVector2Array] = []
	for path in rivers:
		for i in path.size():
			var a := path[i - 1]
			var b := path[i]
			var artificial := false
			for axis in 2:
				artificial = artificial or (absf(a[axis] - b[axis]) < 0.05
						and (a[axis] < -DROP or a[axis] > _side + DROP))
			if not artificial and a.distance_squared_to(b) > 0.0001:
				result.append(PackedVector2Array([a, b]))
	return result


## Winding of the outlines around each sample; above zero is water.
func _raster(paths: Array[PackedVector2Array]) -> PackedInt32Array:
	var pitch := _side / FINE
	var wet := PackedInt32Array()
	wet.resize(FINE * FINE)
	for path in paths:
		var signum := -1 if Geometry2D.is_polygon_clockwise(path) else 1
		for y in FINE:
			var row := (y + 0.5) * pitch
			var crossings := PackedFloat32Array()
			for i in path.size():
				var a := path[i - 1]
				var b := path[i]
				if (a.y > row) != (b.y > row):
					crossings.append(lerpf(a.x, b.x, inverse_lerp(a.y, b.y, row)) / pitch)
			crossings.sort()
			for i in range(0, crossings.size() - 1, 2):
				for x in range(maxi(0, roundi(crossings[i])), mini(FINE, roundi(crossings[i + 1]))):
					wet[y * FINE + x] += signum
	return wet


func _wet() -> PackedInt32Array:
	return _raster(rivers)


func _distance_field() -> PackedByteArray:
	if rivers.is_empty():
		return PackedByteArray()
	var pitch := _side / FINE
	var wet := _wet()
	var near := PackedFloat32Array()
	near.resize(FINE * FINE)
	near.fill(REACH)
	for edge in shores():
		var box := Rect2(edge[0], Vector2.ZERO).expand(edge[1]).grow(REACH)
		var first := (box.position / pitch).floor().max(Vector2.ZERO)
		var last := (box.end / pitch).ceil().min(Vector2.ONE * FINE)
		for y in range(int(first.y), int(last.y)):
			for x in range(int(first.x), int(last.x)):
				var p := (Vector2(x, y) + Vector2.ONE * 0.5) * pitch
				var d := p.distance_to(Geometry2D.get_closest_point_to_segment(p, edge[0], edge[1]))
				var i := y * FINE + x
				if d < near[i]:
					near[i] = d
	var field := PackedByteArray()
	field.resize(FINE * FINE)
	for i in field.size():
		field[i] = clampi(roundi(128.0 + (1.0 if wet[i] > 0 else -1.0) * near[i] / REACH * 127.0), 1, 255)
	return field
