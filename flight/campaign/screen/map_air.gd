extends Node2D
## Flights and their ways: jets as nodes that are only moved, routes drawn when they change.
## The chosen route is amber with its points numbered; those that fly with it are white.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Ways := preload("res://flight/campaign/screen/ways.gd")
const Symbols := preload("res://flight/campaign/screen/symbols.gd")
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const SOON := 2400.0 # Whoever leaves within this time has a line on the map.

var map
var marks := {}
var scaled := 0.0 ## The scale of the last drawing.
var _was := []


class Mark extends Node2D:
	var id := 0
	var side := 0
	var task := -1
	var heading := -PI / 2
	var color := Look.BLUE
	var words := ""
	var last := Vector2.INF
	var left := false # The words stand at the left, for there is no room at the right.
	var _was := []

	func tell() -> void:
		var now := [snappedf(heading, .06), color, words, left]
		if now != _was:
			_was = now
			queue_redraw()

	func _draw() -> void:
		var way := Vector2.from_angle(heading)
		draw_line(way * 12, way * 26, Look.INK, 4, true)
		draw_line(way * 12, way * 25, color, 1.8, true)
		Symbols.flight(self, Vector2.ZERO, side, heading, color, task)
		if words:
			Symbols.label(self, Vector2(-15 - Look.wide(words, 17) if left else 15.0, 22), words, Look.WHITE if color != Look.AMBER else Look.AMBER)


func clear() -> void:
	for id in marks:
		marks[id].queue_free()
	marks.clear()


func chosen() -> Pieces.Flight:
	return map.war.flight(map.selected) if map.selected else null


# Who is in the air, and whom the radars have.
func refresh() -> void:
	var seen := {}
	var with := chosen()
	if map.shown.flights and not map.still:
		for flight: Pieces.Flight in map.war.flights:
			if flight.side != Theatre.BLUE or not flight.status in [Skies.OUT, Skies.BACK]:
				continue
			var mark := _mark(flight.id, flight.side, flight.task)
			seen[flight.id] = true
			mark.color = Look.AMBER if flight == with else (Look.WHITE if with and flight.package == with.package else Look.BLUE)
			mark.words = "You" if map.leg and flight == with else "%s, %s" % [flight.title, Roster.TASKS[flight.task]] if flight == with or flight.task in Roster.SUPPORT \
				or with and flight.package == with.package else ""
			mark.tell()
		for row in Facts.contacts(map.war):
			var mark := _mark(row.id, Theatre.RED, -1)
			seen[row.id] = true
			mark.color = Look.RED
			mark.modulate.a = 1 - .6 * row.ago / Facts.ECHO
			if mark.last.is_finite() and mark.last.distance_to(row.at) > 200:
				mark.heading = mark.last.angle_to_point(row.at)
			if not mark.last.is_finite() or mark.last.distance_to(row.at) > 200:
				mark.last = row.at
			mark.tell()
	for id in marks.keys():
		if not seen.has(id):
			marks[id].queue_free()
			marks.erase(id)
	var now := [map.war, map.selected, map.shown.routes, map.planned.size()]
	for flight: Pieces.Flight in map.war.flights:
		if _listed(flight):
			now.append([flight.id, flight.status, flight.leave, flight.route.size(), flight.seat])
	if now != _was:
		_was = now
		queue_redraw()


func _mark(id: int, side: int, task: int) -> Mark:
	if not marks.has(id):
		var mark := Mark.new()
		mark.id = id
		mark.side = side
		mark.task = task
		marks[id] = mark
		add_child(mark)
	return marks[id]


func move(_delta: float) -> void:
	var now: float = map.war.clock + map.war._rest
	for id in marks:
		var mark: Mark = marks[id]
		mark.scale = Vector2.ONE * lerpf(1, map.grain, .7)
		if mark.words:
			var on: Vector2 = mark.position + map.board.position
			var left: bool = on.x + 24 + Look.wide(mark.words, 17) > map.size.x - (150 if on.y < 130 else 0)
			if left != mark.left:
				mark.left = left
				mark.tell()
		if mark.side == Theatre.RED:
			mark.position = mark.last / map.metres
			continue
		var flight: Pieces.Flight = map.war.flight(id)
		if flight == null:
			continue
		if flight.task == Roster.Task.INTERCEPT and flight.status == Skies.OUT:
			# Goes where its prey goes, a step at a time.
			var old := mark.last if mark.last.is_finite() else flight.at
			if old.distance_to(flight.at) > 100:
				mark.heading = lerp_angle(mark.heading, old.angle_to_point(flight.at), .3)
				mark.tell()
			mark.last = old.lerp(flight.at, 1 - exp(-6 * _delta))
			mark.position = mark.last / map.metres
			continue
		if map.leg and id == map.selected: # The player's own jet.
			mark.position = map.ship / map.metres
			mark.heading = map.course
			mark.tell()
			continue
		var here := Skies.where(flight, now)
		var next := Skies.where(flight, now + 4)
		# Whoever is near the player flies by itself and not by the clock.
		mark.position = (flight.at if flight.live else Vector2(here.x, here.z)) / map.metres
		var way := Vector2(next.x - here.x, next.z - here.z)
		if way.length_squared() > 1:
			mark.heading = way.angle()
			mark.tell()


