extends "res://flight/cockpit/widow_pages/signs.gd"
## ADI: a round ball between the tapes of speed and height, the heading above it.
const MIDDLE := Vector2(256, 258)
const RADIUS := 136.0
const DEGREE := 4.2 # Pixels of the ball.
const TAPE := Rect2(8, 142, 70, 232) # Of the speed; that of the height mirrors it.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	_ball(on, pen, see)
	_heading(on, pen, see)
	_tape(on, pen, 0, see.panel.speed_kt, 10, 50, 1.9)
	_tape(on, pen, 1, see.panel.altitude_ft, 100, 500, .19)
	pen.text(Vector2(TAPE.position.x, 128), "KT", 16)
	pen.text(Vector2(SIZE - TAPE.position.x, 128), "FT", 16, 1)
	pen.text(Vector2(18, 40), "M %.2f" % see.systems.mach, 17)
	pen.text(Vector2(18, 68), "%.1f G" % see.systems.load, 17)
	pen.text(Vector2(494, 40), "VV %d" % (roundi(see.panel.climb * 19.685) * 10), 17, 1)
	pen.text(Vector2(494, 68), "R %d" % see.panel.clearance_ft, 17, 1)
	pen.text(Vector2(10, 400), "AOA %.1f" % see.systems.alpha, 17)
	pen.text(Vector2(502, 400), "GEAR" if see.gear else "CLEAN", 17, 1)
	pen.flush(on, GREEN, 1, 2.9)
	if see.panel.sink_warning and fposmod(see.now, .5) < .34:
		tab(on, Vector2(256, 336), "PULL UP", 34, RED)


static func _ball(on: Control, pen: Stroke, see: Picture) -> void:
	on.draw_circle(MIDDLE, RADIUS, SKY, true, -1, true)
	on.draw_set_transform(MIDDLE, see.panel.bank)
	var level := rad_to_deg(see.panel.pitch) * DEGREE
	var cut := asin(clampf(level / RADIUS, -.999, .999))
	var ground := PackedVector2Array()
	for i in 41:
		ground.append(Vector2.from_angle(lerpf(cut, PI - cut, i / 40.0)) * RADIUS)
	on.draw_colored_polygon(ground, EARTH)
	on.draw_line(ground[0], ground[-1], WHITE, 3.4, true)
	for i in range(-18, 19):
		var y := level - i * 5 * DEGREE
		if i == 0 or absf(y) > RADIUS - 18:
			continue
		var half := 34 if i % 2 == 0 else 15
		pen.line(Vector2(-half, y), Vector2(half, y))
		if i % 2 == 0:
			for side in [-1, 1]:
				pen.text(Vector2(side * 48, y + 7), str(absi(i * 5)), 14, .5 - side * .5)
	pen.flush(on, WHITE, 1, 2.7)
	on.draw_set_transform(MIDDLE)
	# It darkens toward its edge, like a ball under glass.
	for i in 9:
		on.draw_arc(Vector2.ZERO, RADIUS - 2 - i * 4, 0, TAU, 72, Color(0, 0, 0, .34 * pow(1 - i / 9.0, 1.6)), 4.4, true)
	pen.arc(Vector2.ZERO, RADIUS, 0, TAU, 72)
	for at in [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]:
		var way := Vector2.UP.rotated(deg_to_rad(at))
		pen.line(way * RADIUS, way * (RADIUS + (15 if at % 30 == 0 else 9)))
	pen.flush(on, WHITE, 1, 2.8)
	var top := Vector2.UP.rotated(see.panel.bank)
	on.draw_colored_polygon([top * (RADIUS - 2), top * (RADIUS - 19) + top.orthogonal() * 9, top * (RADIUS - 19) - top.orthogonal() * 9], GOLD)
	var wings: PackedVector2Array = [Vector2(-76, 0), Vector2(-34, 0), Vector2(-17, 22), Vector2.ZERO, Vector2(17, 22), Vector2(34, 0), Vector2(76, 0)]
	on.draw_polyline(wings, BACK, 12, true)
	on.draw_polyline(wings, GOLD, 5.5, true)
	# Slip and skid below the ball.
	pen.box(Rect2(-46, RADIUS + 12, 92, 18))
	pen.line(Vector2(-11, RADIUS + 12), Vector2(-11, RADIUS + 30))
	pen.line(Vector2(11, RADIUS + 12), Vector2(11, RADIUS + 30))
	pen.flush(on, WHITE, 1, 2.4)
	on.draw_circle(Vector2(clampf(-see.slip * 80, -36, 36), RADIUS + 21), 7, WHITE, true, -1, true)
	on.draw_set_transform(Vector2.ZERO)


static func _heading(on: Control, pen: Stroke, see: Picture) -> void:
	const Y := 62.0
	const PIXELS := 6.4
	const HALF := 112.0
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 5) - 5
	for i in 12:
		var mark := (first + i) * 5
		var x := 256 + (mark - hdg) * PIXELS
		if absf(x - 256) > HALF:
			continue
		pen.line(Vector2(x, Y), Vector2(x, Y - (11 if mark % 10 == 0 else 6)))
		if mark % 10 == 0 and absf(x - 256) > 36:
			pen.text(Vector2(x, Y - 17), "%02d" % (posmod(mark, 360) / 10), 17, .5)
	pen.line(Vector2(256 - HALF, Y), Vector2(256 + HALF, Y))
	pen.flush(on, GREEN, 1, 2.7)
	plaque(on, Vector2(256, 28), "%03d" % degrees(see.heading), 22, WHITE, true)
	if not see.nav.route.is_empty():
		var line := see.nav.route[0] - Vector2(see.position.x, see.position.z)
		var off := rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI))
		var x := 256 + clampf(off * PIXELS, -HALF, HALF)
		on.draw_colored_polygon([Vector2(x, Y + 2), Vector2(x + 8, Y + 16), Vector2(x - 8, Y + 16)], MAGENTA)


# A scale that runs past its box: speed at the left, height at the right.
static func _tape(on: Control, pen: Stroke, side: int, value: float, step: int, named: int, unit: float) -> void:
	var face := TAPE if side == 0 else Rect2(SIZE - TAPE.end.x, TAPE.position.y, TAPE.size.x, TAPE.size.y)
	var edge := face.end.x if side == 0 else face.position.x # Where the marks stand.
	var out := -1 if side == 0 else 1
	var middle := face.get_center().y
	on.draw_rect(face, Color(.16, .22, .24, .55))
	var first := ceili((value - face.size.y * .5 / unit) / step)
	for i in 40:
		var mark := (first + i) * step
		var y := middle - (mark - value) * unit
		if y < face.position.y + 1:
			break
		if mark < 0:
			continue
		var grand := mark % named == 0
		pen.line(Vector2(edge, y), Vector2(edge + out * (14 if grand else 8), y))
		if grand and absf(y - middle) > 26 and y > face.position.y + 9 and y < face.end.y - 9:
			pen.text(Vector2(edge + out * 18, y + 7), str(mark), 14, 1 - side)
	pen.line(Vector2(edge, face.position.y), Vector2(edge, face.end.y))
	pen.flush(on, WHITE, 1, 2.3)
	var box := Rect2(face.position.x - 2, middle - 17, face.size.x + 4, 34)
	on.draw_rect(box, BACK)
	pen.box(box)
	var words := str(roundi(value))
	var tall: float = {4: 18.0, 5: 15.0}.get(words.length(), 21.0)
	pen.text(Vector2(box.end.x - 6, middle + tall * .5), words, tall, 1)
	pen.flush(on, WHITE, 1, 3)
