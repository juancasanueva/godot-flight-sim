extends "res://flight/cockpit/viper_pages/look.gd"
## ADI: the ball with boxed speed and height, a heading scale above and the bank below.
const MIDDLE := Vector2(256, 246)
const RADIUS := 148.0
const DEGREE := 4.4 # Pixels of the ball.
const SKY := Color("1a3f9c")
const EARTH := Color("b98f3c")


## On a green tube the ground is lit and the sky stays dark. A part below 1 leaves room for legends
## around the page.
static func show(on: Control, pen: Stroke, see: Picture, mono: bool, part := 1.0) -> void:
	var frame := Transform2D(0, Vector2.ONE * part, 0, Vector2.ONE * SIZE * .5 * (1 - part))
	on.draw_set_transform_matrix(frame)
	on.draw_circle(MIDDLE, RADIUS, Color(GREEN, .05) if mono else SKY, true, -1, true)
	on.draw_set_transform_matrix(frame * Transform2D(see.panel.bank, MIDDLE))
	var level := rad_to_deg(see.panel.pitch) * DEGREE
	var cut := asin(clampf(level / RADIUS, -.999, .999))
	var ground := PackedVector2Array()
	for i in 41:
		ground.append(Vector2.from_angle(lerpf(cut, PI - cut, i / 40.0)) * RADIUS)
	on.draw_colored_polygon(ground, Color(GREEN, .82) if mono else EARTH)
	pen.line(ground[0], ground[-1])
	for i in range(-18, 19):
		var y := level - i * 5 * DEGREE
		var wide := sqrt(maxf(0, RADIUS * RADIUS - y * y))
		if i == 0 or wide < 60 or absf(y) > RADIUS - 14:
			continue
		var half := 30 if i % 2 == 0 else 12
		# Ink over the lit half has to be dark.
		var tone := BACK if i < 0 else (GREEN if mono else WHITE)
		pen.line(Vector2(-half, y), Vector2(half, y))
		if i % 2 == 0:
			for side in [-1, 1]:
				pen.text(Vector2(side * 44, y + 7), str(absi(i * 5)), 14, .5 - side * .5)
		pen.flush(on, tone, 1, 2.8)
	on.draw_set_transform_matrix(frame * Transform2D(0, MIDDLE))
	pen.arc(Vector2.ZERO, RADIUS, 0, TAU, 72)
	for at in [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]:
		var way := Vector2.DOWN.rotated(deg_to_rad(at))
		pen.line(way * RADIUS, way * (RADIUS + (17 if at % 30 == 0 else 10)))
	var low := Vector2.DOWN.rotated(see.panel.bank)
	pen.path([low * (RADIUS - 3), low * (RADIUS - 20) + low.orthogonal() * 9, low * (RADIUS - 20) - low.orthogonal() * 9], true)
	pen.flush(on, GREEN, 1, 3)
	var wings: PackedVector2Array = [Vector2(-64, 0), Vector2(-28, 0), Vector2(-14, 20), Vector2.ZERO, Vector2(14, 20), Vector2(28, 0), Vector2(64, 0)]
	on.draw_polyline(wings, BACK, 12, true)
	on.draw_polyline(wings, WHITE, 5, true)
	on.draw_set_transform_matrix(frame)
	_heading(on, pen, see)
	for item in [["C", 40, str(see.panel.speed_kt)], ["B", 404, str(see.panel.altitude_ft)]]:
		pen.box(Rect2(item[1], 64, 92, 32))
		pen.text(Vector2(item[1] + 84, 90), item[2], 21, 1)
		pen.text(Vector2(item[1] - 8, 90), item[0], 19, 1)
	pen.text(Vector2(18, 122), "AOA %.1f" % (see.systems.alpha + 10), 17)
	pen.text(Vector2(496, 122), "VV %d" % (roundi(see.panel.climb * 19.685) * 10), 17, 1)
	pen.text(Vector2(14, 440), "INS", 18)
	pen.text(Vector2(14, 350), "%.1f G" % see.systems.load, 17)
	pen.text(Vector2(498, 350), "R %d" % see.panel.clearance_ft, 17, 1)
	# Slip and skid: the ball moves in its tube.
	pen.box(Rect2(206, 432, 100, 22))
	pen.line(Vector2(244, 432), Vector2(244, 454))
	pen.line(Vector2(268, 432), Vector2(268, 454))
	pen.flush(on, GREEN, 1, 2.9)
	on.draw_circle(Vector2(256 + clampf(-see.slip * 80, -40, 40), 443), 8, GREEN, true, -1, true)
	if see.panel.sink_warning and fposmod(see.now, .5) < .34:
		tab(on, Vector2(256, 320), "PULL UP", 34, RED)
	on.draw_set_transform(Vector2.ZERO)


static func _heading(on: Control, pen: Stroke, see: Picture) -> void:
	const Y := 44.0
	const PIXELS := 7.0
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 5) - 4
	for i in 10:
		var mark := (first + i) * 5
		var x := 256 + (mark - hdg) * PIXELS
		if absf(x - 256) > 132:
			continue
		pen.line(Vector2(x, Y), Vector2(x, Y - (10 if mark % 10 == 0 else 6)))
		if mark % 10 == 0:
			pen.text(Vector2(x, Y - 15), "%02d" % (posmod(mark, 360) / 10), 17, .5)
	pen.line(Vector2(124, Y), Vector2(388, Y))
	pen.path([Vector2(248, Y + 15), Vector2(256, Y + 4), Vector2(264, Y + 15)])
	pen.flush(on, GREEN, 1, 2.8)
