extends RefCounted
## Where things stand on the real ground: open, dry and level spots around every place
## and along every road, surveyed once from the scenery by survey.gd.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const SQUAD := 16 # Spots a battalion takes up around a place.
const STEP := 5.0 # Metres in one step of the heights of the mountains.
const EYE := 12.0 # Metres of a radar above the ground.

static var _data := {}
static var _city := ""


static func _load() -> Dictionary:
	if _city != Theatre.plan.city:
		_city = Theatre.plan.city
		_data = FileAccess.open(Theatre.plan.grounds, FileAccess.READ).get_var()
	return _data


## The installations of a place in good order.
static func works(place: int) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var spots: Array = _load().places[place].works
	for row in Theatre.WORKS[Theatre.PLACES[place].kind]:
		for i in row[1]:
			var spot: Vector3 = spots[out.size()]
			out.append({"model": row[0], "at": Vector2(spot.x, spot.y), "turn": spot.z, "health": 1.0, "said": 1.0})
	return out


## A position for the nth battery of a place.
static func position(place: int, n: int) -> Vector2:
	var spots: Array = _load().places[place].batteries
	var spot: Vector3 = spots[n % spots.size()]
	return Vector2(spot.x, spot.y)


## The road between two neighbours: x, z and heading every 20 metres. No heading, no ground.
static func lane(from: int, to: int) -> PackedVector3Array:
	return _load().lanes[Vector2i(mini(from, to), maxi(from, to))]


## Where a column is that has come so far, 0 to 1, from one place to the next.
static func along(from: int, to: int, gone: float) -> Vector2:
	var points := lane(from, to)
	var u := clampf(gone if from < to else 1 - gone, 0, 1) * (points.size() - 1)
	var i := mini(int(u), points.size() - 2)
	return Vector2(points[i].x, points[i].y).lerp(Vector2(points[i + 1].x, points[i + 1].y), u - i)


## The highest roof along a line, in metres above the sea. 0 where no tower reaches up to
## where the jets fly.
static func roof(from: Vector2, to: Vector2) -> float:
	var roofs: Dictionary = _load().get("roofs", {})
	if roofs.is_empty():
		return 0.0
	var side: float = roofs.side
	var high: PackedInt32Array = roofs.high
	var wide: int = roofs.wide
	var steps := maxi(1, ceili(from.distance_to(to) / side))
	var out := 0
	for i in steps + 1:
		var cell := Vector2i(((from.lerp(to, float(i) / steps) - Theatre.BOUNDS.position) / side).floor())
		for y in range(maxi(0, cell.y - 1), mini(high.size() / wide, cell.y + 2)):
			for x in range(maxi(0, cell.x - 1), mini(wide, cell.x + 2)):
				out = maxi(out, high[y * wide + x])
	return out


# -- Mountains, where the theatre has them. Everywhere else the ground is 0 and hides nobody.

static func hilly() -> bool:
	return _load().has("hills")


## How high the ground is at a point.
static func ground(at: Vector2) -> float:
	var hills: Dictionary = _load().get("hills", {})
	return hills.mean[_square(hills, at)] * STEP if hills else 0.0


static func _square(hills: Dictionary, at: Vector2) -> int:
	var wide: int = hills.wide
	var cell := Vector2i(((at - Theatre.BOUNDS.position) / hills.side).floor()).clamp(Vector2i.ZERO, Vector2i(wide, hills.mean.size() / wide) - Vector2i.ONE)
	return cell.y * wide + cell.x


## The highest ground along a line, with some room on both sides.
static func ridge(from: Vector2, to: Vector2) -> float:
	var hills: Dictionary = _load().get("hills", {})
	if hills.is_empty():
		return 0.0
	var high: PackedByteArray = hills.high
	var wide: int = hills.wide
	var tall := high.size() / wide
	var steps := maxi(1, ceili(from.distance_to(to) / hills.side))
	var out := 0
	for i in steps + 1:
		var cell := Vector2i(((from.lerp(to, float(i) / steps) - Theatre.BOUNDS.position) / hills.side).floor())
		for y in range(maxi(0, cell.y - 1), mini(tall, cell.y + 2)):
			for x in range(maxi(0, cell.x - 1), mini(wide, cell.x + 2)):
				out = maxi(out, high[y * wide + x])
	return out * STEP


