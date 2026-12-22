extends "res://scenery/nyc/city/block.gd"
## One streamed cell of the Bay's streets: parapets, gabled and hipped roofs,
## and the bay windows, cornices, tiled fronts and rooftop clutter that make
## the walls read as San Francisco.

const Bay := preload("res://scenery/sf/geo.gd")
const BayStyles := preload("res://scenery/sf/city/styles.gd")
const Fittings := preload("res://scenery/sf/city/fittings.gd")
const Kinds := BayStyles.Kind
const FRONT := 4
const HIDDEN := 3


func _init(index: Vector2i) -> void:
	super(index, Bay)
	_size = Bay.STEP
	origin = Bay.corner(index)
	for i in Fittings.NAMES.size():
		fittings.append(PackedFloat32Array())


func furnished() -> bool:
	for rows in fittings:
		if not rows.is_empty():
			return true
	return false


## Walls and roofs of a list of records (see survey.gd).
func raise(shapes: PackedVector3Array) -> void:
	var i := 0
	while i < shapes.size():
		var count := int(shapes[i].x)
		_raise(shapes, i, count)
		i += count + 2
	finish()


## Rooftop plant of buildings whose walls belong to the permanent skyline.
func furnish(shapes: PackedVector3Array) -> void:
	var i := 0
	while i < shapes.size():
		var count := int(shapes[i].x)
		var ring := PackedVector2Array()
		var area := 0.0
		for k in count:
			ring.append(Vector2(shapes[i + 2 + k].x, shapes[i + 2 + k].y))
		for k in count:
			area += (ring[k - 1] - ring[0]).cross(ring[k] - ring[0]) * 0.5
		var code := int(shapes[i + 1].z)
		_furnish(ring, shapes[i + 1].x + shapes[i].y - 1.1, area, shapes[i].y, Styles.kind(code),
				Styles.tint(code), Styles.identity(ring, _size, origin))
		i += count + 2


func _raise(shapes: PackedVector3Array, head: int, count: int) -> void:
	var height := shapes[head].y
	var base := shapes[head].z
	var high := shapes[head + 1].x
	var low := shapes[head + 1].y
	var code := int(shapes[head + 1].z)
	var kind := Styles.kind(code)
	var ring := PackedVector2Array()
	var edges := PackedByteArray()
	var fronts := PackedByteArray()
	ring.resize(count)
	edges.resize(count)
	fronts.resize(count)
	for i in count:
		var corner := shapes[head + 2 + i]
		ring[i] = Vector2(corner.x, corner.y)
		fronts[i] = int(corner.z == FRONT)
		edges[i] = 0 if corner.z == FRONT else int(corner.z)
	var axis := Vector2.RIGHT * 0.001
	var area := 0.0
	var center := Vector2.ZERO
	for i in count:
		var edge := ring[i] - ring[i - 1]
		if edge.length_squared() > axis.length_squared():
			axis = edge
		area += (ring[i - 1] - ring[0]).cross(ring[i] - ring[0]) * 0.5
		center += ring[i]
	axis = axis.normalized()
	center /= count
	var dice := Styles.identity(ring, _size, origin)
	var tint := Styles.tint(code)
	tint.a = kind * 2 / 15.0
	var style := Vector2((1 + ((dice >> 3) & 0x3fff)) / 16400.0 * (1.0 if base == 0 else -1.0), height - base)
	var top := high + height
	var bottom := high + base if base > 0 else low - 1.0
	var datum := bottom - high - base
	var eaves := top
	var level := top
	var roof := ring
	var gabled := false
	var pitched := kind == Kinds.HOUSE and base == 0 and area > 30.0 and area < 620.0
	if pitched:
		var extent := _extent(ring, axis)
		gabled = count == 4 and dice >> 6 & 3 != 0 and edges.count(0) + fronts.count(1) > 0 and _gable(ring, high, top, height, axis, tint, style, dice, datum, bottom, edges, fronts)
		if gabled:
			return
		var run := clampf(minf(extent.x, extent.y) * 0.46, 1.0, 5.2)
		var rise := minf(run * (0.42 + 0.30 * (dice >> 7 & 3) / 3.0), height * 0.45)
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
	if not pitched and height - base > 5.0:
		level = top - (1.1 if height > 11.0 else 0.55)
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
	for i in count:
		if edges[i] == HIDDEN:
			continue
		var a := ring[i - 1]
		var b := ring[i]
		var span := a.distance_to(b)
		if span < 0.05:
			continue
		var normal := Vector3(b.y - a.y, 0, a.x - b.x) / span
		var paint := tint
		if edges[i] != 0 and base == 0 and height < 60.0:
			paint.a = 0.0
			_wall(a, b, bottom, top, normal, paint, 0.0, span, datum, style)
			continue
		paint.a = (kind * 2 + fronts[i]) / 15.0
		_wall(a, b, bottom, eaves, normal, paint, 0.0, span, datum, style)
		if pitched:
			_slope(a, b, roof[i], roof[i - 1], eaves, top, normal, tint, a, b, span, false, 0.0, style)
		if fronts[i] and not pitched and kind in [Kinds.VICTORIAN, Kinds.STUCCO, Kinds.MASONRY]:
			_dress(a, b, span, normal, high, height, level, kind, tint, dice + i * 7)
	if height >= 40.0:
		_penthouse(ring, axis, level, area, height, tint, style, dice)
	elif not pitched:
		_furnish(ring, level, area, height, kind, tint, dice)
	elif area > 60.0:
		_stack(ring, center, axis, top, dice)


