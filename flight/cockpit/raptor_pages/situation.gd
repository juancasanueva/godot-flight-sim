extends "res://flight/cockpit/raptor_pages/signs.gd"
## SIT and MAP: everything around the jet, heading up, on black or over the chart.
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const HERE := Vector2(256, 384)
const REACH := 272.0 # Pixels to the selected range.
const BEAM := .30 # Half the width of the radar's long beam, and of its search nearby.
const NEAR_BEAM := .56
const STEP := .37 # Where one becomes the other, in shares of the range.


static func show(on: Control, pen: Stroke, see: Picture, chart: bool) -> void:
	if chart:
		on.draw_rect(Rect2(0, 0, SIZE, SIZE), Color(0, .01, .03, .22))
	_arcs(on, pen, see)
	_places(on, pen, see)
	_route(on, pen, see)
	if see.nav.radar:
		_beam(on, pen)
		for contact in see.contacts:
			_track(on, pen, see, contact)
	else:
		plaque(on, Vector2(256, 190), "SENSORS STBY", 24, YELLOW)
	own(on, pen, HERE, 17)
	_words(on, pen, see)


static func _arcs(on: Control, pen: Stroke, see: Picture) -> void:
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		pen.line(HERE + way * REACH, HERE + way * (REACH - (14 if i % 3 == 0 else 8)))
	for part in [1.0, .5]:
		pen.arc(HERE, REACH * part, 0, TAU, 90)
	pen.flush(on, BLUE, 1, 2.6)
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12 - see.heading)
		if way.y < .3:
			pen.text(HERE + way * (REACH - 30) + Vector2(0, 8), "NESW"[i / 3] if i % 3 == 0 else str(i * 3), 17, .5)
	pen.flush(on, BLUE.lightened(.15), 1, 2.8)
	for part in [1.0, .5]:
		var spot: Vector2 = HERE + Vector2.UP.rotated(.62) * REACH * part
		plaque(on, spot, str(see.nav.km * part).trim_suffix(".0"), 19)
	# The heading in its box, with a pointer to the arc.
	var top := HERE + Vector2(0, -REACH)
	pen.path([top + Vector2(-28, -32), top + Vector2(28, -32), top + Vector2(28, -10), top + Vector2(9, -10), top + Vector2(0, -1), top + Vector2(-9, -10), top + Vector2(-28, -10)], true)
	pen.flush(on, BLUE.lightened(.15), 1, 3)
	pen.text(top + Vector2(0, -13), "%03d" % degrees(see.heading), 17, .5)
	pen.flush(on, WHITE, 1, 3)


# What the radar looks at: far ahead in a narrow beam, wider nearby.
static func _beam(on: Control, pen: Stroke) -> void:
	var edge := PackedVector2Array([HERE + Vector2(0, -20)])
	for side in [-1, 1]:
		var line := PackedVector2Array([HERE + Vector2.UP.rotated(side * NEAR_BEAM) * REACH * STEP, HERE + Vector2.UP.rotated(side * BEAM) * REACH * STEP])
		if side > 0:
			for i in range(1, 13):
				edge.append(HERE + Vector2.UP.rotated(lerpf(-BEAM, BEAM, i / 12.0)) * REACH * .97)
			line.reverse()
		edge.append_array(line)
		if side < 0:
			edge.append(HERE + Vector2.UP.rotated(-BEAM) * REACH * .97)
	pen.path(edge, true)
	pen.flush(on, WHITE, 1, 2.6)


static func _places(on: Control, pen: Stroke, see: Picture) -> void:
	for strip in see.nav.runways():
		on.draw_line(project(strip[0], see, HERE, REACH), project(strip[1], see, HERE, REACH), WHITE, 4, true)
	var named := see.nav.places()
	var taken: Array[Rect2] = [Rect2(180, 60, 152, 60)]
	for title: String in named:
		var at := project(named[title], see, HERE, REACH)
		if not Rect2(16, 70, 480, 390).has_point(at):
			continue
		pen.arc(at, 6, 0, TAU, 14)
		pen.flush(on, FILL, 1, 2.6)
		var words := Rect2(at + Vector2(8, -26), Vector2(Stroke.width(title, 14) + 12, 24))
		if words.end.x > 506 or taken.any(func(other: Rect2) -> bool: return other.intersects(words)):
			continue
		taken.append(words)
		plaque(on, words.get_center(), title, 14, Color(WHITE, .85))


