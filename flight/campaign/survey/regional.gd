extends "res://flight/campaign/survey/land.gd"
## The cities that come district by district, like New York: every wall, crown and street of
## their survey is known. Columns drive along the real streets and over the real bridges.
const MAIN := 4.0 # Half the width of the least street that a column takes,
const FAST := 5.0 # and of those it would rather take.
const JOINT := 12.0 # Metres. Streets that come this close to each other meet.
const PLACE := 1 << 30 # The points of the places come after all others.
const AROUND := 900.0 # Metres beyond the nearest street within which others will do as well.
const OFFROAD := 3.0
const SHORE := 500.0 # Metres between the end of a crossing and its street.
const KEEP := 40 # Districts in memory at the same time.
const ROOF := 400.0 # Side of the squares that know their highest roof.
var walls := {} # Sides of the buildings, like the other two.
var _city: Node3D
var _rails: Array
var _known := {} # Districts whose walls and streets are here,
var _planted := {} # and those whose trees are.
var _net := AStar2D.new()
var _joints := {} # Square of the net -> its point.
var _stages := 0


func open() -> void:
	_city = game.bay
	if ResourceLoader.exists(_city._pack + "rails.res"):
		_rails = load(_city._pack + "rails.res").get_meta("lines")
	_forget()
	for key: Vector2i in _city._survey:
		_connect(key)
	for ends: Array in Theatre.plan.crossings:
		_net.connect_points(_landing(ends[0]), _landing(ends[1]))
	_whole()
	for i in Theatre.PLACES.size():
		_join(i)


# The street at the end of a crossing. An island without any has a landing stage.
func _landing(at: Vector2) -> int:
	var id := _net.get_closest_point(at)
	if _net.get_point_position(id).distance_to(at) > SHORE:
		id = PLACE - 1 - _stages
		_stages += 1
		_net.add_point(id, at, 1.0)
	return id


# Streets that lead nowhere else, as within an airport, are of no use.
func _whole() -> void:
	var left := {}
	for id in _net.get_point_ids():
		left[id] = true
	var most := []
	while left.size() > most.size():
		var part := [left.keys()[0]]
		left.erase(part[0])
		var n := 0
		while n < part.size():
			for next in _net.get_point_connections(part[n]):
				if left.erase(next):
					part.append(next)
			n += 1
		if part.size() > most.size():
			for id: int in most:
				_net.set_point_disabled(id)
			most = part
		else:
			for id: int in part:
				_net.set_point_disabled(id)
	for id: int in left:
		_net.set_point_disabled(id)


# A place is not always on a street: it reaches for those all around it.
func _join(i: int) -> void:
	var at := Theatre.PLACES[i].at
	var nearest := _net.get_point_position(_net.get_closest_point(at)).distance_to(at)
	var best := {}
	for id in _net.get_point_ids():
		var way := _net.get_point_position(id) - at
		if id >= PLACE or _net.is_point_disabled(id) or way.length() > nearest + AROUND:
			continue
		var side := roundi(way.angle() / TAU * 12)
		if not best.has(side) or way.length() < _net.get_point_position(best[side]).distance_to(at):
			best[side] = id
	_net.add_point(PLACE + i, at, OFFROAD)
	for id: int in best.values():
		_net.connect_points(PLACE + i, id)


func _forget() -> void:
	for map: Dictionary in [walls, woods, tar, _known, _planted]:
		map.clear()
	for line: PackedVector3Array in _rails:
		for i in line.size() - 1:
			pave(Vector2(line[i].x, line[i].z), Vector2(line[i + 1].x, line[i + 1].z), 5.0)


func _corner(key: Vector2i) -> Vector2:
	return _city._bounds.position + Vector2(key) * _city._side


# The main streets of a district become part of the net.
func _connect(key: Vector2i) -> void:
	var origin := _corner(key)
	if not Theatre.BOUNDS.intersects(Rect2(origin, Vector2.ONE * _city._side)):
		return
	var roads: PackedVector2Array = _city._survey[key][1]
	var i := 0
	while i < roads.size():
		var end := i + int(roads[i].x)
		var half := absf(roads[i].y)
		if half >= MAIN:
			var before := -1
			for j in range(i + 2, end + 1):
				var steps := maxi(1, ceili(roads[j - 1].distance_to(roads[j]) / (JOINT * .7)))
				for k in steps + 1:
					var point := _joint(origin + roads[j - 1].lerp(roads[j], float(k) / steps), half)
					if before >= 0 and before != point:
						_net.connect_points(before, point)
					before = point
		i = end + 1


func _joint(p: Vector2, half: float) -> int:
	var square := Vector2i((p / JOINT).floor())
	if not _joints.has(square):
		_joints[square] = _joints.size()
		_net.add_point(_joints[square], p, 1.0 if half >= FAST else 1.35)
	return _joints[square]


