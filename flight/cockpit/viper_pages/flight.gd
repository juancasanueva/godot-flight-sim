extends "res://flight/cockpit/viper_pages/look.gd"
## PFD: one large horizon with speed, height, heading, load and vertical speed.
const MIDDLE := Vector2(256, 232)
const PITCH := 7.4 # Pixels per degree.
const SKY := Color("1c63ad")
const SKY_TOP := Color("0a2a58")
const EARTH := Color("7a4a26")
const EARTH_LOW := Color("2e1a0e")


static func draw(on: Control, pen: Stroke, see: Picture) -> void:
	var pitch := rad_to_deg(see.panel.pitch)
	var horizon := MIDDLE + Vector2(0, pitch * PITCH).rotated(see.panel.bank)
	on.draw_set_transform(horizon, see.panel.bank)
	const FAR := 1400.0
	on.draw_polygon([Vector2(-FAR, -FAR), Vector2(FAR, -FAR), Vector2(FAR, 0), Vector2(-FAR, 0)], [SKY_TOP, SKY_TOP, SKY, SKY])
	on.draw_polygon([Vector2(-FAR, 0), Vector2(FAR, 0), Vector2(FAR, 420), Vector2(-FAR, 420)], [EARTH, EARTH, EARTH_LOW, EARTH_LOW])
	on.draw_rect(Rect2(-FAR, 420, 2 * FAR, FAR), EARTH_LOW)
	on.draw_line(Vector2(-FAR, 0), Vector2(FAR, 0), WHITE, 4, true)
	for i in range(-18, 19):
		var y := -i * 5 * PITCH
		if i == 0 or absf(y + pitch * PITCH) > 132:
			continue
		var half := 74 if i % 2 == 0 else 34
		pen.line(Vector2(-half, y), Vector2(half, y))
		if i % 2 == 0:
			for side in [-1, 1]:
				pen.text(Vector2(side * 98, y + 8), str(absi(i * 5)), 17, .5)
	pen.flush(on, WHITE, 1, 2.8)
	on.draw_set_transform(MIDDLE)
	_bank(on, pen, see)
	# Where the jet is really going.
	var drift := Vector2(rad_to_deg(atan2(see.path.x, -see.path.z)), -rad_to_deg(asin(clampf(see.path.y, -1, 1)))) * PITCH
	drift = drift.limit_length(150)
	pen.arc(drift, 11, 0, TAU, 20)
	for way in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP]:
		pen.line(drift + way * 11, drift + way * 26)
	pen.flush(on, GREEN, 1, 3.4)
	on.draw_polyline([Vector2(-104, 0), Vector2(-46, 0), Vector2(-23, 22), Vector2.ZERO, Vector2(23, 22), Vector2(46, 0), Vector2(104, 0)], BACK, 11, true)
	on.draw_polyline([Vector2(-102, 0), Vector2(-46, 0), Vector2(-23, 22), Vector2.ZERO, Vector2(23, 22), Vector2(46, 0), Vector2(102, 0)], AMBER, 6, true)
	on.draw_set_transform(Vector2.ZERO)
	_tape(on, pen, 0, see.panel.speed_kt, 10, 50)
	_tape(on, pen, 1, see.panel.altitude_ft, 100, 500)
	_climb(on, pen, see)
	tab(on, Vector2(256, 30), "%03d" % degrees(see.heading), 28, WHITE)
	on.draw_rect(Rect2(0, 408, SIZE, 56), Color(BACK, .8))
	pen.text(Vector2(20, 446), "M %.2f" % see.systems.mach, 24)
	pen.text(Vector2(190, 446), "%.1f G" % see.systems.load, 24)
	pen.flush(on, WHITE, 1, 3)
	pen.text(Vector2(492, 446), "R %d" % see.panel.clearance_ft, 24, 1)
	pen.flush(on, RED if see.panel.low or see.panel.sink_warning else GREEN, 1, 3)
	if see.panel.sink_warning and fposmod(see.now, .5) < .34:
		tab(on, Vector2(256, 340), "PULL UP", 38, RED)


static func _bank(on: Control, pen: Stroke, see: Picture) -> void:
	for at in [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]:
		var way := Vector2.UP.rotated(deg_to_rad(at))
		pen.line(way * 158, way * (178 if at % 30 == 0 else 169))
	pen.flush(on, WHITE, 1, 3)
	var up := Vector2.UP.rotated(see.panel.bank)
	var across := up.orthogonal() * 11
	on.draw_colored_polygon([up * 156, up * 136 + across, up * 136 - across], AMBER)


static func _tape(on: Control, pen: Stroke, side: int, reading: int, small: int, large: int) -> void:
	var strip := Rect2(0 if side == 0 else 412, 62, 100, 340)
	var edge := strip.end.x if side == 0 else strip.position.x
	var inward := -1 if side == 0 else 1
	on.draw_rect(strip, Color(0, 0, 0, .5))
	const GAP := 30.0
	for i in range(-6, 7):
		var value := (roundi(float(reading) / small) + i) * small
		var y := MIDDLE.y + (float(reading) - value) / small * GAP
		if value < 0 or absf(y - MIDDLE.y) > 164:
			continue
		var major := value % large == 0
		pen.line(Vector2(edge, y), Vector2(edge + inward * (20 if major else 11), y))
		if major and absf(y - MIDDLE.y) > 32:
			pen.text(Vector2(edge + inward * 25, y + 8), str(value), 17, 1.0 if side == 0 else 0.0)
	pen.flush(on, WHITE, 1, 2.4)
	var box := Rect2(strip.position.x, MIDDLE.y - 23, 100, 46)
	on.draw_rect(box, BACK)
	pen.box(box)
	pen.text(Vector2(box.get_center().x, MIDDLE.y + 12), str(reading), 24 if reading < 10000 else 20, .5)
	pen.flush(on, GREEN, 1, 3.2)


static func _climb(on: Control, pen: Stroke, see: Picture) -> void:
	var rate: float = see.panel.climb * 196.85 # Feet per minute.
	var y := MIDDLE.y - clampf(rate / 12000, -1, 1) * 130
	var color := RED if see.panel.sink_warning else GREEN
	on.draw_rect(Rect2(404, minf(y, MIDDLE.y), 7, absf(y - MIDDLE.y)), color)
	on.draw_line(Vector2(398, MIDDLE.y), Vector2(412, MIDDLE.y), WHITE, 2)