# Two slopes and two gable ends over a four-cornered house.
func _gable(ring: PackedVector2Array, high: float, top: float, height: float, axis: Vector2, tint: Color,
		style: Vector2, dice: int, datum: float, bottom: float, edges: PackedByteArray, fronts: PackedByteArray) -> bool:
	var lengths := Vector2(ring[0].distance_to(ring[1]), ring[1].distance_to(ring[2]))
	if minf(minf(lengths.x, lengths.y), minf(ring[2].distance_to(ring[3]), ring[3].distance_to(ring[0]))) < 3.0 or absf(ring[3].direction_to(ring[0]).dot(ring[0].direction_to(ring[1]))) > 0.2:
		return false
	# The long walls end at corners s and s + 2.
	var s := 1 if lengths.x >= lengths.y else 2
	var half := minf(lengths.x, lengths.y) * 0.5
	var rise := minf(half * (0.46 + 0.34 * (dice >> 7 & 3) / 3.0), height * 0.46)
	var eaves := top - rise
	var near := ring[(s + 3) % 4].lerp(ring[(s + 2) % 4], 0.5)
	var far := ring[s].lerp(ring[(s + 1) % 4], 0.5)
	for side in 4:
		var i := (s + side) % 4
		var a := ring[i - 1]
		var b := ring[i]
		var span := a.distance_to(b)
		var normal := Vector3(b.y - a.y, 0, a.x - b.x) / span
		var paint := tint
		paint.a = (Kinds.HOUSE * 2 + fronts[i]) / 15.0 if edges[i] == 0 else 0.0
		if edges[i] != HIDDEN:
			_wall(a, b, bottom, eaves, normal, paint, 0.0, span, datum, style)
		if side % 2 == 0:
			var c := far if side == 0 else near
			var d := near if side == 0 else far
			# Eaves overhang the wall.
			var out := Vector2(normal.x, normal.z) * 0.45
			_slope(a + out, b + out, c, d, eaves - 0.45 * rise / half, top, normal, tint, a, b, span, false, 0.0, style)
		else:
			var peak := far if side == 1 else near
			var first := _vertices.size()
			var foot := datum + eaves - bottom
			_vertex(a, eaves, normal, paint, Vector2(0, foot), style)
			_vertex(b, eaves, normal, paint, Vector2(span, foot), style)
			_vertex(peak, top, normal, paint, Vector2(span * 0.5, foot + rise), style)
			_indices.append_array([first, first + 1, first + 2])
	if lengths.x * lengths.y > 60.0:
		_stack(ring, near.lerp(far, 0.3), axis, top, dice)
	return true


