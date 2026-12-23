extends "res://flight/cockpit/viper_pages/look.gd"
## IRST: what is hot ahead of the jet, by its angle from the nose. It gives no range by itself.
const AREA := Rect2(40, 72, 432, 340)
const WIDE := 70.0 # Degrees to either side.
const HIGH := 38.0 # Degrees up or down.
const REACH := 40000.0 # Metres.


## Pixel of a direction of the aircraft frame, or Vector2.INF outside the picture.
static func spot(way: Vector3) -> Vector2:
	if way.z >= 0:
		return Vector2.INF
	var angles := Vector2(atan2(way.x, -way.z), -asin(clampf(way.normalized().y, -1, 1)))
	var at := AREA.get_center() + Vector2(rad_to_deg(angles.x) / WIDE, rad_to_deg(angles.y) / HIGH) * AREA.size * .5
	return at if AREA.has_point(at) else Vector2.INF


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	on.draw_rect(AREA, Color(.10, .13, .12))
	var home := see.frame.transposed()
	# The horizon, and warm ground below it.
	var last := Vector2.INF
	for i in range(-24, 25):
		var course := see.heading + deg_to_rad(i * 3.5)
		var at := spot(home * Vector3(sin(course), 0, -cos(course)))
		if at != Vector2.INF and last != Vector2.INF and at.distance_to(last) < 60:
			pen.line(last, at)
		last = at
	pen.flush(on, Color(GREEN, .8), 1, 2.4)
	for i in range(1, 6):
		pen.line(Vector2(AREA.position.x + AREA.size.x * i / 6, AREA.end.y), Vector2(AREA.position.x + AREA.size.x * i / 6, AREA.end.y - 8))
	pen.box(AREA)
	pen.line(AREA.get_center() - Vector2(12, 0), AREA.get_center() + Vector2(12, 0))
	pen.line(AREA.get_center() - Vector2(0, 12), AREA.get_center() + Vector2(0, 12))
	pen.flush(on, Color(GREEN, .55), 1, 2)
	var sweep := AREA.position.x + AREA.size.x * pingpong(see.now * .45, 1)
	on.draw_line(Vector2(sweep, AREA.position.y), Vector2(sweep, AREA.end.y), Color(WHITE, .16), 7)
	var seen := 0
	for contact in see.contacts:
		if contact.kind == Picture.SURFACE:
			continue
		var line: Vector3 = contact.place - see.position
		var at := spot(home * line)
		if at == Vector2.INF or line.length() > REACH:
			continue
		seen += 1
		var near := 1 - line.length() / REACH
		on.draw_circle(at, 6 + 12 * near, Color(WHITE, .18), true, -1, true)
		on.draw_circle(at, 2.5 + 5 * near, WHITE, true, -1, true)
		if contact.kind == Picture.MISSILE:
			pen.arc(at, 15 + 3 * sin(see.now * 18), 0, TAU, 20)
			pen.flush(on, RED, 1, 3)
		elif contact.locked:
			pen.box(Rect2(at - Vector2.ONE * 19, Vector2.ONE * 38))
			pen.text(at + Vector2(24, -8), contact.label.get_slice(" ", 0), 16)
			pen.text(at + Vector2(24, 14), range_text(contact.distance), 16)
			pen.flush(on, RED, 1, 3)
		elif contact.kind == Picture.HOSTILE:
			pen.path([at + Vector2(-14, 6), at + Vector2(-14, 14), at + Vector2(14, 14), at + Vector2(14, 6)])
			pen.flush(on, AMBER, 1, 2.6)
	pen.text(Vector2(40, 58), "IRST", 18)
	pen.text(Vector2(140, 58), "AIR  WFOV", 16)
	pen.text(Vector2(472, 58), "TRK %d" % seen, 16, 1)
	for i in [-1, 0, 1]:
		pen.text(Vector2(256 + i * 144, 436), str(absi(i) * 47), 14, .5)
	pen.flush(on, GREEN, 1, 2.7)
