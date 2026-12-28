extends Node2D
## What lies on the ground and does not move while one looks: roads, the reach of missiles,
## the front, marches and battles, and the buildings from close by. Drawn once per
## scale. Like the other layers no Control: that would be culled by the box it does not have.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Symbols := preload("res://flight/campaign/screen/symbols.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const TOOTH := 21.0 # Units between two teeth of the front.
const LOW := 130.0 # Metres above the ground of a jet that hides,
const LOOKS := 90 # and directions in which a radar looks for it.
const CLOSE := 26.0 # Metres per unit from which buildings are worth drawing.

var map
var _rows: Array[Dictionary] = [] # The units as Facts gives them.
var _was := []
var _views := {} # Position and reach of a battery -> how far it sees low flyers, all around.


## Looks at everything again, and draws it when something of it is another.
func arrange() -> void:
	_rows = Facts.units(map.war)
	var now := [map.war, map.metres, map.shown.duplicate(), map.war.changed, map.war.places.map(func(p): return p.side)]
	for row in _rows:
		now.append([row.id, (row.at / map.metres).round(), row.to, row.fighting, row.attack, snappedf(row.known, .1) if row.battery else 0.0])
	if now != _was:
		_was = now
		queue_redraw()


func _draw() -> void:
	if map == null or map.war == null:
		return
	if map.shown.ways:
		_ways()
	if map.shown.reach:
		_reaches()
	if map.metres < CLOSE:
		_buildings()
	if map.shown.front:
		for line: PackedVector2Array in map.front.lines:
			_front(line)
	if map.shown.ground and not map.still:
		_marches()


func _ways() -> void:
	for i in Theatre.PLACES.size():
		var place := Theatre.PLACES[i]
		for id: String in place.ways:
			var j := Theatre.index(id)
			if j > i:
				var a: int = map.war.places[i].side
				var same: bool = a == map.war.places[j].side
				draw_line(place.at / map.metres, Theatre.PLACES[j].at / map.metres, Color(Look.SIDES[a], .34) if same else Color(Look.WHITE, .22), 1.2, true)


func _reaches() -> void:
	for row in _rows:
		if not row.battery:
			continue
		var reach: float = Roster.DEFENCES[row.kind].reach / map.metres
		var at: Vector2 = row.at / map.metres
		var color: Color = Look.SIDES[row.side]
		if row.side == Theatre.RED:
			var sure: float = clampf(row.known, .25, 1)
			if Grounds.hilly():
				draw_colored_polygon(_view(row.at, Roster.DEFENCES[row.kind].reach), Color(color, .08 * sure))
			else:
				draw_circle(at, reach, Color(color, .045 * sure))
			draw_arc(at, reach, 0, TAU, clampi(int(reach * .7), 32, 128), Color(color, .30 + .45 * sure), 1.6, true)
		else:
			draw_arc(at, reach, 0, TAU, clampi(int(reach * .7), 32, 128), Color(color, .26), 1.2, true)


# Where a battery sees a jet that flies low: up to the mountains around it.
func _view(at: Vector2, reach: float) -> PackedVector2Array:
	var key := Vector3(at.x, at.y, reach)
	if not _views.has(key):
		var far := PackedVector2Array()
		for i in LOOKS:
			far.append(Vector2.from_angle(i * TAU / LOOKS) * Grounds.view(Grounds.eye(at), i * TAU / LOOKS, reach, LOW))
		_views[key] = far
	return Transform2D(0, Vector2.ONE / map.metres, 0, at / map.metres) * _views[key]


# Their ground lies to the left of the way the line runs: red teeth there, blue on our side.
func _front(line: PackedVector2Array) -> void:
	var path := PackedVector2Array()
	for p in line:
		var here: Vector2 = p / map.metres
		if path.is_empty() or path[-1].distance_squared_to(here) > 9:
			path.append(here)
	if path.size() < 3:
		return
	var red := PackedVector2Array()
	var blue := PackedVector2Array()
	for i in path.size():
		var way := path[maxi(0, i - 1)].direction_to(path[mini(path.size() - 1, i + 1)])
		var left := way.orthogonal()
		red.append(path[i] + left * 1.8)
		blue.append(path[i] - left * 1.8)
	draw_polyline(path, Color(Look.INK, .75), 9, true)
	draw_polyline(blue, Look.BLUE, 2.8, true)
	draw_polyline(red, Look.RED, 2.8, true)
	var gone := TOOTH * .5
	for i in path.size() - 1:
		var far := path[i].distance_to(path[i + 1])
		while gone <= far:
			var way := path[i].direction_to(path[i + 1])
			var at := path[i] + way * gone
			var left := way.orthogonal()
			draw_colored_polygon(PackedVector2Array([at + left * 2 - way * 5, at + left * 10.5, at + left * 2 + way * 5]), Look.RED)
			draw_line(at - left * 2, at - left * 7, Look.BLUE, 2.4, true)
			gone += TOOTH
		gone -= far


func _marches() -> void:
	var battles := {}
	for row in _rows:
		if row.fighting:
			var where: int = row.to if row.to >= 0 else Theatre.index_near(row.at)
			battles[where] = battles.get(where, row.at)
			if row.attack:
				battles[where] = row.at
		if row.to >= 0:
			var from: Vector2 = row.at / map.metres
			var to: Vector2 = Theatre.PLACES[row.to].at / map.metres
			Symbols.arrow(self, from, to, Color(Look.SIDES[row.side], .9 if row.attack else .6), row.attack)
	for place: int in battles:
		var at: Vector2 = battles[place]
		if at.distance_to(Theatre.PLACES[place].at) > 100:
			at = at.lerp(Theatre.PLACES[place].at, .5)
		Symbols.battle(self, at / map.metres)


# Runways in their true place and every building of a place, as far as we know them.
func _buildings() -> void:
	for i in Theatre.PLACES.size():
		var site = map.war.places[i]
		var color: Color = Look.SIDES[site.side]
		for work in site.works:
			var at: Vector2 = work.at / map.metres
			if work.model == "Runway":
				var half: Vector2 = Vector2.from_angle(work.turn - PI / 2) * (520 / map.metres)
				draw_line(at - half, at + half, Color(Look.INK, .8), 70 / map.metres + 3)
				draw_line(at - half, at + half, Color(color if work.said > .5 else Look.AMBER, .9), 70 / map.metres)
				continue
			var r := maxf(2.5, 34 / map.metres)
			if work.said > .5:
				draw_rect(Rect2(at - Vector2.ONE * r, Vector2.ONE * r * 2), Color(color, .85))
			else:
				draw_line(at - Vector2.ONE * r, at + Vector2.ONE * r, Look.AMBER, 1.6)
				draw_line(at + Vector2(-r, r), at + Vector2(r, -r), Look.AMBER, 1.6)
