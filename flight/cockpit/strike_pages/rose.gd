extends "res://flight/cockpit/hornet_pages/situation.gd"
## HSI and TEWS: a compass rose with where to go, or with who is out there.
const Faces := preload("res://flight/cockpit/viper_faces.gd")
const MID := Vector2(256, 250)
const RIM := 158.0


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	_ring(on, pen, see)
	var unit := RIM / (see.nav.km * 1000.0)
	var last := MID
	for point in see.nav.route:
		var at := MID + ((point - Vector2(see.position.x, see.position.z)).rotated(-see.heading) * unit)
		if at.distance_to(MID) > RIM:
			pen.line(last, MID + (at - MID).limit_length(RIM))
			break
		pen.line(last, at)
		pen.arc(at, 9, 0, TAU, 16)
		last = at
	pen.flush(on, WHITE, 1, 2.8)
	for strip in see.nav.runways():
		var ends := [Vector2.ZERO, Vector2.ZERO]
		for i in 2:
			ends[i] = MID + (strip[i] - Vector2(see.position.x, see.position.z)).rotated(-see.heading) * unit
		if ends[0].distance_to(MID) < RIM and ends[1].distance_to(MID) < RIM:
			on.draw_line(ends[0], ends[1], CYAN, 4, true)
	_plane(on, pen)
	if not see.nav.route.is_empty():
		_arrow(on, see, see.nav.route[0], WHITE)
	var home := nearest(see)
	if home != Vector2.INF:
		_arrow(on, see, home, GREEN)
	_blocks(on, pen, see)
	pen.text(Vector2(14, 78), "HDG", 18)
	pen.text(Vector2(14, 102), "%03d" % degrees(see.heading), 21)
	pen.text(Vector2(14, 236), "GS", 18)
	pen.text(Vector2(14, 260), str(roundi(see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384)), 21)
	pen.flush(on, GREEN, 1, 3)


static func threats(on: Control, pen: Stroke, see: Picture) -> void:
	_ring(on, pen, see)
	for i in 4:
		var way := Vector2.UP.rotated(i * PI / 2)
		on.draw_colored_polygon([MID + way * (RIM + 4), MID + way * (RIM + 24) + way.orthogonal() * 13, MID + way * (RIM + 24) - way.orthogonal() * 13], GREEN)
	pen.line(MID - Vector2(12, 0), MID + Vector2(12, 0))
	pen.line(MID - Vector2(0, 12), MID + Vector2(0, 12))
	pen.arc(MID, RIM * .5, 0, TAU, 48)
	pen.flush(on, Color(GREEN, .7), 1, 2.4)
	for contact in see.contacts:
		var at := MID + Faces.threat(contact) * RIM
		if contact.kind == Picture.MISSILE:
			if fposmod(see.now, .3) < .2:
				on.draw_circle(at, 17, Color(RED, .35))
				pen.text(at + Vector2(0, 10), "M", 21, .5)
				pen.arc(at, 18, 0, TAU, 24)
				pen.flush(on, RED, 1, 3.6)
		elif contact.kind == Picture.HOSTILE and contact.speed > 0:
			pen.text(at + Vector2(0, 11), Faces.CODES.get(contact.label.get_slice(" ", 0), "U"), 22, .5)
			pen.path([at + Vector2(-12, -14), at + Vector2(0, -24), at + Vector2(12, -14)])
			if contact.hunting:
				pen.path([at + Vector2(0, -36), at + Vector2(34, 0), at + Vector2(0, 34), at + Vector2(-34, 0)], true)
			pen.flush(on, AMBER if contact.hunting else GREEN, 1, 3.2)
	var stocked := see.flares >= 0
	for row in [["CHF", see.chaff if stocked else 120, 30], ["FLR", see.flares if stocked else 60, 56]]:
		pen.text(Vector2(384, row[2]), row[0], 19)
		pen.text(Vector2(498, row[2]), str(row[1]), 21, 1)
		pen.flush(on, AMBER if row[1] < 4 else GREEN, 1, 3)
	pen.text(Vector2(14, 30), ["QUIET", "LOCK", "LAUNCH"][see.warning], 21)
	pen.flush(on, RED if see.warning else GREEN, 1, 3)
	_blocks(on, pen, see)


