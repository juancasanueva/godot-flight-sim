extends "res://flight/cockpit/viper_pages/look.gd"
## ADI: a horizon ball with the waterline, speed, height and vertical speed.
const MIDDLE := Vector2(256, 244)
const RADIUS := 156.0
const SKY := Color("1b5fa8")
const EARTH := Color("6d4526")


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var pitch: float = see.panel.pitch
	on.draw_circle(MIDDLE, RADIUS, SKY, true, -1, true)
	on.draw_set_transform(MIDDLE, see.panel.bank)
	# The horizon cuts the ball at the height of the pitch.
	var cut := asin(clampf(sin(pitch), -.999, .999))
	var ground := PackedVector2Array()
	for i in 41:
		ground.append(Vector2.from_angle(lerpf(cut, PI - cut, i / 40.0)) * RADIUS)
	on.draw_colored_polygon(ground, EARTH)
	on.draw_line(ground[0], ground[-1], WHITE, 4, true)
	for i in range(-8, 9):
		var angle := deg_to_rad(i * 10) - pitch
		if i == 0 or cos(angle) < .3:
			continue
		var y := -sin(angle) * RADIUS
		var half := (46 if i % 3 == 0 else 28) * cos(angle)
		pen.line(Vector2(-half, y), Vector2(half, y))
		if i % 3 == 0:
			pen.text(Vector2(half + 8, y + 7), str(absi(i * 10)), 15)
	pen.flush(on, WHITE, 1, 2.6)
	on.draw_set_transform(MIDDLE)
	pen.arc(Vector2.ZERO, RADIUS, 0, TAU, 72)
	for at in [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]:
		var way := Vector2.DOWN.rotated(deg_to_rad(at))
		pen.line(way * RADIUS, way * (RADIUS + (18 if at % 30 == 0 else 10)))
	pen.flush(on, GREEN, 1, 3)
	var low := Vector2.DOWN.rotated(see.panel.bank)
	on.draw_colored_polygon([low * RADIUS, low * (RADIUS - 20) + low.orthogonal() * 10, low * (RADIUS - 20) - low.orthogonal() * 10], WHITE)
	var wings: PackedVector2Array = [Vector2(-72, 0), Vector2(-26, 0), Vector2(-13, 20), Vector2.ZERO, Vector2(13, 20), Vector2(26, 0), Vector2(72, 0)]
	on.draw_polyline(wings, BACK, 11, true)
	on.draw_polyline(wings, AMBER, 6, true)
	on.draw_set_transform(Vector2.ZERO)
	for box in [[Vector2(20, 62), str(see.panel.speed_kt), 0], [Vector2(492, 62), str(see.panel.altitude_ft), 1]]:
		var wide := 122.0
		pen.box(Rect2(box[0].x - box[2] * wide, box[0].y - 32, wide, 42))
		pen.text(Vector2(box[0].x + (wide - 10) * (1 - box[2]) - 10 * box[2], box[0].y), box[1], 26, 1)
	pen.text(Vector2(484, 24), "%d" % (roundi(see.panel.climb * 19.685) * 10), 18, 1)
	pen.text(Vector2(256, 46), "%03d" % degrees(see.heading), 28, .5)
	pen.flush(on, GREEN, 1, 3.3)
	pen.text(Vector2(20, 422), "AOA %.1f" % see.systems.alpha, 19)
	pen.text(Vector2(20, 450), "G %.1f" % see.systems.load, 19)
	pen.text(Vector2(492, 422), "M %.2f" % see.systems.mach, 19, 1)
	pen.text(Vector2(492, 450), "R %d" % see.panel.clearance_ft, 19, 1)
	pen.flush(on, WHITE, 1, 2.8)
	if see.panel.sink_warning and fposmod(see.now, .5) < .34:
		tab(on, Vector2(256, 330), "PULL UP", 36, RED)
