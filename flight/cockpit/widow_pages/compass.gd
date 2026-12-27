extends "res://flight/cockpit/strike_pages/rose.gd"
## HSI: the rose with the route, the fields and the traffic around the jet, in green and magenta.
const Signs := preload("res://flight/cockpit/widow_pages/signs.gd")


static func rose(on: Control, pen: Stroke, see: Picture) -> void:
	_ring(on, pen, see)
	pen.arc(MID, RIM * .5, 0, TAU, 60)
	pen.flush(on, Color(GREEN, .4), 1, 2)
	var unit := RIM / (see.nav.km * 1000.0)
	var last := MID
	for point in see.nav.route:
		var at := MID + (point - Vector2(see.position.x, see.position.z)).rotated(-see.heading) * unit
		if at.distance_to(MID) > RIM - 20:
			pen.line(last, MID + (at - MID).limit_length(RIM - 20))
			break
		pen.line(last, at)
		pen.arc(at, 8, 0, TAU, 16)
		last = at
	pen.flush(on, WHITE, 1, 2.8)
	for strip in see.nav.runways():
		var ends := [Vector2.ZERO, Vector2.ZERO]
		for i in 2:
			ends[i] = MID + (strip[i] - Vector2(see.position.x, see.position.z)).rotated(-see.heading) * unit
		if ends[0].distance_to(MID) < RIM - 14 and ends[1].distance_to(MID) < RIM - 14:
			on.draw_line(ends[0], ends[1], CYAN, 4, true)
	for contact in see.contacts if see.nav.radar else []:
		var at := MID + Vector2(contact.place.x - see.position.x, contact.place.z - see.position.z).rotated(-see.heading) * unit
		if at.distance_to(MID) < RIM - 12:
			_mark(on, see, contact, at)
	_plane(on, pen)
	if not see.nav.route.is_empty():
		_arrow(on, see, see.nav.route[0], Signs.MAGENTA)
	var home := nearest(see)
	if home != Vector2.INF:
		_arrow(on, see, home, GREEN)
	_blocks(on, pen, see)
	var course := degrees(_bearing(see, see.nav.route[0])) if not see.nav.route.is_empty() else degrees(see.heading)
	for item in [[14.0, 0, "GS", "%d" % roundi(see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384), 54],
			[14.0, 0, "HDG", "%03d" % degrees(see.heading), 106], [498.0, 1, "CRS", "%03d" % course, 54]]:
		pen.text(Vector2(item[0], item[4]), item[2], 16, item[1])
		pen.flush(on, GREEN, 1, 2.6)
		pen.text(Vector2(item[0], item[4] + 24), item[3], 22, item[1])
		pen.flush(on, Signs.MAGENTA if item[2] == "CRS" else WHITE, 1, 3)


# Friends and airliners in magenta; whoever hunts the jet in the colours of danger.
static func _mark(on: Control, see: Picture, contact: Picture.Contact, at: Vector2) -> void:
	var color := tint(contact) if contact.kind in [Picture.MISSILE, Picture.HOSTILE, Picture.SURFACE] else Signs.MAGENTA
	if contact.kind == Picture.MISSILE and fposmod(see.now, .3) > .2:
		return
	if contact.speed > 0:
		aircraft(on, at, contact.course - see.heading, 10, color)
	else:
		on.draw_rect(Rect2(at - Vector2.ONE * 5, Vector2.ONE * 10), color, false, 3)
	if contact.locked:
		on.draw_arc(at, 17, 0, TAU, 24, RED, 3, true)