static func _route(on: Control, pen: Stroke, see: Picture) -> void:
	var last := HERE
	for i in see.nav.route.size():
		var at := project(see.nav.route[i], see, HERE, REACH)
		var way := (at - last).normalized()
		pen.line(last + way * (22 if i == 0 else 10), at - way * 10)
		pen.path([at + Vector2(0, -11), at + Vector2(10, 7), at + Vector2(-10, 7)], true)
		pen.text(at + Vector2(14, 6), str(i + 1), 17)
		last = at
	pen.flush(on, VIOLET, 1, 3)


static func _track(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact) -> void:
	var at := project(Vector2(contact.place.x, contact.place.z), see, HERE, REACH)
	var turn := contact.course - see.heading
	var way := Vector2.UP.rotated(turn)
	if at.distance_to(HERE) > REACH * 1.04:
		if contact.kind == Picture.HOSTILE:
			var rim := HERE + (at - HERE).normalized() * REACH * 1.02
			aircraft(on, rim.clamp(Vector2(20, 76), Vector2(492, 450)), (at - HERE).angle() + PI / 2, 12, RED)
		return
	match contact.kind:
		Picture.MISSILE:
			if flash(see, .3):
				pen.line(at, HERE)
				pen.flush(on, Color(RED, .6), 1, 2.6)
				aircraft(on, at, turn, 13, RED)
		Picture.TRAFFIC:
			pen.path(outline(DART, at, turn, 8), true)
			pen.flush(on, GREEN, 1, 2.2)
		Picture.SURFACE:
			pen.box(Rect2(at - Vector2.ONE * 8, Vector2.ONE * 16))
			pen.line(at - Vector2(8, 8), at + Vector2(8, 8))
			pen.flush(on, RED if contact.locked else YELLOW, 1, 3)
		Picture.ALLY:
			pen.arc(at, 10, 0, TAU, 20)
			pen.line(at + way * 10, at + way * 34)
			pen.text(at + Vector2(0, 6), str(2 + _rank(see, contact)), 12, .5)
			pen.flush(on, FILL, 1, 2.8)
		_:
			if contact.hunting:
				var reach := THREAT * REACH / (see.nav.km * 1000.0)
				on.draw_circle(at, reach, Color(RED, .14), true, -1, true)
				pen.arc(at, reach, 0, TAU, 40)
			var shape := outline(DART, at, turn, 15)
			on.draw_colored_polygon(shape, Color(RED, .55))
			pen.path(shape, true)
			pen.line(at + way * 16, at + way * 36)
			pen.flush(on, RED, 1, 2.8)
	if contact.locked:
		pen.arc(at, 23, 0, TAU, 28)
		pen.text(at + Vector2(28, -3), contact.label.get_slice(" ", 0), 15)
		pen.text(at + Vector2(28, 17), range_text(contact.distance), 15)
		pen.flush(on, WHITE, 1, 2.8)


# Wingmen are numbered from two.
static func _rank(see: Picture, contact: Picture.Contact) -> int:
	return see.contacts.filter(func(other: Picture.Contact) -> bool: return other.kind == Picture.ALLY).find(contact)


static func _words(on: Control, pen: Stroke, see: Picture) -> void:
	# Where the jet is, seen from the middle of the city, and the way to the next point.
	var own_place := Vector2(see.position.x, see.position.z)
	pen.text(Vector2(14, 84), "%03d/%s BE1" % [degrees(atan2(own_place.x, -own_place.y)), range_text(own_place.length())], 17)
	pen.flush(on, VIOLET, 1, 2.8)
	if see.nav.guidance and not see.nav.route.is_empty():
		var lines := Rose.steering(see, see.nav.route[0])
		pen.text(Vector2(14, 108), lines[0], 17)
		pen.text(Vector2(14, 132), lines[1], 17)
		pen.flush(on, WHITE, 1, 2.8)
