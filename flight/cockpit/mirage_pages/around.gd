extends "res://flight/cockpit/mirage_pages/scan.gd"
## SIT: the jet in the middle of a rose, with the route, the runways and everybody the radar knows.
const HUB := Vector2(256, 262)
const RIM := 176.0


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	pen.arc(HUB, RIM, 0, TAU, 72)
	pen.arc(HUB, RIM * .5, 0, TAU, 40)
	pen.flush(on, Color(GREEN, .6), 1, 2.6)
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		pen.line(HUB + way * RIM, HUB + way * (RIM + (13 if i % 3 == 0 else 7)))
		if i % 9 == 0:
			pen.text(HUB + way * (RIM + 27) + Vector2(0, 10), "NESO"[i / 9], 20, .5)
		elif i % 3 == 0:
			pen.text(HUB + way * (RIM + 27) + Vector2(0, 8), str(i), 16, .5)
	pen.flush(on, GREEN, 1, 3)
	var here := Vector2(see.position.x, see.position.z)
	var unit := RIM / (see.nav.km * 1000.0)
	for strip in see.nav.runways():
		var a: Vector2 = HUB + (strip[0] - here).rotated(-see.heading) * unit
		var b: Vector2 = HUB + (strip[1] - here).rotated(-see.heading) * unit
		if a.distance_to(HUB) < RIM and b.distance_to(HUB) < RIM:
			var way := (b - a).normalized()
			on.draw_line(a - way * 6, b + way * 6, WHITE, 6, true)
	var last := HUB
	for i in see.nav.route.size():
		var at: Vector2 = HUB + (see.nav.route[i] - here).rotated(-see.heading) * unit
		if at.distance_to(HUB) > RIM:
			pen.line(last, HUB + (at - HUB).limit_length(RIM))
			break
		pen.line(last, at)
		pen.path([at + Vector2(0, -9), at + Vector2(9, 0), at + Vector2(0, 9), at + Vector2(-9, 0)], true)
		last = at
	pen.flush(on, GREEN, 1, 2.8)
	for contact in see.contacts if see.nav.radar else []:
		var at: Vector2 = HUB + Vector2.UP.rotated(contact.bearing) * contact.distance * unit
		if at.distance_to(HUB) > RIM:
			continue
		if contact.kind == Picture.ALLY:
			pen.arc(at, 7, 0, TAU, 14)
		elif contact.kind == Picture.SURFACE:
			pen.box(Rect2(at - Vector2(5, 5), Vector2(10, 10)))
		else:
			pen.path([at + Vector2(-8, 6), at + Vector2(0, -8), at + Vector2(8, 6)], contact.kind != Picture.TRAFFIC)
	pen.flush(on, WHITE, 1, 3.2)
	pen.path([HUB + Vector2(-11, 10), HUB + Vector2(0, -14), HUB + Vector2(11, 10)], true) # A delta wing.
	pen.flush(on, WHITE, 1, 3.4)
	pen.text(Vector2(24, 40), str(see.nav.km), 20)
	pen.text(Vector2(492, 40), "SIT", 20, 1)
	if not see.nav.route.is_empty():
		pen.text(Vector2(24, 500), "%03d" % degrees(course(see, see.nav.route[0])), 20)
		pen.text(Vector2(492, 500), range_text(here.distance_to(see.nav.route[0])), 20, 1)
	pen.flush(on, GREEN, 1, 3.2)
