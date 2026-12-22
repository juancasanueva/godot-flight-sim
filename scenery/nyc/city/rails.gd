extends RefCounted
## Join the elevated tracks of every district into continuous lines, then set
## them on viaducts. Each district owns the pieces inside its own square, so
## tile buffers do not repeat.

const Geo := preload("res://scenery/nyc/geo.gd")
const Reserves := preload("res://scenery/nyc/landmarks/reserves.gd")
const SIDE := Geo.WIDTH / 4.0
const GRAIN := 1.5 # Ends closer than this are the same joint.
const LEAST := 240.0 # Shorter bridges belong to embankments.
const STATION := 12.0 # Length of one span of the model.
const CLEARANCE := 7.4 # Rails above the street.
const STEEPEST := 0.6 # Metres of climb in one span.
const RAMP := 170.0 # Descent to a tunnel portal or an embankment.
const NEAR := 5.4 # Tracks closer than this share their columns.


## Clip a district's tracks to its square and carry them into map metres.
static func gather(cell: RefCounted) -> Array[PackedVector2Array]:
	var pieces: Array[PackedVector2Array] = []
	var side: float = cell._side
	var square := PackedVector2Array([Vector2.ZERO, Vector2(side, 0), Vector2(side, side), Vector2(0, side)])
	for path: PackedVector2Array in cell.rails:
		for piece in Geometry2D.intersect_polyline_with_polygon(path, square):
			if piece.size() > 1:
				pieces.append(Transform2D(0.0, cell.tile.origin) * piece)
	return pieces


static func _joint(p: Vector2) -> Vector2i:
	return Vector2i((p / GRAIN).round())


## Chain pieces end to end where exactly two meet in line.
static func join(pieces: Array[PackedVector2Array]) -> Array[PackedVector2Array]:
	var ends := {}
	for i in pieces.size():
		for tip: Vector2 in [pieces[i][0], pieces[i][-1]]:
			ends.get_or_add(_joint(tip), PackedInt32Array()).append(i)
	var used := PackedByteArray()
	used.resize(pieces.size())
	var lines: Array[PackedVector2Array] = []
	for i in pieces.size():
		if used[i]:
			continue
		used[i] = 1
		var line := pieces[i].duplicate()
		for direction in 2:
			while true:
				var next := _follow(line, pieces, ends, used)
				if next < 0:
					break
				used[next] = 1
				var more := pieces[next].duplicate()
				if more[0].distance_squared_to(line[-1]) > more[-1].distance_squared_to(line[-1]):
					more.reverse()
				line.append_array(more.slice(1))
			line.reverse()
		if length(line) >= LEAST:
			lines.append(line)
	return lines


static func _follow(line: PackedVector2Array, pieces: Array[PackedVector2Array], ends: Dictionary, used: PackedByteArray) -> int:
	var tip := line[-1]
	var course := line[-2].direction_to(tip)
	var best := -1
	var straight := 0.90 # Trains do not take corners sharper than this.
	var hub := _joint(tip)
	for y in range(-1, 2):
		for x in range(-1, 2):
			for i: int in ends.get(hub + Vector2i(x, y), PackedInt32Array()):
				if used[i]:
					continue
				var piece := pieces[i]
				var outward := piece[0].direction_to(piece[1])
				var start := piece[0]
				if piece[-1].distance_squared_to(tip) < start.distance_squared_to(tip):
					start = piece[-1]
					outward = piece[-1].direction_to(piece[-2])
				if start.distance_to(tip) <= GRAIN and course.dot(outward) > straight:
					straight = course.dot(outward)
					best = i
	return best


static func length(line: PackedVector2Array) -> float:
	var total := 0.0
	for i in range(1, line.size()):
		total += line[i - 1].distance_to(line[i])
	return total


static func resample(line: PackedVector2Array) -> PackedVector2Array:
	var stations := PackedVector2Array([line[0]])
	var left := STATION
	for i in range(1, line.size()):
		var a := line[i - 1]
		var run := a.distance_to(line[i])
		while run >= left:
			a = a.move_toward(line[i], left)
			run -= left
			left = STATION
			stations.append(a)
		left -= run
	return stations