# -- Ways -----------------------------------------------------------------------------

func _listed(flight: Pieces.Flight) -> bool:
	return flight.side == Theatre.BLUE and (flight.status in [Skies.OUT, Skies.BACK] or flight.status < Skies.OUT and flight.leave < map.war.clock + SOON)


func _draw() -> void:
	if map == null or map.war == null or map.still:
		return
	scaled = map.metres
	var with := chosen()
	if map.shown.routes:
		for flight: Pieces.Flight in map.war.flights:
			if _listed(flight) and flight != with and not (with and flight.package == with.package):
				_line(flight.route, Color(Look.BLUE, .26), 1.1, false)
				_station(flight, Color(Look.BLUE, .5))
	if with:
		var package: Pieces.Package = map.war.package(with.package)
		for id in package.flights if package else []:
			var flight: Pieces.Flight = map.war.flight(id)
			if flight and flight != with:
				_line(flight.route, Color(Look.WHITE, .8), 1.5, false)
				_station(flight, Color(Look.WHITE, .8))
				Symbols.label(self, _middle(flight) + Vector2(10, -6), "%s, %s" % [flight.title, Roster.TASKS[flight.task]], Look.WHITE)
		_station(with, Look.AMBER)
		if map.planned.is_empty():
			_numbered(with.route, with)
	if not map.planned.is_empty():
		_numbered(map.planned, null)


func _middle(flight: Pieces.Flight) -> Vector2:
	var k := maxi(1, flight.route.size() / 3)
	return flight.route[k - 1].at.lerp(flight.route[k].at, .55) / map.metres


func _line(route: Array, color: Color, width: float, dark: bool) -> void:
	var points := PackedVector2Array()
	for point in route:
		points.append(point.at / map.metres)
	if points.size() < 2:
		return
	if dark:
		draw_polyline(points, Color(Look.INK, .7), width + 3.5, true)
	draw_polyline(points, color, width, true)


func _station(flight: Pieces.Flight, color: Color) -> void:
	for point in flight.route:
		if point.stay > 0:
			Symbols.racetrack(self, point.at / map.metres, (point.at + point.track * Skies.TRACK) / map.metres, clampf(900 / map.metres, 5, 40), color)


func _goal(route: Array) -> int:
	for i in route.size():
		if route[i].name in ["Target", "Station"]:
			return i
	return route.size() - 1


# The points of the amber route with their words, each of which looks for a free side.
# Out and home often pass the same point: it gets both numbers.
func _plates(route: Array, flight: Pieces.Flight) -> Array:
	var goal := _goal(route)
	var signs := {}
	for i in route.size():
		signs[route[i].at] = signs.get(route[i].at, []) + [i]
	var out := []
	var taken: Array[Rect2] = []
	for at: Vector2 in signs:
		var list: Array = signs[at]
		var first: int = list[0]
		var plate := {"at": at / map.metres, "goal": goal in list, "words": "/".join(PackedStringArray(list.map(func(i): return str(i + 1)))), "label": ""}
		plate.free = not plate.goal and (list.any(_turns.bind(flight)) if flight else Ways.turn(route, first))
		plate.past = list.all(func(i): return i < map.leg)
		plate.next = map.leg > 0 and map.leg in list
		if plate.goal:
			plate.label = "%d  %s  %s" % [goal + 1, War.hour(route[goal].time), Facts.feet(route[goal].height)]
		elif not plate.free and not plate.past:
			# On the ground the take-off counts, in the air the landing, often on the same field.
			var shown: int = list[-1] if map.leg else first
			plate.words = str(shown + 1) if map.leg or first == 0 else plate.words
			plate.label = War.hour(route[shown].time)
		plate.half = Vector2(12, 11) if plate.goal or not plate.free else Vector2(maxf(11, Look.wide(plate.words, 15, Look.BOLD) * .5 + 6), 11)
		taken.append(Rect2(plate.at - plate.half, plate.half * 2))
		out.append(plate)
	for plate in out:
		if plate.label:
			var wide := Look.wide(plate.label, 16, Look.MONO)
			for spot: Vector2 in [Vector2(20, -7), Vector2(20, 22), Vector2(-20 - wide, -7), Vector2(-20 - wide, 22), Vector2(20, -34)]:
				plate.spot = plate.at + spot
				plate.box = Rect2(plate.spot + Vector2(-5, -16), Vector2(wide + 10, 21))
				if not taken.any(func(r): return r.intersects(plate.box)):
					break
			taken.append(plate.box)
	return out