## Where a radar on the ground looks from.
static func eye(at: Vector2) -> Vector3:
	return Vector3(at.x, ground(at) + EYE, at.y)


## Whether a mountain stands between two points, both in metres above the sea.
static func hidden(from: Vector3, to: Vector3) -> bool:
	var hills: Dictionary = _load().get("hills", {})
	if hills.is_empty():
		return false
	var mean: PackedByteArray = hills.mean
	var side: float = hills.side
	var wide: int = hills.wide
	var steps := floori(Vector2(to.x - from.x, to.z - from.z).length() / side)
	var step := (to - from) / maxi(1, steps)
	var p := from - Vector3(Theatre.BOUNDS.position.x, 0, Theatre.BOUNDS.position.y)
	# The squares at both ends are too coarse to tell.
	for i in range(1, steps):
		p += step
		var x := int(p.x / side)
		var at := int(p.z / side) * wide + x
		if x >= 0 and x < wide and at >= 0 and at < mean.size() and mean[at] * STEP > p.y:
			return true
	return false


## The lowest height above the sea at which a radar sees something over a point.
static func sight(from: Vector3, at: Vector2) -> float:
	var hills: Dictionary = _load().get("hills", {})
	if hills.is_empty():
		return 0.0
	var out := ground(at)
	var eye := Vector2(from.x, from.z)
	var steps := floori(eye.distance_to(at) / hills.side)
	for i in range(1, steps):
		out = maxf(out, from.y + (ground(eye.lerp(at, float(i) / steps)) - from.y) * steps / i)
	return out


## How far a radar sees in one direction what flies this high above the ground, up to its reach.
static func view(from: Vector3, angle: float, reach: float, height: float) -> float:
	var hills: Dictionary = _load().get("hills", {})
	if hills.is_empty():
		return reach
	var way := Vector2.from_angle(angle)
	var side: float = hills.side
	var steepest := -INF
	for i in range(1, ceili(reach / side)):
		var high := ground(Vector2(from.x, from.z) + way * i * side) - from.y
		if high + height < steepest * i:
			return i * side
		steepest = maxf(steepest, high / i)
	return reach


## One spot per vehicle of a unit: x, z and heading. Without a heading it is on a bridge
## or a boat and cannot be seen. More spots than vehicles for whoever keeps the gaps of the lost.
static func stand(war, unit: Pieces.Unit, spots := 0) -> PackedVector3Array:
	var out := PackedVector3Array()
	var count := maxi(spots, unit.vehicles.size())
	if unit is Pieces.Battery:
		for i in count:
			var at: Vector2 = unit.spot
			if unit.kind == "Fleet":
				out.append(Vector3(at.x + 420 * i, at.y + 260 * (i % 2), unit.course))
				continue
			# The radar in the middle, the others around it, looking out.
			if i:
				var a := unit.id * 1.3 + TAU * i / maxi(1, unit.full - 1)
				at += Vector2.from_angle(a) * (25 if i % 2 else 29)
				out.append(Vector3(at.x, at.y, atan2(-cos(a), -sin(a)) + .4))
			else:
				out.append(Vector3(at.x, at.y, unit.id * 1.3))
		return out
	if unit.next >= 0:
		var points := lane(unit.at, unit.next)
		var forth: bool = unit.at < unit.next
		var head := int(clampf(unit.gone if forth else 1 - unit.gone, 0, 1) * (points.size() - 1))
		for i in count:
			var k := clampi(head - (i * 3 / 2 if forth else -i * 3 / 2), 0, points.size() - 1)
			var point := points[k]
			out.append(point if forth else Vector3(point.x, point.y, point.z + PI))
		return out
	var rank := 0
	for other in war.battalions:
		if other == unit:
			break
		rank += int(other.at == unit.at and other.next < 0)
	var posts: Array = _load().places[unit.at].posts
	for i in count:
		out.append(posts[(rank * SQUAD + i) % posts.size()])
	return out
