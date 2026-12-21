extends RefCounted
## Worker-local mesh buffers. Only the completed attribute arrays cross to
## the main thread; no scene or rendering objects are touched here.

const MVT := preload("res://scenery/world/mvt.gd")
const Canopy := preload("res://scenery/world/canopy.gd")
const Streets := preload("res://scenery/world/streets.gd")
const MAX_VERTICES := 160000
# Protobuf layers can arrive in either order. Keep the same total cap,
# reserving more room for extruded walls than for flat road ribbons.
const ROAD_BUDGET := 32000
const BUILDING_BUDGET := MAX_VERTICES - ROAD_BUDGET
const ROAD := Color(0.24, 0.24, 0.23)
const WALL := Color(0.57, 0.53, 0.48)
const ROOF := Color(0.43, 0.40, 0.37)
const WIDTH := MVT.WIDTH

var arrays: Array = []
var canopy: Canopy
var streets: Streets
var _along := 0.0
var _road_vertices := 0
var _size: float
var _height: Callable
var _vertices: PackedVector3Array
var _normals: PackedVector3Array
var _colors: PackedColorArray
var _uv: PackedVector2Array
var _styles: PackedVector2Array
var _indices: PackedInt32Array


func build(data: PackedByteArray, size: float, height_at: Callable) -> bool:
	arrays = []
	_road_vertices = 0
	_vertices = PackedVector3Array()
	_normals = PackedVector3Array()
	_colors = PackedColorArray()
	_uv = PackedVector2Array()
	_styles = PackedVector2Array()
	_indices = PackedInt32Array()
	_size = size
	_height = height_at
	canopy = Canopy.new(size)
	streets = Streets.new()
	var decoder := MVT.new()
	if not decoder.decode(data, size, _path, true):
		canopy = null
		streets = null
		return false
	if not decoder.cover_valid:
		canopy = null
	finish()
	return true


func finish() -> void:
	if not _vertices.is_empty():
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = _vertices
		arrays[Mesh.ARRAY_NORMAL] = _normals
		arrays[Mesh.ARRAY_COLOR] = _colors
		arrays[Mesh.ARRAY_TEX_UV] = _uv
		arrays[Mesh.ARRAY_TEX_UV2] = _styles
		arrays[Mesh.ARRAY_INDEX] = _indices


func _path(kind: int, path: PackedVector2Array, props: Dictionary) -> void:
	# Record exclusions even when there is no more geometry budget.
	canopy.record(kind, path, props)
	if props.layer == "building":
		if path.size() <= 128 and _vertices.size() - _road_vertices + 5 * path.size() <= BUILDING_BUDGET:
			_building(path, props)
	elif props.layer == "transportation" and props.get("brunnel") != "tunnel" and WIDTH.has(props.get("class")):
		var width: float = WIDTH[props["class"]]
		streets.begin_path()
		_along = 0.0
		for i in range(1, path.size()):
			if _road_vertices >= ROAD_BUDGET:
				break
			_road(path[i-1], path[i], width * 0.5)


func _vertex(p: Vector2, height: float, normal: Vector3, color: Color,
		uv: Vector2, style: Vector2) -> void:
	_vertices.append(Vector3(p.x, height, p.y))
	_normals.append(normal)
	_colors.append(color)
	_uv.append(uv)
	_styles.append(style)


func _quad() -> void:
	var a := _vertices.size() - 4
	_indices.append_array([a, a+1, a+2, a, a+2, a+3])