## Lines without the stretches carried by a landmark that has no track bed.
static func outside_bridges(lines: Array[PackedVector2Array]) -> Array[PackedVector2Array]:
	var kept: Array[PackedVector2Array] = []
	for line in lines:
		var run := PackedVector2Array()
		for p in resample(line):
			var clear := true
			for i in Reserves.BRIDGES.size():
				var bridge: Array = Reserves.BRIDGES[i]
				if i != Reserves.WILLIAMSBURG:
					var foot := Geometry2D.get_closest_point_to_segment(p, Geo.project(bridge[0], bridge[1]), Geo.project(bridge[2], bridge[3]))
					clear = clear and foot.distance_to(p) > bridge[4] * 0.5 + 6.0
			if clear:
				run.append(p)
			else:
				_keep(run, kept)
				run = PackedVector2Array()
		_keep(run, kept)
	return kept


static func _keep(run: PackedVector2Array, kept: Array[PackedVector2Array]) -> void:
	if run.size() * STATION >= LEAST:
		kept.append(run)


## Set the lines on their viaducts. Crossings are callables giving the rail
## level on a landmark bridge, or NAN away from it, and may move the point.
static func lay(lines: Array[PackedVector2Array], ground: Callable, crossings: Array[Callable]) -> Dictionary:
	var bins := {}
	for i in lines.size():
		for k in lines[i].size():
			bins.get_or_add(Vector2i((lines[i][k] / 16.0).floor()), []).append([i, k])
	var result: Array[PackedVector3Array] = []
	var spans := {}
	var legs := {}
	for i in lines.size():
		var line := lines[i].duplicate()
		var last := line.size() - 1
		var free := [_portal(lines, bins, i, 0), _portal(lines, bins, i, last)]
		var carried := PackedByteArray()
		carried.resize(line.size())
		var levels := PackedFloat32Array()
		for k in line.size():
			var level := NAN
			for crossing in crossings:
				var spot: Vector3 = crossing.call(line[k], line[mini(k + 1, last)] - line[maxi(k - 1, 0)])
				if not is_nan(spot.y):
					level = spot.y
					line[k] = Vector2(spot.x, spot.z)
			carried[k] = int(not is_nan(level))
			if not carried[k]:
				var ends := minf(k * STATION if free[0] else INF, (last - k) * STATION if free[1] else INF)
				level = ground.call(line[k].x, line[k].y) + lerpf(0.8, CLEARANCE, smoothstep(0.0, RAMP, ends))
			levels.append(level)
		for pass_index in 3:
			var source := levels.duplicate()
			for k in line.size():
				if carried[k]:
					continue
				var total := 0.0
				for j in range(-3, 4):
					total += source[clampi(k + j, 0, last)]
				levels[k] = total / 7.0
		# Leave a landmark's deck at a grade that trains can climb.
		for order in [range(line.size()), range(last, -1, -1)]:
			var from := NAN
			for k: int in order:
				if not carried[k] and not is_nan(from):
					levels[k] = clampf(levels[k], from - STEEPEST, from + STEEPEST)
				if carried[k] or not is_nan(from):
					from = levels[k]
		var path := PackedVector3Array()
		for k in line.size():
			path.append(Vector3(line[k].x, levels[k], line[k].y))
		for k in line.size():
			if carried[k]:
				continue
			var forward := (path[mini(k + 1, last)] - path[maxi(k - 1, 0)]).normalized()
			if k < last and not carried[k + 1]:
				_row(spans, (path[k] + path[k + 1]) * 0.5, Basis.looking_at(path[k + 1] - path[k]))
			var right := Vector2(-forward.z, forward.x).normalized()
			for hand: float in [-1.0, 1.0]:
				if not _beside(lines, bins, i, lines[i][k], right * hand, levels[k]):
					var foot := path[k] + Vector3(right.x, 0, right.y) * hand * 1.75
					_row(legs, foot, Basis(Vector3.UP, atan2(-right.x * hand, -right.y * hand) - PI / 2))
		# Keep right: the other track of a pair lies on the left.
		var middle := last / 2
		var ahead := lines[i][mini(middle + 1, last)] - lines[i][middle]
		var hand := Vector2(-ahead.y, ahead.x).normalized()
		if _beside(lines, bins, i, lines[i][middle], hand, 0.0) and not _beside(lines, bins, i, lines[i][middle], -hand, 0.0):
			path.reverse()
		result.append(path)
	return {"lines": result, "spans": spans, "legs": legs}