func _stack(ring: PackedVector2Array, at: Vector2, axis: Vector2, top: float, dice: int) -> void:
	if dice >> 9 & 3 == 0:
		return
	var p := at + axis.orthogonal() * (0.8 - 1.6 * (dice >> 4 & 1))
	if Geometry2D.is_point_in_polygon(p, ring):
		_place(Fittings.CHIMNEY, p, axis, Vector3.ONE, top - 1.1, Color(0.27, 0.125, 0.085) if dice >> 3 & 1 else Color(0.42, 0.39, 0.34))


func _place(model: int, p: Vector2, along: Vector2, size: Vector3, y: float, color: Color, custom := Color(0, 0, 0, 0)) -> void:
	# The model's X runs along the wall and Z out of it.
	fittings[model].append_array(PackedFloat32Array([
		along.x * size.x, 0, -along.y * size.z, p.x, 0, size.y, 0, y, along.y * size.x, 0, along.x * size.z, p.y,
		color.r, color.g, color.b, color.a, custom.r, custom.g, custom.b, custom.a]))


# Everything that stands off a street front.
func _dress(a: Vector2, b: Vector2, span: float, normal: Vector3, high: float, height: float, level: float,
		kind: int, tint: Color, dice: int) -> void:
	if height < 5.6 or height > 34.0 or span < 3.6:
		return
	var along := b.direction_to(a)
	var out := Vector2(normal.x, normal.z)
	var storey: float = BayStyles.STOREY[kind]
	var floors := maxf(1.0, roundf(height / storey))
	var pitch := height / floors
	var seed_value := (1 + (dice >> 3 & 0x3fff)) / 16400.0
	var middle := a.lerp(b, 0.5)
	var share := (dice >> 5 & 255) / 255.0
	var body := Color(tint.r, tint.g, tint.b, kind / 7.0)
	var pent := kind == Kinds.STUCCO and share < 0.42 and span < 16.0 and height < 13.0
	if floors >= 2.0:
		var canted := kind == Kinds.VICTORIAN or (kind == Kinds.MASONRY and dice >> 13 & 1 == 1) or (kind == Kinds.STUCCO and dice >> 13 & 3 == 0)
		var model := Fittings.CANTED if canted else Fittings.BOXED
		var wide := 3.0 if canted else 3.3
		var spots := PackedFloat32Array()
		if kind != Kinds.MASONRY or dice >> 14 & 3 != 0:
			if span < 9.4:
				if span >= 7.3 and (height > 10.4 or dice >> 15 & 1):
					spots.append_array([-span * 0.5 + 1.95, span * 0.5 - 1.95])
				elif span >= 5.4:
					spots.append((span * 0.5 - 2.05) * (1.0 if dice >> 11 & 1 else -1.0))
				elif span > 4.2:
					spots.append(0.0)
			else:
				var step := 4.9 if kind != Kinds.MASONRY else 5.6
				var n := clampi(int((span - 0.8) / step), 1, 24)
				for i in n:
					spots.append((i + 0.5 - n * 0.5) * (span / n))
		var foot := pitch - 0.35
		var rise := height - foot - (1.45 if kind != Kinds.STUCCO else 1.1) - (0.5 if pent else 0.0)
		if rise > 1.8:
			for x in spots:
				_place(model, middle + along * x, along, Vector3(1, rise, 1), high + foot, body, Color(seed_value, foot, rise, pitch))
			if kind == Kinds.MASONRY and spots.is_empty():
				canted = false
	if pent:
		_place(Fittings.PENT, middle, along, Vector3(span, 1, 1), level + 0.1, Color(0.33, 0.115, 0.055) * (0.8 + 0.5 * share), Color(seed_value, span, 0, 0))
	elif kind != Kinds.STUCCO or dice >> 12 & 1:
		var trim := tint.lerp(Color(0.64, 0.62, 0.57), 0.55)
		var size := 1.0 if kind == Kinds.VICTORIAN else (1.25 if kind == Kinds.MASONRY else 0.55)
		_place(Fittings.CORNICE, middle, along, Vector3(span + 0.2, size, size), high + height + 0.05, trim, Color(seed_value, span, 0, 0))
		if kind == Kinds.VICTORIAN and span > 4.6 and span < 9.0 and floors <= 3.0 and share < 0.44:
			_place(Fittings.GABLE, middle + out * 0.12, along, Vector3(span, span * 0.44, 7.0), high + height, body, Color(seed_value, span, span * 0.44, 0))