func _building(ring: PackedVector2Array, props: Dictionary) -> void:
	# MVT exterior rings are clockwise in screen (east/south) coordinates.
	# Treat courtyards as solid roofs at flight distances, not extra towers.
	var area := 0.0
	var buffered := false
	for i in ring.size():
		area += ring[i-1].cross(ring[i])
		var p := ring[i]
		if p.x < 0 or p.x > _size or p.y < 0 or p.y > _size:
			buffered = true
	if area <= 0:
		return
	if buffered:
		ring = _clip(ring)
		if ring.size() < 3 or ring.size() > 128 or _vertices.size() - _road_vertices + 5 * ring.size() > BUILDING_BUDGET:
			return
	var cap := Geometry2D.triangulate_polygon(Transform2D(0.0, -ring[0]) * ring)
	if cap.is_empty():
		return
	var height := float(props.get("render_height", props.get("height", "8")))
	if not is_finite(height) or height <= 0:
		height = 8.0
	height = minf(height, 1000)
	var base := float(props.get("render_min_height", "0"))
	if not is_finite(base) or base < 0 or base >= height:
		base = 0
	var low := INF
	var high := -INF
	var axis := Vector2.ZERO
	for i in ring.size():
		var p := ring[i]
		var edge := p - ring[i-1]
		if edge.length_squared() > axis.length_squared():
			axis = edge
		var y: float = _height.call(p.x, p.y)
		low = minf(low, y)
		high = maxf(high, y)
	# Centre the ridge on the footprint and align roof courses to its longest
	# side. Keep metre units on both faces, even for rotated buildings.
	axis = axis.normalized()
	var frame := Transform2D(axis, -axis.orthogonal(), ring[0])
	var roof := frame.inverse() * ring
	var bounds := Rect2()
	for p in roof:
		bounds = bounds.expand(p)
	var center := bounds.get_center()
	var finish := (1 + hash(frame * center) % 65535) / 65536.0
	# UV2.x: zero for roads, positive for pitched finishes, negative for flat.
	var pitched := height < 15 and bounds.size.x < 35 and bounds.size.y < 24 and finish < 0.85
	var style := Vector2(finish if pitched else -finish, height - base)
	var top := high + height
	var bottom := high + base if base > 0 else low - 1
	var start := _vertices.size()
	for i in ring.size():
		_vertex(ring[i], top, Vector3.UP, ROOF, roof[i] - center, style)
	for index in cap:
		_indices.append(start + index)
	for i in ring.size():
		var a := ring[i-1]
		var b := ring[i]
		var normal := Vector3(b.y - a.y, 0, a.x - b.x).normalized()
		var span := a.distance_to(b)
		var foot := bottom - high - base
		_vertex(a, bottom, normal, WALL, Vector2(0, foot), style)
		_vertex(b, bottom, normal, WALL, Vector2(span, foot), style)
		_vertex(b, top, normal, WALL, Vector2(span, style.y), style)
		_vertex(a, top, normal, WALL, Vector2(0, style.y), style)
		_quad()


# Clip buffered footprints at actual edge crossings, rather than snapping
# each outside corner to the tile and distorting its neighbours.
func _clip(ring: PackedVector2Array) -> PackedVector2Array:
	for axis in 2:
		for edge: float in [0.0, _size]:
			var result := PackedVector2Array()
			for i in ring.size():
				var a := ring[i-1]
				var b := ring[i]
				var inside_a := a[axis] >= edge if edge == 0 else a[axis] <= edge
				var inside_b := b[axis] >= edge if edge == 0 else b[axis] <= edge
				if inside_a != inside_b and a[axis] != edge and b[axis] != edge:
					var p := a.lerp(b, (edge - a[axis]) / (b[axis] - a[axis]))
					p[axis] = edge
					result.append(p)
				if inside_b:
					result.append(b)
			ring = result
	return ring


func _road(a: Vector2, b: Vector2, radius: float) -> void:
	# Trim buffered lines before subdivision so distant coordinates never
	# amplify the work or sample a neighbouring tile's terrain.
	for axis in 2:
		if maxf(a[axis], b[axis]) < 0 or minf(a[axis], b[axis]) > _size:
			return
		if a[axis] < 0 or a[axis] > _size:
			a = a.lerp(b, (clampf(a[axis], 0, _size) - a[axis]) / (b[axis] - a[axis]))
		if b[axis] < 0 or b[axis] > _size:
			b = b.lerp(a, (clampf(b[axis], 0, _size) - b[axis]) / (a[axis] - b[axis]))
	_road_segment(a, b, radius)


func _road_segment(a: Vector2, b: Vector2, radius: float) -> void:
	var side := a.direction_to(b).orthogonal() * radius
	var steps := ceili(a.distance_to(b) / 20.0)
	for i in steps:
		if _road_vertices >= ROAD_BUDGET:
			break
		var p := a.lerp(b, i / float(steps))
		var q := a.lerp(b, (i+1) / float(steps))
		var end := _along + p.distance_to(q)
		var corners := [p + side, q + side, q - side, p - side]
		for j in 4:
			var point: Vector2 = corners[j].clamp(Vector2.ZERO, Vector2.ONE * _size)
			var ground: float = _height.call(point.x, point.y)
			var uv := Vector2(radius if j < 2 else -radius, end if j in [1,2] else _along)
			_vertex(point, ground + 0.35, Vector3.UP, ROAD, uv, Vector2.ZERO)
		streets.record(p, q, radius, (_vertices[-4].y + _vertices[-1].y) * 0.5,
				(_vertices[-3].y + _vertices[-2].y) * 0.5)
		_along = end
		_quad()
		_road_vertices += 4