func _districts(p: Vector2, room: float) -> Array[Vector2i]:
	var low := Vector2i(((p - Vector2.ONE * (room + 40) - _city._bounds.position) / _city._side).floor())
	var high := Vector2i(((p + Vector2.ONE * (room + 40) - _city._bounds.position) / _city._side).floor())
	var out: Array[Vector2i] = []
	for y in range(low.y, high.y + 1):
		for x in range(low.x, high.x + 1):
			if _city._survey.has(Vector2i(x, y)):
				out.append(Vector2i(x, y))
	return out


# The trees as they are planted, by the hand that plants them.
func reach(p: Vector2, room: float) -> void:
	for key in _districts(p, room):
		if _planted.has(key):
			continue
		_planted[key] = true
		var origin := _corner(key)
		var job = _city._new_block(key)
		job.build_tile(_city._survey[key], _city._heights)
		for row: PackedFloat32Array in job.stands if job.stands else []:
			for k in range(0, row.size(), 16):
				var at := origin + Vector2(row[k + 3], row[k + 11])
				note(woods, at, at)


func _read(key: Vector2i) -> void:
	var records: Array = _city._survey[key]
	var origin := _corner(key)
	for shapes: PackedVector3Array in [records[0], records[4]]:
		var i := 0
		while i < shapes.size():
			var count := int(shapes[i].x)
			for k in count:
				var a := shapes[i + 1 + k]
				var b := shapes[i + 1 + (k + 1) % count]
				note(walls, origin + Vector2(a.x, a.y), origin + Vector2(b.x, b.y))
			i += count + 1
	var roads: PackedVector2Array = records[1]
	var i := 0
	while i < roads.size():
		var end := i + int(roads[i].x)
		for j in range(i + 2, end + 1):
			pave(origin + roads[j - 1], origin + roads[j], absf(roads[i].y))
		i = end + 1


func built(p: Vector2, room: float, _height: float) -> bool:
	for key in _districts(p, room):
		if not _known.has(key):
			if _known.size() >= KEEP:
				_forget()
			_known[key] = true
			_read(key)
	return touches(walls, p, room, .5)


## Street trees do not stop a column.
func passable(_p: Vector2) -> bool:
	return true


func way(from: int, to: int) -> PackedVector2Array:
	return _net.get_point_path(PLACE + from, PLACE + to)


func roofs() -> Dictionary:
	var size := Vector2i((Theatre.BOUNDS.size / ROOF).ceil())
	var high := PackedInt32Array()
	high.resize(size.x * size.y)
	var raise := func(area: Rect2, top: float) -> void:
		var low := Vector2i(((area.position - Theatre.BOUNDS.position) / ROOF).floor()).max(Vector2i.ZERO)
		var far := Vector2i(((area.end - Theatre.BOUNDS.position) / ROOF).floor()).min(size - Vector2i.ONE)
		for y in range(low.y, far.y + 1):
			for x in range(low.x, far.x + 1):
				high[y * size.x + x] = maxi(high[y * size.x + x], ceili(top))
	for key: Vector2i in _city._survey:
		var origin := _corner(key)
		for shapes: PackedVector3Array in [_city._survey[key][0], _city._survey[key][4]]:
			var i := 0
			while i < shapes.size():
				var area := Rect2(origin + Vector2(shapes[i + 1].x, shapes[i + 1].y), Vector2.ZERO)
				var ground := 0.0
				for k in int(shapes[i].x):
					var p := origin + Vector2(shapes[i + 1 + k].x, shapes[i + 1 + k].y)
					area = area.expand(p)
					ground = maxf(ground, _city._heights.sample(p.x, p.y))
				raise.call(area, ground + shapes[i].y)
				i += int(shapes[i].x) + 1
	# The landmarks are models of their own.
	for box: AABB in _landmarks():
		raise.call(Rect2(box.position.x, box.position.z, box.size.x, box.size.z), box.end.y)
	return {"side": ROOF, "wide": size.x, "high": high}


func _landmarks() -> Array[AABB]:
	var out: Array[AABB] = []
	for shape: Array in game.landmarks._shapes:
		out.append(shape[0].global_transform * shape[1])
	for site: Node3D in game.landmarks._sites:
		var data: Dictionary = site.get_meta("extras")
		if data.has("site"):
			out.append(AABB(site.global_position, Vector3(0, data.site[3], 0)))
	for span: Node3D in game.landmarks._bridges:
		var data: Dictionary = span.get_meta("extras")
		for tower: float in data.towers:
			out.append(AABB(span.to_global(Vector3(tower, 0, 0)), Vector3(0, data.height, 0)))
	return out
