extends Node2D
## Places and their names. Names stand where nothing else does, airfields first; the least
## of them wait until somebody comes closer.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Symbols := preload("res://flight/campaign/screen/symbols.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Kind := Theatre.Kind
const SIZE := 18

var map
var room := Room.new()
var _was := []
var _signs := [] # Text, place of its base line, colour.
var _order: Array = range(Theatre.PLACES.size())


## Rectangles that are taken, in boxes, so that a look at the neighbours is enough.
class Room:
	const BOX := 48.0
	var boxes := {}

	func _cells(r: Rect2) -> Array[Vector2i]:
		var out: Array[Vector2i] = []
		for x in range(floori(r.position.x / BOX), floori(r.end.x / BOX) + 1):
			for y in range(floori(r.position.y / BOX), floori(r.end.y / BOX) + 1):
				out.append(Vector2i(x, y))
		return out

	func open(r: Rect2) -> bool:
		for cell in _cells(r):
			for other: Rect2 in boxes.get(cell, []):
				if other.intersects(r):
					return false
		return true

	func take(r: Rect2) -> void:
		for cell in _cells(r):
			if boxes.has(cell):
				boxes[cell].append(r)
			else:
				boxes[cell] = [r]


func _init() -> void:
	_order.sort_custom(func(a, b): return _rank(a) > _rank(b))


static func _rank(i: int) -> float:
	var place := Theatre.PLACES[i]
	return place.worth + {Kind.AIRFIELD: 20.0, Kind.HEADQUARTERS: 9.0, Kind.RADAR: 6.0, Kind.PORT: 5.0, Kind.DEPOT: 5.0}.get(place.kind, 0.0)


## Before anybody else looks for a place: the signs of the places themselves.
func begin() -> void:
	room = Room.new()
	for i in Theatre.PLACES.size():
		var r := 11.0 if Theatre.PLACES[i].kind == Kind.AIRFIELD else (6.0 if Theatre.PLACES[i].kind == Kind.TOWN else 9.0)
		room.take(Rect2(Theatre.PLACES[i].at / map.metres - Vector2.ONE * r, Vector2.ONE * r * 2))


func arrange() -> void:
	_signs.clear()
	if map.shown.names:
		for i: int in _order:
			var place := Theatre.PLACES[i]
			var words := place.title
			if place.kind == Kind.AIRFIELD and map.metres > 48:
				words = place.code
			var at: Vector2 = place.at / map.metres
			var wide := Look.wide(words, SIZE)
			var gap := 15.0 if place.kind == Kind.AIRFIELD else 12.0
			if map.still and not Rect2(Vector2(4, 4), map.size - Vector2(8, 8)).encloses(Rect2(map.on_map(place.at) + Vector2(-9, -9), Vector2(18, 18))):
				continue
			for spot: Vector2 in [Vector2(gap, 6), Vector2(-gap - wide, 6), Vector2(-wide / 2, -gap - 2), Vector2(-wide / 2, gap + 14)]:
				var box := Rect2(at + spot + Vector2(-2, -15), Vector2(wide + 4, 19))
				if map.still and (box.position.x + map.board.position.x < 4 or box.end.x + map.board.position.x > map.size.x - 4):
					continue
				if room.open(box):
					room.take(box)
					_signs.append([words, (at + spot).round(), Look.SIDES[map.war.places[i].side]])
					break
	var now := [map.metres, _signs.duplicate()]
	for i in Theatre.PLACES.size():
		var site: Pieces.Site = map.war.places[i]
		var stands: bool = Facts.airfield(map.war, i).open if Theatre.PLACES[i].kind == Kind.AIRFIELD else site.works.is_empty() or Facts.stands(map.war, i) >= .5
		now.append([site.side, stands, snappedf(site.taking, .02)])
	if now != _was:
		_was = now
		queue_redraw()


func _draw() -> void:
	if map == null or map.war == null:
		return
	for i in Theatre.PLACES.size():
		var place := Theatre.PLACES[i]
		var site = map.war.places[i]
		var color: Color = Look.SIDES[site.side]
		var at: Vector2 = place.at / map.metres
		if place.kind == Kind.AIRFIELD:
			if map.metres < 26:
				continue # Its runways are there themselves.
			var turns := []
			for work in site.works:
				if work.model == "Runway" and not turns.any(func(t): return absf(sin(t - work.turn)) < .1):
					turns.append(work.turn)
			Symbols.place(self, at, place.kind, color, turns, Facts.airfield(map.war, i).open)
		else:
			Symbols.place(self, at, place.kind, color)
			if site.works and Facts.stands(map.war, i) < .5:
				draw_line(at + Vector2(-9, 9), at + Vector2(9, -9), Look.INK, 5, true)
				draw_line(at + Vector2(-9, 9), at + Vector2(9, -9), Look.AMBER, 2.2, true)
		if site.taking > 0:
			draw_arc(at, 14.5, -PI / 2, -PI / 2 + TAU * site.taking, 24, Look.SIDES[1 - site.side], 2.6, true)
	for one: Array in _signs:
		draw_string_outline(Look.TEXT, one[1].round(), one[0], Look.LEFT, -1, SIZE, 6, Color(Look.INK, .85))
		Look.write(self, one[1], one[0], SIZE, one[2])


func place_at(at: Vector2) -> int:
	for i in Theatre.PLACES.size():
		if at.distance_squared_to(Theatre.PLACES[i].at / map.metres) < 14 * 14:
			return i
	return -1


func about(i: int) -> Array:
	var place := Theatre.PLACES[i]
	var site: Pieces.Site = map.war.places[i]
	var out := [[place.title, Look.SIDES[site.side]], ["%s, %s" % [Theatre.KIND_NAMES[place.kind], "ours" if site.side == Theatre.BLUE else "held by the invasion"], Look.SOFT]]
	if site.works:
		out.append([Facts.damage(map.war, i), Look.WHITE])
	if site.side == Theatre.RED and site.works:
		out.append(["Last pictures " + Facts.ago(maxf(0, map.war.clock - site.scouted)), Look.MUTED])
	if site.taking > 0:
		out.append(["Falling, %d%% taken" % roundi(site.taking * 100), Look.AMBER])
	return out
