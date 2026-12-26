extends "res://flight/cockpit/mirage_pages/scan.gd"
## SOL: marks over the ground that the antenna paints: runways, ships and vehicles, and the next point.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	arcs(pen)
	for s in [-1, 1]:
		pen.line(APEX, APEX + Vector2.UP.rotated(SCAN * s) * RADIUS)
	pen.flush(on, GREEN, 1, 3)
	compass(on, pen, see)
	figures(on, pen, see, "BFR" if see.nav.radar else "SIL")
	if not see.nav.radar:
		pen.text(Vector2(256, 236), "ATT", 30, .5)
		pen.flush(on, GREEN, 1, 3.6)
		return
	for strip in see.nav.runways():
		var a := place(strip[0], see)
		var b := place(strip[1], see)
		if a != Vector2.INF and b != Vector2.INF:
			on.draw_line(a, b, WHITE, 5, true)
	for contact in see.contacts:
		var at := place(Vector2(contact.place.x, contact.place.z), see)
		if at != Vector2.INF and contact.kind == Picture.SURFACE:
			on.draw_circle(at, 6, WHITE, true, -1, true)
	if not see.nav.route.is_empty():
		var at := place(see.nav.route[0], see)
		if at != Vector2.INF:
			pen.path([at + Vector2(0, -11), at + Vector2(11, 0), at + Vector2(0, 11), at + Vector2(-11, 0)], true)
	pen.flush(on, WHITE, 1, 3.4)