## Before units and names look for room: the points of the amber route.
func claim(room) -> void:
	var with := chosen()
	if map.still or with == null and map.planned.is_empty():
		return
	for plate in _plates(map.planned if map.planned else with.route, null if map.planned else with):
		room.take(Rect2(plate.at - plate.half, plate.half * 2))
		if plate.label:
			room.take(plate.box)


func _numbered(route: Array, flight: Pieces.Flight) -> void:
	var goal := _goal(route)
	var leg: int = map.leg if flight else 0
	_line(route.slice(maxi(goal, leg)), Color(Look.AMBER, .55), 1.8, true)
	_line(route.slice(leg, maxi(goal + 1, leg)), Look.AMBER, 3, true)
	if leg:
		_line(route.slice(0, leg), Color(Look.AMBER, .3), 1.4, true)
		_line([{"at": map.ship}, route[leg]], Look.AMBER, 3, true)
	for plate in _plates(route, flight):
		var here: Vector2 = plate.at
		var ink := Color(Look.AMBER, .45) if plate.past else Look.AMBER
		if plate.next:
			draw_circle(here, 21, Look.INK, false, 4, true)
			draw_circle(here, 21, Look.WHITE, false, 2, true)
		if plate.label:
			Symbols.label(self, plate.spot, plate.label, Look.AMBER, Look.MONO, 16)
		if plate.goal:
			var up := Vector2(0, -13)
			draw_colored_polygon(PackedVector2Array([here + up * 1.25, here + Vector2(13.5, 9.5), here + Vector2(-13.5, 9.5)]), Look.INK)
			draw_colored_polygon(PackedVector2Array([here + up, here + Vector2(10.5, 7.5), here + Vector2(-10.5, 7.5)]), ink)
			continue
		if plate.free:
			var box := Rect2(here - plate.half, plate.half * 2)
			draw_rect(box.grow(2), Look.INK)
			draw_rect(box, Look.GLOW)
			draw_rect(box, Look.AMBER, false, 1.8)
		else:
			draw_circle(here, 13.5, Look.INK, true, -1, true)
			draw_circle(here, 11, Look.GLOW, true, -1, true)
			draw_circle(here, 11, ink, false, 2, true)
		Look.write(self, Vector2(here.x - plate.half.x, here.y + 5.5), plate.words, 15, ink, Look.BOLD, plate.half.x * 2, Look.MIDDLE)


## The turning point of the amber route under a point, or -1.
func handle_at(at: Vector2) -> int:
	var flight := chosen()
	var route: Array = map.planned if map.planned else (flight.route if flight else [])
	for i in route.size():
		if at.distance_squared_to(route[i].at / map.metres) < 15 * 15:
			if Ways.turn(route, i) if map.planned else _turns(i, flight):
				return i
	return -1


# Whether the player may move this point: in the air only those ahead.
func _turns(i: int, flight: Pieces.Flight) -> bool:
	return i >= map.leg and Ways.turn(flight.route, i) if map.leg else Ways.movable(map.war, flight, i)


## In the air: the point of the route here, rather one ahead than one behind, or -1.
func point_at(at: Vector2) -> int:
	var flight := chosen()
	var found := -1
	if map.leg and flight:
		for i in range(1, flight.route.size()):
			if found < map.leg and at.distance_squared_to(flight.route[i].at / map.metres) < 15 * 15:
				found = i
	return found


## How far it is from the jet, and in which direction.
func way_to(point: int) -> String:
	var way: Vector2 = chosen().route[point].at - map.ship
	return "%s, %03d°" % [Facts.miles(way.length()), roundi(rad_to_deg(way.angle()) + 450) % 360]


func about_point(i: int) -> Array:
	var flight := chosen()
	return [["%d  %s" % [i + 1, flight.route[i].name], Look.AMBER], [way_to(i), Look.WHITE],
		["You fly to it" if i == map.leg else "Click to fly to it next", Look.SOFT]] + ([["Drag to move it", Look.SOFT]] if _turns(i, flight) else [])


func flight_at(at: Vector2) -> int:
	for id in marks:
		if marks[id].side == Theatre.BLUE and at.distance_squared_to(marks[id].position) < 15 * 15:
			return id
	for id in marks:
		if at.distance_squared_to(marks[id].position) < 15 * 15:
			return id
	return 0


func about(id: int) -> Array:
	var flight: Pieces.Flight = map.war.flight(id)
	if flight == null:
		return []
	if flight.side == Theatre.RED:
		return [["Enemy aircraft", Look.RED], ["On radar " + ("now" if map.war.clock - flight.seen < 20 else "%d s ago" % int(map.war.clock - flight.seen)), Look.SOFT]]
	return [[flight.title, Look.BLUE], ["%s, %s" % [Facts.aircraft(flight), Roster.TASK_TITLES[flight.task]], Look.WHITE],
		["%s, %s" % [Facts.status(map.war, flight), Facts.feet(flight.height)], Look.SOFT]]
