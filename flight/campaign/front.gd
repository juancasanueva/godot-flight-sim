extends RefCounted
## Whose ground is whose: a field from -1 (ours) to 1 (theirs) over the map, the line
## between them as smooth curves, and an image of the field to tint a map with.
const Theatre := preload("res://flight/campaign/theatre.gd")

const CELL := 600.0
const REACH := 5200.0 # The line is drawn no farther than this from any place.

var lines: Array[PackedVector2Array] = [] # Their ground lies to the left of the way they run.
var image: Image
var size := cells()
var _field := PackedFloat32Array()


## How many corners the field has: enough to cover the board.
static func cells() -> Vector2i:
	return Vector2i((Theatre.BOUNDS.size / CELL).ceil()) + Vector2i.ONE


func trace(war) -> void:
	# Units on foreign ground push the line; a place counts more than those who pass it.
	var spots := PackedVector3Array()
	for i in Theatre.PLACES.size():
		var at := Theatre.PLACES[i].at
		spots.append(Vector3(at.x, at.y, 1.0 if war.places[i].side == Theatre.RED else -1.0))
	for unit in war.battalions:
		if unit.next >= 0 and war.places[unit.next].side != unit.side:
			var at: Vector2 = war.spot(unit)
			spots.append(Vector3(at.x, at.y, .25 if unit.side == Theatre.RED else -.25))
	_field.resize(size.x * size.y)
	var bytes := PackedByteArray()
	bytes.resize(size.x * size.y)
	for y in size.y:
		for x in size.x:
			var px := Theatre.BOUNDS.position.x + x * CELL
			var py := Theatre.BOUNDS.position.y + y * CELL
			var red := 0.0
			var blue := 0.0
			for s in spots:
				var d := (s.x - px) * (s.x - px) + (s.y - py) * (s.y - py) + 4e4
				if s.z > 0:
					red += s.z / (d * d)
				else:
					blue -= s.z / (d * d)
			var value := (red - blue) / (red + blue)
			_field[y * size.x + x] = value
			bytes[y * size.x + x] = roundi((value * .5 + .5) * 255)
	image = Image.create_from_data(size.x, size.y, false, Image.FORMAT_R8, bytes)
	_contour()


## The field at a point of the map, 0 on the line.
func at(point: Vector2) -> float:
	var p := (point - Theatre.BOUNDS.position) / CELL
	p = p.clamp(Vector2.ZERO, Vector2(size) - Vector2.ONE * 1.001)
	var x := int(p.x)
	var y := int(p.y)
	var i := y * size.x + x
	return lerpf(lerpf(_field[i], _field[i + 1], p.x - x), lerpf(_field[i + size.x], _field[i + size.x + 1], p.x - x), p.y - y)


# Marching squares: one or two segments per cell, joined end to end.
func _contour() -> void:
	var next := {} # Edge to edge; an edge is its first corner times two, plus one when it goes down.
	var points := {}
	for y in size.y - 1:
		for x in size.x - 1:
			var i := y * size.x + x
			var corners := [i, i + 1, i + 1 + size.x, i + size.x]
			var edges := [i * 2, (i + 1) * 2 + 1, (i + size.x) * 2, i * 2 + 1]
			var ends := []
			for k in 4:
				var a := _field[corners[k]]
				var b := _field[corners[(k + 1) % 4]]
				if (a > 0) != (b > 0):
					ends.append([edges[k], a > 0])
					if not points.has(edges[k]):
						points[edges[k]] = _corner(corners[k]).lerp(_corner(corners[(k + 1) % 4]), a / (a - b))
			# Clockwise round the cell their ground ends at one edge and begins at another.
			for k in ends.size():
				if ends[k][1]:
					next[ends[k][0]] = ends[(k + 1) % ends.size()][0]
	lines.clear()
	var starts := next.keys()
	var reached := {}
	for to in next.values():
		reached[to] = true
	starts.sort_custom(func(a, b): return [reached.has(a), a] < [reached.has(b), b])
	var used := {}
	for start in starts:
		if used.has(start):
			continue
		var path := PackedVector2Array()
		var edge: int = start
		while true:
			if near(points[edge]):
				path.append(points[edge])
			else:
				_add(path)
				path = PackedVector2Array()
			if used.has(edge) or not next.has(edge):
				break
			used[edge] = true
			edge = next[edge]
		_add(path)


func _add(path: PackedVector2Array) -> void:
	if path.size() < 4:
		return
	for pass_ in 2:
		var round_ := PackedVector2Array([path[0]])
		for i in path.size() - 1:
			round_.append(path[i].lerp(path[i + 1], .25))
			round_.append(path[i].lerp(path[i + 1], .75))
		round_.append(path[-1])
		path = round_
	lines.append(path)


static func near(point: Vector2) -> bool:
	for place in Theatre.PLACES:
		if place.at.distance_squared_to(point) < REACH * REACH:
			return true
	return false


func _corner(i: int) -> Vector2:
	return Theatre.BOUNDS.position + Vector2(i % size.x, i / size.x) * CELL
