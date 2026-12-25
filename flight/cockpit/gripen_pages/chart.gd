extends "res://flight/cockpit/gripen_pages/signs.gd"
## MAP: the ground around the jet, heading up, with the route, the airfields and everything in the air.
const AREA := Rect2(30, 10, 452, 552)
const HERE := Vector2(256, 418)
const RIM := 330.0 # Pixels to the selected range.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	_places(on, pen, see)
	_route(on, pen, see)
	if see.nav.radar:
		for contact in see.contacts:
			var at := project(Vector2(contact.place.x, contact.place.z), see, HERE, RIM)
			if AREA.grow(-12).has_point(at):
				track(on, pen, see, contact, at)
			elif contact.kind == Picture.HOSTILE:
				# Off the map: a dart at its edge points the way.
				var rim := at.clamp(AREA.position + Vector2.ONE * 14, AREA.end - Vector2.ONE * 14)
				aircraft(on, rim, (at - HERE).angle() + PI / 2, 11, SUN)
	horizon(on, pen, see, Vector2(256, 348), AREA.size.x * .5)
	own(on, pen, HERE)
	_scale(on, pen, see)
	# Black again around the map.
	for strip: Rect2 in [Rect2(0, 0, AREA.position.x, TALL), Rect2(AREA.end.x, 0, 512 - AREA.end.x, TALL), Rect2(0, 0, 512, AREA.position.y), Rect2(0, AREA.end.y, 512, TALL - AREA.end.y)]:
		on.draw_rect(strip, NIGHT)
	_data(on, pen, see)


static func _places(on: Control, pen: Stroke, see: Picture) -> void:
	# The edge of the area the jet may use.
	var edge: Rect2 = see.nav.bounds
	var corners := [edge.position, Vector2(edge.end.x, edge.position.y), edge.end, Vector2(edge.position.x, edge.end.y)]
	pen.path(corners.map(func(corner: Vector2) -> Vector2: return project(corner, see, HERE, RIM)), true)
	pen.flush(on, Color(WHITE, .7), 1, 2)
	for strip in see.nav.runways():
		on.draw_line(project(strip[0], see, HERE, RIM), project(strip[1], see, HERE, RIM), WHITE, 4, true)
	var named := see.nav.places()
	var taken: Array[Rect2] = []
	for title: String in named:
		var at := project(named[title], see, HERE, RIM)
		if not AREA.grow(-10).has_point(at):
			continue
		pen.line(at + Vector2(-8, -3), at + Vector2(8, 3))
		pen.line(at + Vector2(-3, 7), at + Vector2(3, -7))
		pen.flush(on, WHITE, 1, 2.4)
		var words := Rect2(at + Vector2(10, -18), Vector2(Stroke.width(title, 13) + 4, 18))
		if words.end.x > AREA.end.x or taken.any(func(other: Rect2) -> bool: return other.intersects(words)):
			continue
		taken.append(words)
		pen.text(words.position + Vector2(0, 15), title, 13)
		pen.flush(on, WHITE, 1, 2.4)


static func _route(on: Control, pen: Stroke, see: Picture) -> void:
	var last := HERE + Vector2(0, -15)
	for i in see.nav.route.size():
		var at := project(see.nav.route[i], see, HERE, RIM)
		pen.line(last, at)
		pen.arc(at, 10, 0, TAU, 20)
		pen.text(at + Vector2(15, 5), "W%d" % (i + 1), 14)
		last = at
	pen.flush(on, AQUA, 1, 3)


# How far the map reaches, in a box at the foot of a bracket.
static func _scale(on: Control, pen: Stroke, see: Picture) -> void:
	pen.path([Vector2(454, HERE.y - RIM), Vector2(464, HERE.y - RIM), Vector2(464, HERE.y), Vector2(454, HERE.y)])
	pen.flush(on, WHITE, 1, 2.6)
	pen.text(Vector2(448, HERE.y - RIM + 7), str(see.nav.km), 15, 1)
	pen.flush(on, WHITE, 1, 2.8)
	Marks.plaque(on, Vector2(426, HERE.y + 2), "%d KM" % see.nav.km, 13, WHITE, true)


static func _data(on: Control, pen: Stroke, see: Picture) -> void:
	var way := steering(see)
	pen.text(Vector2(410, 584), way[0] if way[0] else "NO WP", 15, .5)
	pen.text(Vector2(476, 606), "R " + (way[1] if way[0] else "--"), 15, 1)
	pen.text(Vector2(476, 628), "TT " + (way[2] if way[0] else "--.--.--"), 15, 1)
	pen.text(Vector2(476, 650), "A%d M %.2f" % [see.panel.altitude_ft, see.systems.mach], 15, 1)
	pen.text(Vector2(476, 676), "END " + _endurance(see.systems), 16, 1)
	pen.text(Vector2(36, 584), "HDG %03d" % see.panel.heading, 15)
	pen.text(Vector2(36, 606), "GS %d" % Marks.ground_speed(see), 15)
	pen.flush(on, WHITE, 1, 2.8)
	var jet: Systems = see.systems
	pen.text(Vector2(36, 628), "FUEL %d%%" % jet.percent(), 15)
	pen.flush(on, CAPTION if jet.lit("FUEL LOW") or jet.lit("BINGO") else WHITE, 1, 2.8)
	pen.text(Vector2(36, 676), clock(see), 13)
	pen.flush(on, WHITE, 1, 2.6)


# How long the fuel lasts at the flow of this moment, hours and minutes.
static func _endurance(jet: Systems) -> String:
	if jet.flow < 50:
		return "-.--"
	var minutes := mini(int(jet.fuel / jet.flow * 60), 599)
	return "%d.%02d" % [minutes / 60, minutes % 60]
