extends "res://flight/cockpit/viper_pages/look.gd"
## A/G RDR: range arcs and symbols over the fan that the radar paints.
const APEX := Vector2(256, 456)
const RADIUS := 400.0
const SCAN := PI / 3


## Pixel of a point of the ground, or Vector2.INF outside the fan.
static func plot(point: Vector2, see: Picture) -> Vector2:
	var line := (point - Vector2(see.position.x, see.position.z)).rotated(-see.heading)
	var away := line.length() / (see.nav.km * 1000.0)
	if away > 1 or absf(atan2(line.x, -line.y)) > SCAN:
		return Vector2.INF
	return APEX + line * RADIUS / (see.nav.km * 1000.0)


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	if not see.nav.radar:
		pen.text(Vector2(256, 236), "RADAR", 38, .5)
		pen.text(Vector2(256, 284), "STBY", 32, .5)
		pen.flush(on, AMBER, 1, 3.4)
		return
	for i in range(1, 5):
		pen.arc(APEX, RADIUS * i / 4, -PI / 2 - SCAN, -PI / 2 + SCAN, 48)
	pen.line(APEX, APEX + Vector2.UP * RADIUS)
	for side in [-1, 1]:
		pen.line(APEX, APEX + Vector2.UP.rotated(side * SCAN) * RADIUS)
	pen.flush(on, Color(GREEN, .7), 1, 2)
	for strip in see.nav.runways():
		var ends := [plot(strip[0], see), plot(strip[1], see)]
		if ends[0] != Vector2.INF and ends[1] != Vector2.INF:
			on.draw_line(ends[0], ends[1], WHITE, 3, true)
	for i in see.nav.route.size():
		var at := plot(see.nav.route[i], see)
		if at != Vector2.INF:
			pen.arc(at, 11, 0, TAU, 20)
			pen.text(at + Vector2(14, -8), str(i + 1), 16)
	for contact in see.contacts:
		var at := plot(Vector2(contact.place.x, contact.place.z), see)
		if contact.kind != Picture.SURFACE or at == Vector2.INF:
			continue
		on.draw_rect(Rect2(at - Vector2(5, 5), Vector2(10, 10)), WHITE)
		if contact.locked:
			for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
				pen.line(at + way * 12, at + way * 34)
	pen.flush(on, WHITE, 1, 3)
	pen.text(Vector2(14, 28), "AZ 000", 18)
	pen.text(Vector2(14, 52), "R %s" % range_text(see.target.distance if see.target else see.nav.km * 1000.0), 18)
	pen.text(Vector2(14, 76), "ALT %.1f" % (see.panel.altitude_ft * .001), 18)
	pen.text(Vector2(14, 440), "RBM", 18)
	# North, from above.
	var small := Vector2(40, 384)
	var north := Vector2.UP.rotated(-see.heading)
	pen.line(small - north * 18, small + north * 18)
	pen.path([small + north * 18 + (north.orthogonal() - north) * 7, small + north * 18, small + north * 18 - (north.orthogonal() + north) * 7])
	pen.text(small + north * 30 + Vector2(0, 7), "N", 14, .5)
	pen.flush(on, GREEN, 1, 2.8)