static func _ring(on: Control, pen: Stroke, see: Picture) -> void:
	for i in 72:
		var way := Vector2.UP.rotated(i * TAU / 72 - see.heading)
		pen.line(MID + way * RIM, MID + way * (RIM - (13 if i % 2 == 0 else 7)))
	pen.flush(on, GREEN, 1, 2.4)
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12 - see.heading)
		pen.text(MID + way * (RIM - 30) + Vector2(0, 8), "NESW"[i / 3] if i % 3 == 0 else str(i * 3), 20 if i % 3 == 0 else 15, .5)
	pen.path([MID + Vector2(-9, -RIM - 18), MID + Vector2(0, -RIM - 3), MID + Vector2(9, -RIM - 18)], true)
	pen.flush(on, GREEN, 1, 2.8)


static func _plane(on: Control, pen: Stroke) -> void:
	for run in [[Vector2(0, -18), Vector2(0, 16)], [Vector2(-15, 1), Vector2(15, 1)], [Vector2(-7, 14), Vector2(7, 14)]]:
		pen.line(MID + run[0], MID + run[1])
	pen.flush(on, WHITE, 1, 3.4)


# A pointer outside the rose, with its tail on the far side.
static func _arrow(on: Control, see: Picture, to: Vector2, color: Color) -> void:
	var way := Vector2.UP.rotated(_bearing(see, to) - see.heading)
	var side := way.orthogonal() * 8
	on.draw_colored_polygon([MID + way * (RIM + 22), MID + way * (RIM + 4) + side, MID + way * (RIM + 4) - side], color)
	on.draw_line(MID - way * (RIM + 4), MID - way * (RIM + 20), color, 5, true)


## The middle of the nearest runway stands in for the TACAN station.
static func nearest(see: Picture) -> Vector2:
	var own := Vector2(see.position.x, see.position.z)
	var home := Vector2.INF
	for strip in see.nav.runways():
		var middle: Vector2 = (strip[0] + strip[1]) * .5
		if home == Vector2.INF or middle.distance_to(own) < home.distance_to(own):
			home = middle
	return home


## Bearing, distance and time to a point: "047/12.4" and "01:32".
static func steering(see: Picture, to: Vector2) -> Array[String]:
	var away := to.distance_to(Vector2(see.position.x, see.position.z))
	var seconds := roundi(away / maxf(see.speed, 30))
	return ["%03d/%s" % [degrees(_bearing(see, to)), range_text(away)], "%02d:%02d" % [mini(seconds / 60, 99), seconds % 60]]


# TACAN at the lower left, the steerpoint at the lower right.
static func _blocks(on: Control, pen: Stroke, see: Picture) -> void:
	var home := nearest(see)
	pen.text(Vector2(14, 420), "TCN 112X" if home != Vector2.INF else "TCN OFF", 18)
	if home != Vector2.INF:
		var lines := steering(see, home)
		pen.text(Vector2(14, 443), lines[0], 18)
		pen.text(Vector2(14, 466), lines[1], 18)
	pen.flush(on, GREEN, 1, 2.8)
	if see.nav.guidance and not see.nav.route.is_empty():
		var lines := steering(see, see.nav.route[0])
		pen.text(Vector2(460, 420), "STR " + see.nav.guidance.get_slice(" ", 0), 18, 1)
		pen.text(Vector2(460, 443), lines[0], 18, 1)
		pen.text(Vector2(460, 466), lines[1], 18, 1)
		pen.flush(on, CYAN, 1, 2.8)