# Whether a line ends by going down: no other line carries on past its end.
static func _portal(lines: Array[PackedVector2Array], bins: Dictionary, own: int, k: int) -> bool:
	var p := lines[own][k]
	for other: Array in _around(bins, p):
		if other[0] == own or lines[other[0]][other[1]].distance_to(p) > 14.0:
			continue
		var from_end := mini(other[1], lines[other[0]].size() - 1 - other[1]) * STATION
		if from_end > 90.0:
			return false
	return Geo.BOUNDS.grow(-30.0).has_point(p)


static func _around(bins: Dictionary, p: Vector2) -> Array:
	var found := []
	var bin := Vector2i((p / 16.0).floor())
	for y in range(-1, 2):
		for x in range(-1, 2):
			found.append_array(bins.get(bin + Vector2i(x, y), []))
	return found


static func _beside(lines: Array[PackedVector2Array], bins: Dictionary, own: int, p: Vector2, side: Vector2, _level: float) -> bool:
	for other: Array in _around(bins, p):
		if other[0] == own:
			continue
		var offset := lines[other[0]][other[1]] - p
		var across := offset.dot(side)
		if across > 1.2 and across < NEAR and absf(offset.dot(side.orthogonal())) < STATION * 0.6:
			return true
	return false


# One MultiMesh row in the frame of the district that holds the point.
static func _row(cells: Dictionary, at: Vector3, frame: Basis) -> void:
	var key := Vector2i(((Vector2(at.x, at.z) - Geo.BOUNDS.position) / SIDE).floor())
	var corner := Geo.BOUNDS.position + Vector2(key) * SIDE
	var row := PackedFloat32Array([frame.x.x, frame.y.x, frame.z.x, at.x - corner.x,
			frame.x.y, frame.y.y, frame.z.y, at.y, frame.x.z, frame.y.z, frame.z.z, at.z - corner.y])
	if not cells.has(key):
		cells[key] = PackedFloat32Array()
	cells[key].append_array(row)


## Rail level on the Williamsburg Bridge, whose trains keep to the middle.
static func williamsburg(p: Vector2, way: Vector2, profile: Array, deck: Callable) -> Vector3:
	var bridge: Array = Reserves.BRIDGES[Reserves.WILLIAMSBURG]
	var a := Geo.project(bridge[0], bridge[1])
	var b := Geo.project(bridge[2], bridge[3])
	var axis := a.direction_to(b)
	var x := (p - a).dot(axis)
	var off := (p - a).dot(axis.orthogonal())
	if x < 0.0 or x > a.distance_to(b) or absf(off) > 24.0 or absf(way.normalized().dot(axis)) < 0.8:
		return Vector3(p.x, NAN, p.y)
	var kept := a + axis * x + axis.orthogonal() * (2.1 if off > 0.0 else -2.1)
	return Vector3(kept.x, deck.call(profile, x) + 0.35, kept.y)


## Rail level on the model of the Hell Gate Bridge and its long approaches.
static func hell_gate(p: Vector2, _way: Vector2, ramps: Array, base: float) -> Vector3:
	var site: Array = Reserves.SITES.HellGate
	var local := p - Geo.project(site[0], site[1])
	for path: Array in ramps:
		for i in range(3, path.size(), 3):
			var a := Vector2(path[i - 3], path[i - 2])
			var b := Vector2(path[i], path[i + 1])
			var foot := Geometry2D.get_closest_point_to_segment(local, a, b)
			if foot.distance_to(local) < 13.0:
				var t := a.distance_to(foot) / a.distance_to(b)
				return Vector3(p.x, base + lerpf(path[i - 1], path[i + 2], t) + 0.35, p.y)
	return Vector3(p.x, NAN, p.y)
