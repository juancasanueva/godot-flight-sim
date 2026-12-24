extends "res://flight/cockpit/raptor_pages/signs.gd"
## ATK: bearing across and range upward, with the reach of the selected missile at the right.
const Radar := preload("res://flight/cockpit/viper_pages/radar.gd")
const AREA := Rect2(56, 82, 376, 352)
const CIRCLE := 78.0


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	if not see.nav.radar:
		plaque(on, Vector2(256, 240), "SENSORS STBY", 28, YELLOW)
		return
	var reach := see.nav.km * 1000.0
	_grid(on, pen, see)
	for contact in see.contacts:
		var at := Radar.plot(contact.bearing, contact.distance, reach, AREA)
		if at != Vector2.INF and contact.kind != Picture.TRAFFIC:
			_mark(on, pen, see, contact, at)
	_shot(on, pen, see, reach)
	_words(on, pen, see)


static func _grid(on: Control, pen: Stroke, see: Picture) -> void:
	for i in range(1, 4):
		var at := AREA.position + AREA.size * i / 4
		pen.line(Vector2(at.x, AREA.position.y), Vector2(at.x, AREA.end.y))
		pen.line(Vector2(AREA.position.x, at.y), Vector2(AREA.end.x, at.y))
	pen.box(AREA)
	pen.flush(on, Color(GREEN, .55), 1, 2)
	# The horizon, broken in the middle.
	var middle := AREA.get_center() + Vector2(0, clampf(see.panel.pitch * 180, -130, 130))
	for side in [-1, 1]:
		var way := Vector2(side, 0).rotated(see.panel.bank)
		pen.line(middle + way * 36, middle + way * 116)
		pen.line(middle + way * 116, middle + way * 116 + way.orthogonal() * -side * 10)
	pen.flush(on, FILL, 1, 2.8)
	for i in 5:
		pen.text(Vector2(AREA.position.x - 7, AREA.end.y - AREA.size.y * i / 4 + 7), str(see.nav.km * i / 4.0).trim_suffix(".0"), 14, 1)
	for i in 3:
		pen.text(Vector2(AREA.position.x + AREA.size.x * i / 2, AREA.end.y + 21), ["60L", "0", "60R"][i], 14, .5)
	pen.flush(on, GREEN, 1, 2.6)


static func _mark(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact, at: Vector2) -> void:
	var turn := contact.course - see.heading
	var color := RED if contact.kind in [Picture.HOSTILE, Picture.MISSILE] else (YELLOW if contact.kind == Picture.SURFACE else FILL)
	if contact.kind == Picture.MISSILE:
		if flash(see, .3):
			on.draw_circle(at, 9, RED, true, -1, true)
		return
	var shape := outline(DART, at, turn, 15)
	if contact.locked:
		on.draw_colored_polygon(shape, color)
	pen.path(shape, true)
	pen.line(at + Vector2.UP.rotated(turn) * 16, at + Vector2.UP.rotated(turn) * 36)
	pen.text(at + Vector2(0, 32), "%d" % roundi(contact.place.y * .00328084), 14, .5)
	pen.flush(on, color, 1, 2.8)
	if contact.locked:
		pen.arc(at, 24, 0, TAU, 28)
		pen.flush(on, WHITE, 1, 3)


# The circle to hold the dot in, and a bar with the missile's reach and the target's place on it.
static func _shot(on: Control, pen: Stroke, see: Picture, reach: float) -> void:
	if see.reach <= 0:
		return
	var x := AREA.end.x + 22
	var place := func(metres: float) -> float: return AREA.end.y - minf(metres / reach, 1) * AREA.size.y
	var top: float = place.call(see.reach)
	on.draw_rect(Rect2(x - 5, top, 10, AREA.end.y - top), Color(GREEN, .25))
	pen.line(Vector2(x - 10, top), Vector2(x + 10, top))
	pen.line(Vector2(x, top), Vector2(x, AREA.end.y))
	pen.flush(on, YELLOW if see.target and see.target.distance > see.reach else GREEN, 1, 3.2)
	pen.box(Rect2(x - 7, place.call(see.reach * .62), 14, AREA.end.y - place.call(see.reach * .62)))
	pen.flush(on, WHITE, 1, 2.4)
	if not see.target:
		return
	var at: float = place.call(see.target.distance)
	pen.path([Vector2(x + 24, at - 9), Vector2(x + 9, at), Vector2(x + 24, at + 9)])
	pen.flush(on, WHITE, 1, 3.4)
	var middle := AREA.get_center()
	var line := (see.frame.transposed() * (see.target.place - see.position)).normalized()
	var off := Vector2(atan2(line.x, -line.z), -asin(clampf(line.y, -1, 1))) / deg_to_rad(22)
	pen.arc(middle, CIRCLE, 0, TAU, 60)
	pen.flush(on, GREEN, 1, 5 if see.shoot else 2.6)
	on.draw_circle(middle + off.limit_length(1.6) * CIRCLE, 6, WHITE, true, -1, true)


static func _words(on: Control, pen: Stroke, see: Picture) -> void:
	pen.text(Vector2(AREA.position.x, 70), "GS %d  M %.2f" % [roundi(see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384), see.systems.mach], 17)
	pen.flush(on, GREEN, 1, 2.8)
	if see.weapon:
		var left := ""
		for item in see.weapons:
			if item.selected and item.count >= 0:
				left = " %d" % item.count
		pen.text(Vector2(AREA.end.x, 70), see.weapon + left, 17, 1)
		pen.flush(on, WHITE, 1, 3)
	if see.target:
		var target := see.target
		pen.text(Vector2(AREA.position.x + 8, 108), target.label.get_slice(" ", 0), 19)
		pen.text(Vector2(AREA.position.x + 8, 132), "%03d/%s" % [degrees(target.bearing + see.heading), range_text(target.distance)], 19)
		pen.text(Vector2(AREA.end.x - 8, 108), "VC %d" % see.closure(target), 19, 1)
		pen.flush(on, RED, 1, 3.1)
	var seconds := see.impact()
	if seconds >= 0:
		plaque(on, Vector2(AREA.get_center().x, 398), "IMPACT %02d" % ceili(seconds), 24, RED, true)
	elif see.shoot and flash(see):
		plaque(on, Vector2(AREA.get_center().x, 398), "SHOOT", 30, GREEN, true)
