extends RefCounted
## What survey.gd asks the scenery of a city: what is built, planted and paved where, and
## which way a column takes. One script per kind of scenery beside this one.
const Theatre := preload("res://flight/campaign/theatre.gd")
const HASH := 32.0 # Side of the squares in which trees, walls and pavement are looked up.

var game: Node
# Square -> three points for every piece in it: both ends, and half the width.
var woods := {}
var tar := {}


func _init(flight: Node) -> void:
	game = flight


## Reads whatever of the scenery is not read as one goes.
func open() -> void:
	pass


## Reads the trees around a circle that somebody is about to ask for.
func reach(_p: Vector2, _room: float) -> void:
	pass


## Whether a building stands in this circle.
func built(_p: Vector2, _room: float, _height: float) -> bool:
	return false


## The way from one place to a neighbour, every few metres, before it is smoothed.
func way(_from: int, _to: int) -> PackedVector2Array:
	return PackedVector2Array()


## The highest roof in every square of the board, in metres above the sea, for a city whose
## towers reach up to where the jets fly; empty for any other.
func roofs() -> Dictionary:
	return {}


## No crown and, unless they do not matter, no pavement within this circle.
func clear(p: Vector2, room: float, roads := true) -> bool:
	reach(p, room)
	return not touches(woods, p, room) and not (roads and touches(tar, p, room))


## Room for a vehicle on its way.
func passable(p: Vector2) -> bool:
	return clear(p, 4, false)


static func touches(map: Dictionary, p: Vector2, room: float, gap := 2.5) -> bool:
	for x in range(floori((p.x - room - 12) / HASH), floori((p.x + room + 12) / HASH) + 1):
		for y in range(floori((p.y - room - 12) / HASH), floori((p.y + room + 12) / HASH) + 1):
			if not map.has(Vector2i(x, y)):
				continue
			var pieces: PackedVector2Array = map[Vector2i(x, y)]
			for i in range(0, pieces.size(), 3):
				if Geometry2D.get_closest_point_to_segment(p, pieces[i], pieces[i + 1]).distance_to(p) < room + pieces[i + 2].x + gap:
					return true
	return false


static func note(into: Dictionary, a: Vector2, b: Vector2, half := 0.0) -> void:
	var low := (a.min(b) / HASH).floor()
	var high := (a.max(b) / HASH).floor()
	for x in range(int(low.x), int(high.x) + 1):
		for y in range(int(low.y), int(high.y) + 1):
			var key := Vector2i(x, y)
			if not into.has(key):
				into[key] = PackedVector2Array()
			into[key].append(a)
			into[key].append(b)
			into[key].append(Vector2(half, 0))


func pave(a: Vector2, b: Vector2, half: float) -> void:
	note(tar, a, b, half)
