extends "res://flight/cockpit/typhoon_pages/signs.gd"
## ATCK: bearing across and range upward on a blue net, with the target's figures at the foot.
const Radar := preload("res://flight/cockpit/viper_pages/radar.gd")
const AREA := Rect2(48, 66, 400, 366)
const EDGE := 42.0 # The figures of the scale end here,
const SMALL := 13.0 # and are this tall.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	pen.text(Vector2(16, 34), "%d KT" % see.panel.speed_kt, 19)
	pen.text(Vector2(256, 34), "%03d'" % degrees(see.heading), 19, .5)
	pen.text(Vector2(498, 34), "%d FT" % see.panel.altitude_ft, 19, 1)
	pen.flush(on, WHITE, 1, 3)
	_net(on, pen, see)
	if not see.nav.radar:
		plaque(on, AREA.get_center(), "RADAR STBY", 28, AMBER, true)
		return
	var reach := see.nav.km * 1000.0
	for contact in see.contacts:
		var at := Radar.plot(contact.bearing, contact.distance, reach, AREA)
		if at != Vector2.INF:
			_mark(on, pen, see, contact, at)
	_reach(on, pen, see, reach)
	_target(on, pen, see)


## Kilometres beside the four lines. Figures too long for the edge of the glass are left out.
static func scale_marks(km: int) -> Array[String]:
	var marks: Array[String] = []
	for i in range(1, 5):
		var words := str(km * i / 4.0).trim_suffix(".0")
		marks.append(words if words.length() < 4 else "")
	return marks


# The net leans with the bank of the jet, a little.
static func _net(on: Control, pen: Stroke, see: Picture) -> void:
	var lean := clampf(see.panel.bank, -1, 1) * 30 - 8
	for i in 6:
		var x := AREA.position.x + AREA.size.x * i / 5
		pen.line(Vector2(x - lean, AREA.position.y), Vector2(x + lean, AREA.end.y))
	for i in 5:
		var y := AREA.position.y + AREA.size.y * i / 4
		var off := lerpf(-lean, lean, i / 4.0)
		pen.line(Vector2(AREA.position.x + off, y), Vector2(AREA.end.x + off, y))
	pen.flush(on, BLUE, 1, 2.8)
	var marks := scale_marks(see.nav.km)
	for i in 4:
		pen.text(Vector2(EDGE, AREA.end.y - AREA.size.y * (i + 1) / 4 + 6), marks[i], SMALL, 1)
	pen.flush(on, WHITE, 1, 2.8)
	# The horizon, and the scan of the radar on it.
	var middle := AREA.get_center() + Vector2(0, clampf(see.panel.pitch * 200, -140, 140))
	for side in [-1, 1]:
		var way := Vector2(side, 0).rotated(see.panel.bank)
		pen.line(middle + way * 34, middle + way * 108)
		pen.line(middle + way * 108, middle + way * 108 + way.orthogonal() * -side * 11)
	pen.flush(on, LIME, 1, 3)
	if see.nav.radar:
		var x := AREA.get_center().x + sin(see.now * 1.9) * AREA.size.x * .48
		pen.path([Vector2(x - 7, AREA.end.y + 12), Vector2(x, AREA.end.y + 1), Vector2(x + 7, AREA.end.y + 12)])
		pen.flush(on, LIME, 1, 3)


static func _mark(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact, at: Vector2) -> void:
	var turn := contact.course - see.heading
	var way := Vector2.UP.rotated(turn)
	match contact.kind:
		Picture.MISSILE:
			if flash(see, .3):
				on.draw_circle(at, 10, ALARM, true, -1, true)
			return
		Picture.TRAFFIC:
			pen.arc(at, 6, 0, TAU, 14)
			pen.flush(on, WHITE, 1, 2.4)
			return
		Picture.ALLY:
			pen.arc(at, 10, 0, TAU, 20)
			pen.line(at + way * 10, at + way * 30)
			pen.flush(on, LIME, 1, 3)
			return
		Picture.SURFACE:
			pen.box(Rect2(at - Vector2.ONE * 9, Vector2.ONE * 18))
			pen.flush(on, AMBER, 1, 3)
		_:
			# A red house with its height inside, and a stem along its course.
			var shape := PackedVector2Array()
			for corner in [Vector2(0, -15), Vector2(12, -3), Vector2(12, 12), Vector2(-12, 12), Vector2(-12, -3)]:
				shape.append(at + corner.rotated(turn))
			on.draw_colored_polygon(shape, ALARM if contact.locked or contact.hunting else Color(ALARM, .45))
			pen.path(shape, true)
			pen.line(at + way * 15, at + way * 38)
			pen.flush(on, WHITE, 1, 2.6)
			pen.text(at + Vector2(0, 32), str(roundi(contact.place.y * .00328084)), 14, .5)
			pen.flush(on, WHITE, 1, 2.6)
	if contact.locked:
		pen.box(Rect2(at - Vector2.ONE * 23, Vector2.ONE * 46))
		pen.flush(on, WHITE, 1, 3)


# How far the selected missile goes, beside the net.
static func _reach(on: Control, pen: Stroke, see: Picture, reach: float) -> void:
	if see.reach <= 0:
		return
	var x := AREA.end.x + 30
	var place := func(metres: float) -> float: return AREA.end.y - minf(metres / reach, 1) * AREA.size.y
	var far: float = place.call(see.reach)
	var sure: float = place.call(see.reach * .62)
	pen.line(Vector2(x, AREA.end.y), Vector2(x, far))
	pen.line(Vector2(x - 9, far), Vector2(x + 9, far))
	pen.line(Vector2(x - 9, sure), Vector2(x + 9, sure))
	pen.flush(on, LIME, 1, 3)
	if see.target:
		var at: float = place.call(see.target.distance)
		pen.path([Vector2(x + 20, at - 9), Vector2(x + 5, at), Vector2(x + 20, at + 9)], true)
		pen.flush(on, WHITE, 1, 3)


static func _target(on: Control, pen: Stroke, see: Picture) -> void:
	var seconds := see.impact()
	if seconds >= 0:
		plaque(on, Vector2(248, 98), "TTI %02d" % ceili(seconds), 24, ALARM, true)
	elif see.shoot and flash(see):
		plaque(on, Vector2(248, 98), "SHOOT", 28, LIME, true)
	if not see.target:
		pen.text(Vector2(16, 488), "NO TARGET", 18)
		pen.flush(on, Color(WHITE, .7), 1, 2.8)
	else:
		var target := see.target
		pen.text(Vector2(16, 474), target.label.get_slice(" ", 0), 19)
		pen.text(Vector2(176, 474), "%d KT" % roundi(target.speed * 1.94384), 19)
		pen.text(Vector2(300, 474), "%03d'" % degrees(target.course), 19)
		pen.text(Vector2(498, 474), range_text(target.distance) + " KM", 19, 1)
		pen.text(Vector2(16, 500), "VC %d" % see.closure(target), 17)
		pen.text(Vector2(498, 500), "%d FT" % roundi(target.place.y * 3.28084), 17, 1)
		pen.flush(on, WHITE, 1, 3)
	for item in see.weapons:
		if item.selected:
			pen.text(Vector2(256, 500), short_name(item.code) + (" %d" % item.count if item.count >= 0 else ""), 17, .5)
			pen.flush(on, LIME, 1, 3)
