extends RefCounted
## Where things stand on the real ground: open, dry and level spots around every place,
## surveyed once from the scenery by survey.gd.
const Theatre := preload("res://flight/campaign/theatre.gd")
const PATH := "res://flight/campaign/grounds.dat"

static var _data := []


static func _load() -> Array:
	if _data.is_empty() and FileAccess.file_exists(PATH):
		_data = FileAccess.open(PATH, FileAccess.READ).get_var()
	return _data


## The installations of a place in good order.
static func works(place: int) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var data := _load()
	var kind: int = Theatre.PLACES[place].kind
	var n := 0
	for row in Theatre.WORKS[kind]:
		for i in row[1]:
			var at := Theatre.PLACES[place].at + Vector2.from_angle(n * 2.4) * (180 + 40 * n)
			var turn := 0.0
			if place < data.size() and n < data[place].works.size():
				var found: Vector3 = data[place].works[n]
				at = Vector2(found.x, found.y)
				turn = found.z
			out.append({"model": row[0], "at": at, "turn": turn, "health": 1.0, "said": 1.0})
			n += 1
	return out


## Spots for vehicles around a place: x, z and the direction they face.
static func posts(place: int) -> Array:
	var data := _load()
	return data[place].posts if place < data.size() else []


## A position for the nth battery of a place, away from its middle.
static func position(place: int, n: int) -> Vector2:
	var data := _load()
	if place < data.size() and not data[place].batteries.is_empty():
		var found: Vector3 = data[place].batteries[n % data[place].batteries.size()]
		return Vector2(found.x, found.y)
	return Theatre.PLACES[place].at + Vector2.from_angle(n * 2.4 + place) * 700


## Some open spot close to a point.
static func near(at: Vector2, rng: RandomNumberGenerator) -> Vector2:
	var best := at + Vector2(rng.randf_range(-400, 400), rng.randf_range(-400, 400))
	var data := _load()
	if data.is_empty():
		return best
	var place := 0
	for i in Theatre.PLACES.size():
		if Theatre.PLACES[i].at.distance_squared_to(at) < Theatre.PLACES[place].at.distance_squared_to(at):
			place = i
	var spots: Array = data[place].posts
	if spots.is_empty():
		return best
	var found: Vector3 = spots[rng.randi_range(0, spots.size() - 1)]
	return Vector2(found.x, found.y)
