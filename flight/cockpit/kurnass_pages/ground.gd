extends "res://flight/cockpit/viper_pages/look.gd"
## MAP: the ground ahead as the antenna paints it, seen from above, with the runways and the next
## steerpoint over it.
const APEX := Vector2(256, 452)
const RADIUS := 390.0
const SCAN := PI / 3


## Place on the tube of a point on the ground, or Vector2.INF out of the scan.
static func place(point: Vector2, see: Picture) -> Vector2:
	var off := (point - Vector2(see.position.x, see.position.z)).rotated(-see.heading) / (see.nav.km * 1000.0) * RADIUS
	return APEX + off if off.length() < RADIUS and absf(atan2(off.x, -off.y)) < SCAN else Vector2.INF


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	if not see.nav.radar:
		pen.text(Vector2(256, 268), "STBY", 32, .5)
		pen.flush(on, GREEN, 1, 3.4)
		return
	for i in [1, 2, 3, 4]:
		pen.arc(APEX, RADIUS * i / 4, -PI / 2 - SCAN, -PI / 2 + SCAN, 40)
	for s in [-1, 1]:
		pen.line(APEX, APEX + Vector2.UP.rotated(SCAN * s) * RADIUS)
	pen.flush(on, Color(GREEN, .5), 1, 2.4)
	for strip in see.nav.runways():
		var a := place(strip[0], see)
		var b := place(strip[1], see)
		if a != Vector2.INF and b != Vector2.INF:
			on.draw_line(a, b, WHITE, 5, true)
	for contact in see.contacts:
		var at := place(Vector2(contact.place.x, contact.place.z), see)
		if at == Vector2.INF or contact.kind != Picture.SURFACE:
			continue
		on.draw_circle(at, 6, WHITE, true, -1, true)
		if contact.locked:
			pen.line(at + Vector2(-26, 0), at + Vector2(-10, 0))
			pen.line(at + Vector2(10, 0), at + Vector2(26, 0))
			pen.line(at + Vector2(0, -26), at + Vector2(0, -10))
			pen.line(at + Vector2(0, 10), at + Vector2(0, 26))
	if not see.nav.route.is_empty():
		var at := place(see.nav.route[0], see)
		if at != Vector2.INF:
			pen.arc(at, 10, 0, TAU, 18)
	pen.text(Vector2(176, 74), str(see.nav.km), 26, .5)
	pen.flush(on, WHITE, 1, 3.6)
