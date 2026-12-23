extends "res://flight/cockpit/viper_pages/look.gd"
## ADI: a ball hatched blue above the horizon and yellow below it, as on the large display.
const MIDDLE := Vector2(256, 252)
const RADIUS := 156.0
const DEGREE := 5.2 # Pixels of the ball.
const HATCH := 7.4 # Pixels between its lines.
const SKY := Color("2f8df5")
const EARTH := Color("d9d92c")


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	on.draw_set_transform(MIDDLE, see.panel.bank)
	var level := rad_to_deg(see.panel.pitch) * DEGREE
	var cut := asin(clampf(level / RADIUS, -.999, .999))
	for half in 2:
		var part := PackedVector2Array()
		for i in 41:
			part.append(Vector2.from_angle(lerpf(cut, PI - cut, i / 40.0) if half else lerpf(cut, -PI - cut, i / 40.0)) * RADIUS)
		on.draw_colored_polygon(part, Color(EARTH, .22) if half else Color(SKY, .24))
	# The hatching belongs to the ball and turns with it.
	for half in 2:
		var y := level + HATCH if half else level - HATCH
		while absf(y) < RADIUS or (half and y < 0) or (not half and y > 0):
			var wide := sqrt(maxf(0, RADIUS * RADIUS - y * y))
			if wide > 0:
				pen.line(Vector2(-wide, y), Vector2(wide, y))
			y += HATCH if half else -HATCH
		pen.flush(on, EARTH if half else SKY, 1, 3)
	if absf(level) < RADIUS:
		var wide := sqrt(RADIUS * RADIUS - level * level)
		pen.line(Vector2(-wide - 18, level), Vector2(wide + 18, level))
	var tall := RADIUS * .82
	pen.line(Vector2(0, maxf(-tall, level - 90 * DEGREE)), Vector2(0, minf(tall, level + 90 * DEGREE)))
	for i in range(-18, 19):
		var y := level - i * 5 * DEGREE
		if i == 0 or absf(y) > tall:
			continue
		var half := 7 if i % 2 else 0
		pen.line(Vector2(-half, y), Vector2(half, y))
		if i % 2 == 0:
			# The line runs between the two digits.
			var digits := "%02d" % absi(i * 5)
			on.draw_rect(Rect2(-28, y - 11, 56, 22), Color(BACK, .55))
			pen.text(Vector2(-16, y + 9), digits[0], 18, .5)
			pen.text(Vector2(16, y + 9), digits[1], 18, .5)
	pen.flush(on, WHITE, 1, 2.8)
	on.draw_set_transform(MIDDLE)
	pen.arc(Vector2.ZERO, RADIUS, 0, TAU, 72)
	for at in [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]:
		var way := Vector2.DOWN.rotated(deg_to_rad(at))
		pen.line(way * RADIUS, way * (RADIUS + (17 if at % 30 == 0 else 10)))
	var low := Vector2.DOWN.rotated(see.panel.bank)
	pen.path([low * (RADIUS - 2), low * (RADIUS - 18) + low.orthogonal() * 8, low * (RADIUS - 18) - low.orthogonal() * 8], true)
	pen.flush(on, WHITE, 1, 3)
	var wings: PackedVector2Array = [Vector2(-84, 0), Vector2(-54, 0), Vector2(-27, 33), Vector2.ZERO, Vector2(27, 33), Vector2(54, 0), Vector2(84, 0)]
	on.draw_polyline(wings, BACK, 9, true)
	on.draw_polyline(wings, WHITE, 3.6, true)
	on.draw_set_transform(Vector2.ZERO)
	_heading(on, pen, see)
	for item in [[52, str(see.panel.speed_kt)], [388, str(see.panel.altitude_ft)]]:
		pen.box(Rect2(item[0], 78, 80, 28))
		pen.text(Vector2(item[0] + 73, 100), item[1], 18, 1)
	pen.text(Vector2(132, 126), "OC %.1f" % see.systems.units(), 15, 1)
	pen.text(Vector2(468, 126), "VV %d" % (roundi(see.panel.climb * 19.685) * 10), 15, 1)
	pen.text(Vector2(16, 186), "%.1f G" % see.systems.load, 16)
	pen.text(Vector2(16, 436), "EGI1", 16)
	pen.text(Vector2(498, 186), "R %d" % see.panel.clearance_ft, 16, 1)
	pen.flush(on, WHITE, 1, 2.7)
	# Slip and skid below the ball, and the turn above it.
	pen.path([Vector2(178, 452), Vector2(178, 444), Vector2(334, 444), Vector2(334, 452)])
	pen.box(Rect2(218, 462, 76, 13))
	pen.flush(on, WHITE, 1, 2.6)
	var skid := 256 + clampf(-see.slip * 60, -30, 30)
	on.draw_rect(Rect2(skid - 9, 465, 18, 7), WHITE)
	var turn := 256 + clampf(9.81 * tan(clampf(see.panel.bank, -1.3, 1.3)) / maxf(see.speed, 60) / deg_to_rad(3) * 36, -74, 74)
	pen.path([Vector2(turn, 444), Vector2(turn - 10, 460), Vector2(turn + 10, 460)], true)
	pen.flush(on, GREEN, 1, 2.8)
	if see.panel.sink_warning and fposmod(see.now, .5) < .34:
		tab(on, Vector2(256, 330), "PULL UP", 34, RED)


static func _heading(on: Control, pen: Stroke, see: Picture) -> void:
	const Y := 44.0
	const PIXELS := 10.0
	const HALF := 158.0
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 2) - 8
	for i in 18:
		var mark := (first + i) * 2
		var x := (mark - hdg) * PIXELS
		if absf(x) > HALF:
			continue
		pen.line(Vector2(256 + x, Y), Vector2(256 + x, Y - (10 if mark % 10 == 0 else 5)))
		if mark % 10 == 0:
			pen.text(Vector2(256 + x, Y - 15), "%02d" % (posmod(mark, 360) / 10), 17, .5)
	pen.line(Vector2(256 - HALF, Y), Vector2(256 + HALF, Y))
	pen.flush(on, WHITE, 1, 2.6)
	pen.path([Vector2(248, Y + 15), Vector2(256, Y + 4), Vector2(264, Y + 15)])
	pen.flush(on, GREEN, 1, 3)
	if see.nav.route.is_empty():
		return
	var line: Vector2 = see.nav.route[0] - Vector2(see.position.x, see.position.z)
	var at := 256 + clampf(rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI)) * PIXELS, -HALF, HALF)
	on.draw_rect(Rect2(at - 2.5, Y + 2, 5, 17), WHITE)
