extends "res://flight/cockpit/viper_pages/radar.gd"
## RDR ATTK: the whole glass is the radar's view, bearing across and range up. The horizon
## and the flight path stay in the middle, so the pilot can fly on this page.
const AREA := Rect2(64, 74, 384, 372)


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var reach := see.nav.km * 1000.0
	if not see.nav.radar:
		pen.text(Vector2(256, 236), "RADAR", 38, .5)
		pen.text(Vector2(256, 284), "STBY", 32, .5)
		pen.flush(on, AMBER, 1, 3.4)
		return
	_frame(on, pen, see)
	_attitude(on, pen, see)
	for contact in see.contacts:
		var at := plot(contact.bearing, contact.distance, reach, AREA)
		if at == Vector2.INF:
			continue
		_brick(on, pen, see, contact, at)
	_figures(on, pen, see)
	_launch(on, pen, see, reach)


static func _frame(on: Control, pen: Stroke, see: Picture) -> void:
	on.draw_rect(AREA, Color("03110a"))
	pen.box(AREA)
	pen.flush(on, GREEN, 1, 2.4)
	for i in range(1, 4):
		var y := AREA.position.y + AREA.size.y * i / 4
		var x := AREA.position.x + AREA.size.x * i / 4
		pen.line(Vector2(AREA.end.x, y), Vector2(AREA.end.x - 14, y))
		pen.line(Vector2(AREA.position.x, y), Vector2(AREA.position.x + 14, y))
		pen.line(Vector2(x, AREA.end.y), Vector2(x, AREA.end.y - 14))
		pen.line(Vector2(x, AREA.position.y), Vector2(x, AREA.position.y + 14))
	pen.flush(on, GREEN, 1, 2.4)
	# One bright line follows the beam.
	var x := AREA.position.x + 3 + (AREA.size.x - 6) * pingpong(see.now / PERIOD, 1)
	on.draw_line(Vector2(x, AREA.position.y + 2), Vector2(x, AREA.end.y - 2), Color(GREEN, .55), 3)


static func _attitude(on: Control, pen: Stroke, see: Picture) -> void:
	var middle := AREA.get_center()
	var horizon := middle + Vector2(0, clampf(see.panel.pitch * 190, -140, 140))
	for side in [-1, 1]:
		var way := Vector2(side, 0).rotated(see.panel.bank)
		pen.line(horizon + way * 34, horizon + way * 132)
		pen.line(horizon + way * 132, horizon + way * 132 + way.orthogonal() * -side * 10)
	pen.arc(middle, 9, 0, TAU, 18)
	for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP]:
		pen.line(middle + way * 9, middle + way * 22)
	pen.flush(on, Color(GREEN, .75), 1, 2.6)


static func _brick(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact, at: Vector2) -> void:
	var color := tint(contact)
	if contact.kind == Picture.MISSILE:
		on.draw_circle(at, 7 + 3 * sin(see.now * 18), RED, true, -1, true)
		return
	var way := Vector2.UP.rotated(contact.course - see.heading)
	if contact.locked:
		# The target of the weapons is a star, with its height beside it.
		for i in 4:
			var ray := Vector2.from_angle(i * PI / 4) * 14
			pen.line(at - ray, at + ray)
		pen.line(at, at + way * 40)
		pen.text(at + Vector2(-22, 8), "%.1f" % (contact.speed / 330) if contact.speed > 0 else "", 19, 1)
		pen.text(at + Vector2(22, 8), str(roundi(contact.place.y * .00328084)), 19)
		pen.flush(on, RED, 1, 3.4)
	elif contact.kind == Picture.TRAFFIC:
		on.draw_rect(Rect2(at - Vector2(6, 4), Vector2(12, 8)), color)
	else:
		on.draw_rect(Rect2(at - Vector2(11, 7), Vector2(22, 14)), color)
		pen.line(at, at + way * 26)
		pen.flush(on, color, 1, 3)


static func _figures(on: Control, pen: Stroke, see: Picture) -> void:
	pen.text(Vector2(504, 92), str(see.nav.km), 26, 1)
	pen.text(Vector2(504, 268), str(see.nav.km / 2.0 if see.nav.km % 2 else see.nav.km / 2), 18, 1)
	pen.text(Vector2(64, 60), "TWS" if see.target else "RWS", 24)
	pen.text(Vector2(256, 60), "%03d" % degrees(see.heading), 24, .5)
	pen.flush(on, GREEN, 1, 3.2)
	pen.text(Vector2(74, 466), "%d" % see.panel.speed_kt, 21)
	pen.text(Vector2(438, 466), "%d" % see.panel.altitude_ft, 21, 1)
	pen.flush(on, WHITE, 1, 3)
	if see.target:
		pen.text(Vector2(256, 30), see.target.label, 24, .5)
		pen.text(Vector2(448, 60), "%+d" % see.closure(see.target), 22, 1)
		pen.flush(on, RED, 1, 3.3)
	if see.weapon:
		pen.text(Vector2(256, 466), see.weapon, 21, .5)
		pen.flush(on, AMBER, 1, 3)


# Greatest range of the missile beside the scale, and the target that slides along it.
static func _launch(on: Control, pen: Stroke, see: Picture, reach: float) -> void:
	if see.reach > 0:
		var top := AREA.end.y - minf(see.reach / reach, 1) * AREA.size.y
		pen.line(Vector2(AREA.end.x - 34, top), Vector2(AREA.end.x, top))
		pen.line(Vector2(AREA.end.x - 34, AREA.end.y - 30), Vector2(AREA.end.x, AREA.end.y - 30))
		pen.line(Vector2(AREA.end.x - 17, top), Vector2(AREA.end.x - 17, AREA.end.y - 30))
		pen.flush(on, AMBER, 1, 3)
		if see.target:
			var y := AREA.end.y - minf(see.target.distance / reach, 1) * AREA.size.y
			var color := RED if see.target.distance <= see.reach else AMBER
			on.draw_colored_polygon([Vector2(AREA.end.x + 2, y), Vector2(AREA.end.x + 24, y - 12), Vector2(AREA.end.x + 24, y + 12)], color)
			pen.text(Vector2(504, y + 34), range_text(see.target.distance), 20, 1)
			pen.flush(on, color, 1, 3)
	var seconds := see.impact()
	if seconds >= 0:
		tab(on, Vector2(256, AREA.position.y + 28), "IMPACT %02d" % ceili(seconds), 24, RED)
	elif see.shoot and fposmod(see.now, .4) < .26:
		tab(on, Vector2(256, AREA.end.y - 34), "SHOOT", 30, RED)
