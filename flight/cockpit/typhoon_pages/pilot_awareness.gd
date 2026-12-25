extends "res://flight/cockpit/typhoon_pages/signs.gd"
## PA: everything around the jet, heading up. MAP lays it on the chart, TAC on rings over black.
const HERE := Vector2(256, 292)
const RIM := 176.0 # Pixels to the selected range.


static func show(on: Control, pen: Stroke, see: Picture, chart: bool) -> void:
	if chart:
		on.draw_rect(Rect2(0, 0, SIZE, SIZE), Color(0, .01, .03, .16))
	_compass(on, pen, see, chart)
	_places(on, pen, see, chart)
	_route(on, pen, see)
	if see.nav.radar:
		for contact in see.contacts:
			_track(on, pen, see, contact)
	else:
		plaque(on, Vector2(256, 214), "SENSORS STBY", 22, AMBER)
	own(on, pen, HERE)
	_words(on, pen, see, chart)


static func _compass(on: Control, pen: Stroke, see: Picture, chart: bool) -> void:
	var ink := WHITE if chart else BLUE
	if not chart:
		for part in [.33, .67]:
			pen.arc(HERE, RIM * part, 0, TAU, 72)
	pen.arc(HERE, RIM, 0, TAU, 96)
	for i in 72:
		var way := Vector2.UP.rotated(i * TAU / 72 - see.heading)
		pen.line(HERE + way * RIM, HERE + way * (RIM - (13 if i % 6 == 0 else 7)))
	pen.flush(on, ink, 1, 2.8)
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12 - see.heading)
		var at := HERE + way * (RIM - 28)
		pen.text(at + Vector2(0, 8), "NESW"[i / 3] if i % 3 == 0 else "%02d" % (i * 3), 18 if i % 3 == 0 else 15, .5)
	pen.flush(on, WHITE, 1, 3)
	# Where the jet really goes, and where its nose points.
	var track := Vector2.UP.rotated(atan2(see.path.x, -see.path.z)) * RIM
	pen.line(HERE + Vector2(0, -18), HERE + track)
	pen.flush(on, WHITE, 1, 2.6)
	var top := HERE + Vector2(0, -RIM)
	pen.path([top + Vector2(-10, -20), top + Vector2(0, -3), top + Vector2(10, -20)], true)
	pen.flush(on, WHITE, 1, 3)


static func _places(on: Control, pen: Stroke, see: Picture, chart: bool) -> void:
	for strip in see.nav.runways():
		on.draw_line(project(strip[0], see, HERE, RIM), project(strip[1], see, HERE, RIM), WHITE, 4, true)
	var named := see.nav.places()
	var taken: Array[Rect2] = [Rect2(150, 0, 212, 112)]
	for title: String in named:
		var at := project(named[title], see, HERE, RIM)
		if not Rect2(16, 70, 480, 380).has_point(at):
			continue
		pen.arc(at, 6, 0, TAU, 14)
		pen.flush(on, AQUA, 1, 2.8)
		var words := Rect2(at + Vector2(8, -26), Vector2(Stroke.width(title, 14) + 12, 24))
		if words.end.x > 506 or taken.any(func(other: Rect2) -> bool: return other.intersects(words)):
			continue
		taken.append(words)
		plaque(on, words.get_center(), title, 14, WHITE if chart else AQUA)


static func _route(on: Control, pen: Stroke, see: Picture) -> void:
	var last := HERE + Vector2(0, -17)
	for i in see.nav.route.size():
		var at := project(see.nav.route[i], see, HERE, RIM)
		pen.line(last, at)
		pen.path([at + Vector2(0, -9), at + Vector2(9, 0), at + Vector2(0, 9), at + Vector2(-9, 0)], true)
		pen.text(at + Vector2(14, 6), "%02d" % (i + 1), 15)
		last = at
	pen.flush(on, LIME, 1, 3.4)


