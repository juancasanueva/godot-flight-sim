extends "res://scenery/paris/terrain/survey.gd"
## New York's own survey: detailed building parts instead of their outlines,
## mapped wall colours, stepped towers, piers, and one harbour made of
## overlapping rivers and sea.

const Styles := preload("res://scenery/nyc/city/styles.gd")
const Reserves := preload("res://scenery/nyc/landmarks/reserves.gd")
const Roofs := preload("res://scenery/paris/terrain/block.gd")
const UPLAND := 3.2 # A river this far above the sea is drawn on the ground.
const HUDSON := "1845135" # Its reach above Spuyten Duyvil is mapped as a lake.
const STEPPED := 44.0 # Unmapped towers from here up are given setbacks.

## Elevation tile of the district, for telling creeks from the harbour.
var dem: Image
var piers: Array[PackedVector2Array] = []
## Elevated railway tracks, clipped to the district.
var rails: Array[PackedVector2Array] = []
## Raised parts seen in the source; towers holding one are already modelled.
var _parts := PackedVector2Array()
var _tall := []
var _stream: Variant
var _upland := false
var _shorelines := []


func _init(geo: GDScript = Geo, landmarks := [Reserves.LIBERTY], bridges := Reserves.BRIDGES,
		plots := Reserves.plots(Geo)) -> void:
	super(geo, landmarks, bridges)
	outlines = plots


func _decoder() -> MVT:
	var decoder := MVT.new()
	decoder.extra_tags = ["colour", "hide_3d", "id"]
	decoder.areas = true
	return decoder


func _collect(kind: int, path: PackedVector2Array, props: Dictionary) -> void:
	match props.layer:
		"building":
			# The outline of a building that is also mapped part by part.
			if props.get("hide_3d", "") not in ["", "0"]:
				cover.record(kind, path, props)
				return
		"water":
			_flush()
			_water(kind, path, props)
			return
		"transportation":
			if kind == MVT.POLYGON:
				if props.get("class") == "pier":
					_flush()
					_pier(path)
				return
			if props.get("class") in ["transit", "rail"] and props.get("brunnel") == "bridge":
				rails.append(path)
	super(kind, path, props)


func _water(kind: int, path: PackedVector2Array, props: Dictionary) -> void:
	var label: String = props.get("class", "")
	if label == "swimming_pool":
		return
	cover.record(kind, path, props)
	if props.get("id") == HUDSON:
		label = "river"
	if label == "river" and not is_same(_stream, props):
		_stream = props
		_upland = _level(path) > UPLAND
	if label == "ocean" or (label == "river" and not _upland):
		rivers.append(path)
		_fill(path)
	else:
		_lake(path)


# The lowest bank of a river: the Hudson laps at the foot of its cliffs.
func _level(path: PackedVector2Array) -> float:
	var start := (tile.cell % 4) * 64
	var lowest := INF
	for p in path:
		var at := (p / _grid).floor()
		if dem and Rect2(0, 0, 64, 64).has_point(at):
			var c := dem.get_pixelv(start + Vector2i(at))
			lowest = minf(lowest, c.r8 * 256 + c.g8 - 32768 + c.b8 / 256.0)
	return lowest if lowest < INF else 0.0


# Decks wide enough to walk around are land with a vertical edge.
func _pier(path: PackedVector2Array) -> void:
	var area := 0.0
	var around := 0.0
	for i in path.size():
		area += path[i - 1].cross(path[i]) * 0.5
		around += path[i - 1].distance_to(path[i])
	if area > 220.0 and 2.0 * area / around > 3.4:
		piers.append(path)


func _footprint(path: PackedVector2Array, props: Dictionary) -> void:
	var area := 0.0
	var center := Vector2.ZERO
	for i in path.size():
		area += (path[i - 1] - path[0]).cross(path[i] - path[0]) * 0.5
		center += path[i]
	center /= path.size()
	var height := float(props.get("render_height", 8))
	var base := float(props.get("render_min_height", 0))
	var dice := Styles.identity(path, _side, tile.origin)
	var mapped: Variant = null
	var paint: String = props.get("colour", "")
	if paint != "":
		var color := Color.from_string(paint, Color(0, 0, 0, 0))
		if color.a > 0.0:
			mapped = color
	var code := _finish(center + tile.origin, height, area, dice, mapped)
	var kind := Styles.kind(code)
	if base > 0.0:
		_parts.append(center)
	elif mapped == null and height >= STEPPED and area > 420.0 and kind != Styles.Kind.SLAB:
		_tall.append([path, props, kind, code, dice, area])
		return
	_raise(path, props, code)


## Kind and colour of a building, packed as styles.gd describes.
func _finish(world: Vector2, height: float, area: float, dice: int, mapped: Variant) -> int:
	return Styles.encode(Styles.kind_of(world, height, area, dice, mapped), dice, mapped)


func _raise(path: PackedVector2Array, props: Dictionary, code: int) -> void:
	var low := buildings.size()
	var high := towers.size()
	super._footprint(path, props)
	if buildings.size() > low:
		buildings[low + 1].z = code
	elif towers.size() > high:
		towers[high + 1].z = code


