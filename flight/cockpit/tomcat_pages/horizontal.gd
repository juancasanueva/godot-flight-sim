extends "res://flight/cockpit/viper_pages/look.gd"
## HSD on its navigation and its ECM setting. The tube is taller than wide: 512 by HIGH.
const Faces := preload("res://flight/cockpit/tomcat_faces.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const HIGH := 658.0
const MIDDLE := Vector2(256, 334)
const RIM := 196.0


static func navigation(on: Control, pen: Stroke, see: Picture) -> void:
	_rose(on, pen, see)
	var own := Vector2(see.position.x, see.position.z)
	var to := Vector2.INF
	if not see.nav.route.is_empty():
		to = see.nav.route[0]
	var home := Rose.nearest(see)
	var goal := to if to != Vector2.INF else home
	var course := see.heading
	if goal != Vector2.INF:
		course = atan2(goal.x - own.x, own.y - goal.y)
	# Course arrow with its broken shaft, and diamonds at both ends.
	var way := Vector2.UP.rotated(course - see.heading)
	pen.line(MIDDLE + way * 92, MIDDLE + way * (RIM - 22))
	pen.path([MIDDLE + way * (RIM - 48) + way.orthogonal() * 12, MIDDLE + way * (RIM - 22), MIDDLE + way * (RIM - 48) - way.orthogonal() * 12])
	pen.line(MIDDLE - way * 92, MIDDLE - way * (RIM - 22))
	for s in [-1, 1]:
		var at: Vector2 = MIDDLE + way * s * RIM
		pen.path([at + Vector2(0, -19), at + Vector2(15, 0), at + Vector2(0, 19), at + Vector2(-15, 0)], true)
	# Deviation: how far the flight path misses the course.
	var track := see.heading + atan2(see.path.x, -see.path.z)
	var miss := clampf(rad_to_deg(wrapf(course - track, -PI, PI)) * 6, -100, 100)
	for i in [-2, -1, 1, 2]:
		var dot: Vector2 = MIDDLE + way.orthogonal() * -i * 46
		pen.line(dot - way * 9, dot + way * 9)
	pen.line(MIDDLE + way.orthogonal() * -miss - way * 60, MIDDLE + way.orthogonal() * -miss + way * 60)
	pen.line(MIDDLE - Vector2(12, 0), MIDDLE + Vector2(12, 0))
	pen.line(MIDDLE - Vector2(0, 12), MIDDLE + Vector2(0, 12))
	if home != Vector2.INF:
		# The TACAN station: a caret outside the rose.
		var there := Vector2.UP.rotated(atan2(home.x - own.x, own.y - home.y) - see.heading)
		var at := MIDDLE + there * (RIM + 26)
		pen.path([at - there * 9 + there.orthogonal() * 10, at + there * 10, at - there * 9 - there.orthogonal() * 10], true)
	pen.flush(on, GREEN, 1, 3.4)
	pen.text(Vector2(22, 54), "RNG", 24)
	pen.text(Vector2(22, 88), "%05.1f" % minf(goal.distance_to(own) / 1852, 999) if goal != Vector2.INF else "---.-", 24)
	pen.text(Vector2(490, 54), "CRS", 24, 1)
	pen.text(Vector2(490, 88), "%03d" % degrees(course), 24, 1)
	pen.text(Vector2(22, 588), "%s" % ("DEST" if to != Vector2.INF else "TACAN"), 24)
	pen.text(Vector2(22, 622), see.nav.guidance.get_slice(" ", 0) if to != Vector2.INF else "112X", 24)
	pen.text(Vector2(490, 588), "TAS %04d" % roundi(see.speed * 1.94384), 24, 1)
	pen.text(Vector2(490, 622), "GS %04d" % roundi(see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384), 24, 1)
	pen.flush(on, GREEN, 1, 3.4)


static func threats(on: Control, pen: Stroke, see: Picture) -> void:
	_rose(on, pen, see)
	pen.arc(MIDDLE, 34, 0, TAU, 32)
	pen.flush(on, GREEN, 1, 2.8)
	for contact in see.contacts:
		var missile := contact.kind == Picture.MISSILE
		if not missile and (contact.kind != Picture.HOSTILE or contact.speed <= 0):
			continue
		# A strobe from the middle: solid for a missile, broken for a radar.
		var way := Vector2.UP.rotated(contact.bearing)
		var pieces := 1 if missile else 5
		for i in pieces:
			pen.line(MIDDLE + way * lerpf(38, 150, float(i) / pieces), MIDDLE + way * lerpf(38, 150, (i + (.6 if pieces > 1 else 1.0)) / pieces))
		pen.text(MIDDLE + way * 168 + Vector2(0, 13), "M" if missile else Faces.CODES.get(contact.label.get_slice(" ", 0), "U"), 27, .5)
		if contact.hunting:
			pen.arc(MIDDLE + way * 168, 27, 0, TAU, 24)
		pen.flush(on, WHITE if missile or contact.hunting else GREEN, 1, 5 if missile and fposmod(see.now, .3) < .2 else 3.4)
	pen.text(Vector2(22, 54), "ECM", 26)
	pen.text(Vector2(490, 54), ["", "LOCK", "LAUNCH"][see.warning], 26, 1)
	var stocked := see.flares >= 0
	pen.text(Vector2(22, 622), "CHF %02d" % (see.chaff if stocked else 60), 26)
	pen.text(Vector2(490, 622), "FLR %02d" % (see.flares if stocked else 30), 26, 1)
	pen.flush(on, GREEN, 1, 3.6)


static func _rose(on: Control, pen: Stroke, see: Picture) -> void:
	for i in 72:
		var way := Vector2.UP.rotated(i * TAU / 72 - see.heading)
		pen.line(MIDDLE + way * (RIM + 8), MIDDLE + way * (RIM - (12 if i % 2 == 0 else 5)))
	pen.flush(on, GREEN, 1, 3)
	for i in 12:
		var turn := i * TAU / 12 - see.heading
		on.draw_set_transform(MIDDLE + Vector2.UP.rotated(turn) * (RIM - 32), turn)
		pen.text(Vector2(0, 10), "NESW"[i / 3] if i % 3 == 0 else str(i * 3), 20, .5)
		pen.flush(on, GREEN, 1, 3)
	on.draw_set_transform(Vector2.ZERO)
	pen.path([MIDDLE + Vector2(-11, -RIM - 34), MIDDLE + Vector2(0, -RIM - 14), MIDDLE + Vector2(11, -RIM - 34)])
	pen.line(MIDDLE + Vector2(0, -RIM - 14), MIDDLE + Vector2(0, -RIM + 4))
	pen.flush(on, GREEN, 1, 3.4)