func _furnish(ring: PackedVector2Array, level: float, area: float, height: float, kind: int, tint: Color, dice: int) -> void:
	if area < 55.0 or kind == Kinds.HOUSE:
		return
	var axis := Vector2.RIGHT * 0.001
	for i in ring.size():
		var edge := ring[i] - ring[i - 1]
		if edge.length_squared() > axis.length_squared():
			axis = edge
	axis = axis.normalized()
	var middle := _middle(ring)
	var extent := _extent(ring, axis)
	var home := kind == Kinds.VICTORIAN or kind == Kinds.STUCCO
	var pale := Color(0.50, 0.49, 0.47)
	if home:
		if height > 8.5 and dice >> 5 & 7 < 3:
			_fix(Fittings.HUT, ring, middle, axis, extent, dice * 3, level, 0.85, tint * 0.9)
		if dice >> 9 & 7 < 5:
			_fix(Fittings.CHIMNEY, ring, middle, axis, extent, dice * 7, level, 1.0, Color(0.30, 0.15, 0.10) if dice & 1 else pale * 0.8)
		if dice >> 12 & 7 == 0:
			_fix(Fittings.SOLAR, ring, middle, axis, extent, dice * 11, level, 1.0, Color.WHITE)
	else:
		if height < 60.0 and kind != Kinds.GLASS and dice >> 5 & 7 < 5:
			_fix(Fittings.HUT, ring, middle, axis, extent, dice * 3, level, 1.0, tint * 0.92)
		if kind == Kinds.MASONRY and height > 20.0 and dice >> 4 & 7 < 2 or kind == Kinds.LOFT and dice >> 4 & 15 == 0 and height > 9.0:
			_fix(Fittings.TANK, ring, middle, axis, extent, dice + 7919, level, 0.95, Color(0.23, 0.155, 0.10))
		if area > 300.0:
			for i in clampi(int(area / 600.0), 1, 6):
				_fix(Fittings.PLANT, ring, middle, axis, extent, dice * 5 + i * 15485863, level,
						0.85 + 0.5 * (dice >> (i + 3) & 7) / 7.0, Color(0.40, 0.41, 0.41))
		if area > 800.0 and dice >> 12 & 3 == 0:
			for i in clampi(int(area / 500.0), 1, 8):
				_fix(Fittings.SOLAR, ring, middle, axis, extent, dice * 11 + i * 86028121, level, 1.6, Color.WHITE)


func _fix(model: int, ring: PackedVector2Array, middle: Vector2, axis: Vector2, extent: Vector2,
		seed_value: int, level: float, size: float, tint: Color) -> void:
	var dice := hash(seed_value)
	var across := axis.orthogonal()
	var reach: float = Fittings.RADIUS[model] * size
	for attempt in 3:
		var spread := Vector2((dice & 255) / 255.0 - 0.5, (dice >> 8 & 255) / 255.0 - 0.5) * (0.82 - 0.26 * attempt)
		var p := middle + axis * spread.x * extent.x + across * spread.y * extent.y
		var clear := true
		for corner: Vector2 in BOX:
			clear = clear and Geometry2D.is_point_in_polygon(p + (axis * corner.x + across * corner.y) * reach, ring)
		if clear:
			_place(model, p, axis, Vector3.ONE * size, level, Color(tint.r, tint.g, tint.b, 0.0))
			return
		dice = hash(dice)
