extends "res://flight/cockpit/typhoon_pages/signs.gd"
## HUD: what the head-up display shows, head down, around a ball of blue and red earth.
const MIDDLE := Vector2(256, 268)
const RADIUS := 142.0
const DEGREE := 5.6 # Pixels of the ball.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	on.draw_circle(MIDDLE, RADIUS, SKY, true, -1, true)
	on.draw_set_transform(MIDDLE, see.panel.bank)
	var level := rad_to_deg(see.panel.pitch) * DEGREE
	var cut := asin(clampf(level / RADIUS, -.999, .999))
	var ground := PackedVector2Array()
	for i in 49:
		ground.append(Vector2.from_angle(lerpf(cut, PI - cut, i / 48.0)) * RADIUS)
	on.draw_colored_polygon(ground, EARTH)
	pen.line(ground[0], ground[-1])
	for i in range(-18, 19):
		var y := level - i * 5 * DEGREE
		if i == 0 or absf(y) > RADIUS - 26:
			continue
		for side in [-1, 1]:
			pen.line(Vector2(side * 24, y), Vector2(side * 52, y))
			pen.line(Vector2(side * 52, y), Vector2(side * 52, y + signi(i) * 8))
			if i % 2 == 0:
				pen.text(Vector2(side * 66, y + 7), str(absi(i * 5)), 14, .5)
	pen.flush(on, WHITE, 1, 2.8)
	on.draw_set_transform(MIDDLE)
	pen.arc(Vector2.ZERO, RADIUS, 0, TAU, 80)
	for at in [-40, -30, -20, -10, 0, 10, 20, 30, 40]:
		var way := Vector2.DOWN.rotated(deg_to_rad(at))
		pen.line(way * RADIUS, way * (RADIUS + 11))
	var low := Vector2.DOWN.rotated(see.panel.bank)
	pen.path([low * (RADIUS - 2), low * (RADIUS - 16) + low.orthogonal() * 8, low * (RADIUS - 16) - low.orthogonal() * 8], true)
	pen.line(Vector2(-34, 0), Vector2(-9, 0))
	pen.line(Vector2(9, 0), Vector2(34, 0))
	pen.arc(Vector2.ZERO, 8, 0, TAU, 20)
	pen.flush(on, WHITE, 1, 3.4)
	on.draw_set_transform(Vector2.ZERO)
	_words(on, pen, see)
	if see.panel.sink_warning and flash(see):
		plaque(on, Vector2(256, 340), "PULL UP", 32, ALARM, true)


static func _words(on: Control, pen: Stroke, see: Picture) -> void:
	var hdg := rad_to_deg(see.heading)
	for i in range(-2, 3):
		var mark := (roundi(hdg / 10) + i) * 10
		var x := 256 + (mark - hdg) * 6
		if absf(x - 256) < 116:
			pen.line(Vector2(x, 72), Vector2(x, 80))
			pen.text(Vector2(x, 64), "%03d" % posmod(mark, 360), 15, .5)
	pen.path([Vector2(246, 100), Vector2(256, 88), Vector2(266, 100)])
	pen.box(Rect2(224, 10, 64, 28))
	pen.text(Vector2(256, 32), "%03d" % degrees(see.heading), 19, .5)
	pen.text(Vector2(18, 60), "GS", 16)
	pen.text(Vector2(18, 84), str(ground_speed(see)), 18)
	pen.text(Vector2(96, 118), str(see.panel.speed_kt), 24, .5)
	pen.text(Vector2(18, 164), "%.1f'" % see.systems.alpha, 18)
	pen.text(Vector2(18, 190), "%.1f G" % see.systems.load, 18)
	pen.text(Vector2(496, 44), "1013.3", 16, 1)
	pen.text(Vector2(420, 118), str(see.panel.altitude_ft), 24, .5)
	if see.panel.clearance_ft < 5000:
		pen.text(Vector2(496, 164), "R %d" % see.panel.clearance_ft, 17, 1)
	if see.gear:
		pen.text(Vector2(18, 372), "D D D", 18)
	# Rate of climb, in thousands of feet a minute.
	for i in 5:
		var y := 212 + i * 28.0
		pen.line(Vector2(440, y), Vector2(452, y))
		pen.text(Vector2(434, y + 7), str(2 - i), 14, 1)
	var rate := clampf(see.panel.climb * .19685, -2.2, 2.2)
	var at := Vector2(454, 268 - rate * 28)
	pen.path([at + Vector2(15, -8), at, at + Vector2(15, 8)])
	var row := 0
	for item in see.weapons:
		if item.carried:
			pen.text(Vector2(444, 432 + row * 22), short_name(item.code), 14, 1)
			pen.text(Vector2(502, 432 + row * 22), str(item.count) if item.count >= 0 else "-", 14, 1)
			row += 1
	pen.flush(on, WHITE, 1, 2.8)