static func _track(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact) -> void:
	var at := project(Vector2(contact.place.x, contact.place.z), see, HERE, RIM)
	var turn := contact.course - see.heading
	var way := Vector2.UP.rotated(turn)
	if at.distance_to(HERE) > RIM * 1.3:
		if contact.kind == Picture.HOSTILE:
			var rim := HERE + (at - HERE).normalized() * RIM * 1.1
			aircraft(on, rim.clamp(Vector2(20, 60), Vector2(492, 480)), (at - HERE).angle() + PI / 2, 12, ALARM)
		return
	match contact.kind:
		Picture.MISSILE:
			if flash(see, .3):
				pen.line(at, HERE)
				pen.flush(on, Color(ALARM, .6), 1, 2.6)
				aircraft(on, at, turn, 13, ALARM)
		Picture.TRAFFIC:
			pen.arc(at, 6, 0, TAU, 14)
			pen.line(at + way * 6, at + way * 16)
			pen.flush(on, WHITE, 1, 2.4)
		Picture.SURFACE:
			pen.box(Rect2(at - Vector2.ONE * 8, Vector2.ONE * 16))
			pen.flush(on, ALARM if contact.locked else AMBER, 1, 3)
		Picture.ALLY:
			on.draw_circle(at, 10, Color(LIME, .35), true, -1, true)
			pen.arc(at, 10, 0, TAU, 20)
			pen.line(at + way * 10, at + way * 32)
			pen.flush(on, LIME, 1, 3)
		_:
			if contact.hunting:
				var reach := THREAT * RIM / (see.nav.km * 1000.0)
				on.draw_circle(at, reach, Color(ALARM, .16), true, -1, true)
				pen.arc(at, reach, 0, TAU, 40)
			var shape := outline(DART, at, turn, 15)
			on.draw_colored_polygon(shape, Color(ALARM, .7))
			pen.path(shape, true)
			pen.line(at + way * 16, at + way * 36)
			pen.flush(on, ALARM, 1, 3)
	if contact.locked:
		pen.box(Rect2(at - Vector2.ONE * 22, Vector2.ONE * 44))
		pen.text(at + Vector2(28, -3), contact.label.get_slice(" ", 0), 15)
		pen.text(at + Vector2(28, 17), range_text(contact.distance), 15)
		pen.flush(on, WHITE, 1, 2.8)


static func _words(on: Control, pen: Stroke, see: Picture, chart: bool) -> void:
	plaque(on, Vector2(64, 24), "%04d KT" % see.panel.speed_kt, 17)
	plaque(on, Vector2(64, 52), "%04d GS" % ground_speed(see), 17)
	plaque(on, Vector2(256, 24), "%03d'" % degrees(see.heading), 19, WHITE, true)
	plaque(on, Vector2(438, 24), "%05d FT" % see.panel.altitude_ft, 17)
	if see.nav.guidance and not see.nav.route.is_empty():
		var lines := Rose.steering(see, see.nav.route[0])
		plaque(on, Vector2(206, 62), "BRG " + lines[0].get_slice("/", 0), 14, WHITE, true)
		plaque(on, Vector2(306, 62), "RNG " + lines[0].get_slice("/", 1), 14, WHITE, true)
		plaque(on, Vector2(438, 52), "WPT %s" % see.nav.guidance.get_slice(" ", 0), 17)
		plaque(on, Vector2(438, 80), lines[1], 17)
	var stocked := see.flares >= 0
	for item in [["C", see.chaff if stocked else 212, 450], ["F", see.flares if stocked else 172, 478]]:
		plaque(on, Vector2(48, item[2]), "%s %d" % [item[0], item[1]], 16, AMBER if item[1] < 4 else WHITE)
	plaque(on, Vector2(456, 450), "TRK %03d'" % degrees(see.heading + atan2(see.path.x, -see.path.z)), 14)
	plaque(on, Vector2(446, 478), "%02d:%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60, int(see.hour * 3600) % 60], 16)
	if not chart:
		pen.text(HERE + Vector2(0, RIM * .67 - 7), str(snappedf(see.nav.km * .67, .1)).trim_suffix(".0"), 15, .5)
		pen.flush(on, WHITE, 1, 2.8)