# Towers known only by their outline step back as they rise, the way the 1916
# zoning rules shaped them. Every step is solid, like any other building.
func _settle() -> void:
	for tall in _tall:
		var path: PackedVector2Array = tall[0]
		var steps := [[1.0, 0.0]]
		if not _pierced(path) and not _modelled(path):
			steps = _setbacks(tall[2], float(tall[1].render_height), tall[5], tall[4])
		var ring := path
		var floor_m := 0.0
		var height := float(tall[1].render_height)
		var normal_from := skyline_from
		skyline_from = 0.0
		for i in steps.size():
			var next := PackedVector2Array()
			if i + 1 < steps.size():
				next = _shrink(ring, steps[i + 1][1])
			var top: float = height if next.is_empty() else height * steps[i][0]
			_raise(ring, {"render_height": top, "render_min_height": maxf(0.0, floor_m - 2.0)}, tall[3])
			if next.is_empty():
				break
			ring = next
			floor_m = top
		skyline_from = normal_from
	_tall.clear()
	# A bay can be mapped as a lake on top of the sea.
	for i in range(lakes.size() - 1, -1, -1):
		var wet := 0
		for p in lakes[i]:
			wet += int(afloat(p))
		if wet * 3 > lakes[i].size():
			lakes.remove_at(i)


## Share of the full height reached by each stage and the step before it.
static func _setbacks(kind: Styles.Kind, height: float, area: float, dice: int) -> Array:
	var step := 2.6 + 0.6 * (dice >> 6 & 7)
	var wobble := (dice >> 12 & 255) / 255.0 * 0.10 - 0.05
	if kind == Styles.Kind.GLASS:
		if area < 1500.0 or dice & 3 == 0:
			return [[1.0, 0.0]]
		return [[clampf(24.0 / height, 0.08, 0.4), 0.0], [1.0, 1.5 * step]]
	if height < 62.0:
		return [[0.74 + wobble, 0.0], [1.0, step]]
	if height < 105.0:
		return [[0.54 + wobble, 0.0], [0.80 + wobble, step], [1.0, step]]
	return [[0.36 + wobble, 0.0], [0.58 + wobble, step * 1.3], [0.84, step], [1.0, step * 0.9]]


static func _shrink(ring: PackedVector2Array, run: float) -> PackedVector2Array:
	var edges := PackedByteArray()
	edges.resize(ring.size())
	var inner := Roofs._inset(ring, edges, run)
	if inner.is_empty():
		return inner
	var area := 0.0
	var box := Rect2(inner[0], Vector2.ZERO)
	for i in inner.size():
		area += (inner[i - 1] - inner[0]).cross(inner[i] - inner[0]) * 0.5
		box = box.expand(inner[i])
	if area < 170.0 or minf(box.size.x, box.size.y) < 11.0:
		return PackedVector2Array()
	return inner


# Joined to a courtyard by a hairline cut, which cannot be moved inwards.
static func _pierced(path: PackedVector2Array) -> bool:
	for i in path.size():
		for j in range(i + 2, path.size()):
			if path[i].distance_squared_to(path[j]) < 0.001:
				return true
	return false


func _modelled(path: PackedVector2Array) -> bool:
	var box := Rect2(path[0], Vector2.ZERO)
	for p in path:
		box = box.expand(p)
	for part in _parts:
		if box.has_point(part) and Geometry2D.is_point_in_polygon(part, path):
			return true
	return false


# Keep the finish that shares the first corner with its edge flag.
func _mark(source: PackedVector3Array, sky: bool) -> PackedVector3Array:
	var shapes := super(source, sky)
	var i := 0
	while i < shapes.size():
		shapes[i + 1].z += source[i + 1].z * 8.0
		i += int(shapes[i].x) + 1
	return shapes


func _wet() -> PackedInt32Array:
	var wet := super()
	var decks := _raster(piers)
	for i in wet.size():
		if decks[i] > 0:
			wet[i] = 0
	return wet


func afloat(p: Vector2) -> bool:
	for path in piers:
		if Geometry2D.is_point_in_polygon(p, path):
			return false
	var winding := 0
	for path in rivers:
		if Geometry2D.is_point_in_polygon(p, path):
			winding += -1 if Geometry2D.is_polygon_clockwise(path) else 1
	return winding > 0


## Each water outline with a flag per edge: set where the edge is a real shore.
## The Hudson and the sea overlap, so one outline crosses the other's water.
## Piers follow the shore they stand off, marked by a true third entry.
func shorelines() -> Array:
	if not _shorelines.is_empty() or rivers.is_empty():
		return _shorelines
	var frame := Rect2(Vector2.ZERO, Vector2.ONE * _side).grow(REACH + 8.0)
	var seen := {}
	for line in _outlines():
		var path: PackedVector2Array = line[0]
		var flags := PackedByteArray()
		flags.resize(path.size())
		for i in path.size():
			var a := path[i - 1]
			var b := path[i]
			var key := Vector4(a.x, a.y, b.x, b.y).snapped(Vector4.ONE * 0.01)
			if a.distance_squared_to(b) < 0.0001 or seen.has(key):
				continue
			if not Rect2(a, Vector2.ZERO).expand(b).grow(0.01).intersects(frame):
				continue
			var cut := false
			for axis in 2:
				cut = cut or (absf(a[axis] - b[axis]) < 0.05 and (a[axis] < -DROP or a[axis] > _side + DROP))
			if cut:
				continue
			var middle := a.lerp(b, 0.5)
			var side := a.direction_to(b).orthogonal() * 0.3
			if afloat(middle + side) != afloat(middle - side):
				flags[i] = 1
				seen[key] = true
		_shorelines.append([path, flags, line[1]])
	return _shorelines


func _outlines() -> Array:
	var lines := []
	for path in rivers:
		lines.append([path, false])
	for path in piers:
		lines.append([path, true])
	return lines


func shores() -> Array[PackedVector2Array]:
	var result: Array[PackedVector2Array] = []
	for line in shorelines():
		var path: PackedVector2Array = line[0]
		for i in path.size():
			if line[1][i]:
				result.append(PackedVector2Array([path[i - 1], path[i]]))
	return result
