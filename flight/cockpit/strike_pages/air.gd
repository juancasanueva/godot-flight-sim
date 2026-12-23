extends "res://flight/cockpit/viper_pages/radar.gd"
## A/A RDR: four by four squares of bearing and range, with the horizon in the middle.
const AREA := Rect2(66, 62, 374, 372)


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	if not see.nav.radar:
		pen.text(Vector2(256, 236), "RADAR", 38, .5)
		pen.text(Vector2(256, 284), "STBY", 32, .5)
		pen.flush(on, AMBER, 1, 3.4)
		return
	var reach := see.nav.km * 1000.0
	_squares(on, pen, see)
	for contact in see.contacts:
		var at := plot(contact.bearing, contact.distance, reach, AREA)
		if at != Vector2.INF:
			_mark(on, pen, see, contact, at)
	_figures(on, pen, see)
	_steer(on, pen, see, reach)


static func _squares(on: Control, pen: Stroke, see: Picture) -> void:
	pen.box(AREA)
	for i in range(1, 4):
		var at := AREA.position + AREA.size * i / 4
		pen.line(Vector2(at.x, AREA.position.y), Vector2(at.x, AREA.end.y))
		pen.line(Vector2(AREA.position.x, at.y), Vector2(AREA.end.x, at.y))
	pen.flush(on, Color(GREEN, .55), 1, 2)
	# The antenna: a caret that runs below the picture and one for its height at the left.
	var swing := AREA.position.x + AREA.size.x * pingpong(see.now / PERIOD, 1)
	pen.path([Vector2(swing - 9, AREA.end.y + 16), Vector2(swing, AREA.end.y + 3), Vector2(swing + 9, AREA.end.y + 16)])
	var bar := AREA.get_center().y + (int(see.now / PERIOD) % 4 - 1.5) * 22
	pen.path([Vector2(AREA.position.x - 16, bar - 8), Vector2(AREA.position.x - 3, bar), Vector2(AREA.position.x - 16, bar + 8)])
	on.draw_line(Vector2(swing, AREA.position.y), Vector2(swing, AREA.end.y), Color(GREEN, .22), 6)
	var middle := AREA.get_center() + Vector2(0, clampf(see.panel.pitch * 190, -140, 140))
	for side in [-1, 1]:
		var way := Vector2(side, 0).rotated(see.panel.bank)
		pen.line(middle + way * 40, middle + way * 122)
		pen.line(middle + way * 40, middle + way * 40 + way.orthogonal() * -side * 9)
		pen.line(middle + way * 122, middle + way * 122 + way.orthogonal() * -side * 9)
	pen.flush(on, GREEN, 1, 2.8)


static func _mark(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact, at: Vector2) -> void:
	var color := tint(contact)
	var way := Vector2.UP.rotated(contact.course - see.heading)
	if contact.kind == Picture.MISSILE:
		on.draw_circle(at, 7 + 3 * sin(see.now * 18), RED, true, -1, true)
	elif contact.locked:
		on.draw_rect(Rect2(at - Vector2(10, 7), Vector2(20, 14)), WHITE)
		pen.line(at, at + way * 42)
		pen.box(Rect2(at - Vector2(19, 16), Vector2(38, 32)))
		pen.flush(on, RED, 1, 3.2)
	elif contact.kind == Picture.TRAFFIC:
		on.draw_rect(Rect2(at - Vector2(5, 4), Vector2(10, 8)), color)
	else:
		on.draw_rect(Rect2(at - Vector2(10, 6), Vector2(20, 12)), color)
		pen.line(at, at + way * 24)
		if contact.kind == Picture.ALLY:
			pen.arc(at, 17, 0, TAU, 20)
		pen.flush(on, color, 1, 2.8)


static func _figures(on: Control, pen: Stroke, see: Picture) -> void:
	pen.text(Vector2(66, 28), "CHAN A1", 18)
	for row in [["EL", "6", 150], ["FS", "1", 236], ["MED", "", 322]]:
		pen.text(Vector2(8, row[2]), row[0], 16)
		pen.text(Vector2(8, row[2] + 22), row[1], 16)
	pen.text(Vector2(66, 470), "G %d" % roundi(see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384), 18)
	pen.text(Vector2(440, 470), "T %d" % see.panel.speed_kt, 18, 1)
	pen.flush(on, GREEN, 1, 2.8)
	if see.weapon:
		pen.text(Vector2(256, 470), see.weapon, 19, .5)
		pen.flush(on, AMBER, 1, 3)
	if see.target:
		var target := see.target
		pen.text(Vector2(66, 54), "%03d/%s" % [degrees(target.bearing + see.heading), range_text(target.distance)], 19)
		pen.text(Vector2(270, 54), "%s  %.1f" % [target.label.get_slice(" ", 0), target.place.y * .00328084], 19)
		pen.flush(on, RED, 1, 3)


# The steering circle, with the dot to bring into it, and the reach of the missile at the right.
static func _steer(on: Control, pen: Stroke, see: Picture, reach: float) -> void:
	if see.target and see.reach > 0:
		var middle := AREA.get_center()
		var close := clampf(1 - see.target.distance / see.reach, 0, 1)
		var size := lerpf(56, 128, close)
		for i in 12:
			pen.arc(middle, size, i * TAU / 12, (i + .6) * TAU / 12, 5)
		var line := (see.frame.transposed() * (see.target.place - see.position)).normalized()
		var off := Vector2(atan2(line.x, -line.z), -asin(clampf(line.y, -1, 1))) / deg_to_rad(22)
		pen.flush(on, GREEN, 1, 3)
		on.draw_circle(middle + off.limit_length(1.25) * 128, 6, WHITE, true, -1, true)
	if see.reach > 0:
		var top := AREA.end.y - minf(see.reach / reach, 1) * AREA.size.y
		var x := AREA.end.x + 10
		pen.path([Vector2(x + 12, top), Vector2(x, top), Vector2(x, AREA.end.y - 24), Vector2(x + 12, AREA.end.y - 24)])
		pen.flush(on, AMBER, 1, 3)
		if see.target:
			var y := AREA.end.y - minf(see.target.distance / reach, 1) * AREA.size.y
			pen.path([Vector2(x + 16, y - 9), Vector2(x + 3, y), Vector2(x + 16, y + 9)])
			pen.text(Vector2(x + 20, y + 7), "%d" % see.closure(see.target), 15)
			pen.flush(on, WHITE, 1, 2.8)
	var seconds := see.impact()
	if seconds >= 0:
		tab(on, Vector2(256, AREA.position.y + 26), "IMPACT %02d" % ceili(seconds), 24, RED)
	elif see.shoot and fposmod(see.now, .4) < .26:
		tab(on, Vector2(256, AREA.end.y - 32), "SHOOT", 30, RED)
