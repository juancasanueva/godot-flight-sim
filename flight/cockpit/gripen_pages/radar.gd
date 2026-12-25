extends "res://flight/cockpit/gripen_pages/signs.gd"
## RDR: height over range in the strip on top, the sector of the radar below it with the shore in
## its echo, and the track that the pilot has chosen between them.
const STRIP := Rect2(42, 26, 436, 136)
const CEILING := 60000.0 # Feet at the top of the strip.
const APEX := Vector2(256, 664)
const RIM := 392.0 # Pixels to the selected range.
const HALF_WIDE := 222.0
const FOOT := 108.0 # The sides end this far above the apex.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	_mask(on)
	_net(on, pen, see)
	_profile(on, pen, see)
	if not see.nav.radar:
		Marks.plaque(on, Vector2(256, 420), "RADAR STBY", 26, CAPTION, true)
	else:
		var reach := see.nav.km * 1000.0
		for contact in see.contacts:
			var at := place_of(contact, reach)
			if at != Vector2.INF:
				track(on, pen, see, contact, at)
		var turn := sin(see.now * 1.7) * 1.05
		pen.line(APEX, APEX + Vector2.UP.rotated(turn) * minf(RIM, HALF_WIDE / maxf(absf(sin(turn)), .01)))
		pen.flush(on, Color(LIME, .35), 1, 2)
	horizon(on, pen, see, Vector2(256, 492), HALF_WIDE)
	_words(on, pen, see)


## Where the sector shows a contact, or Vector2.INF when the radar does not see it.
static func place_of(contact: Picture.Contact, reach: float) -> Vector2:
	var at := Vector2.UP.rotated(contact.bearing) * contact.distance / reach * RIM
	if absf(contact.bearing) > PI / 2 or at.length() > RIM - 8 or absf(at.x) > HALF_WIDE - 8 or -at.y < absf(at.x) * FOOT / HALF_WIDE:
		return Vector2.INF
	return APEX + at


## Outline of the sector, from its left foot over the arc to the right one and back to the apex.
static func sector() -> PackedVector2Array:
	var shape := PackedVector2Array([APEX + Vector2(-HALF_WIDE, -FOOT)])
	var half := asin(HALF_WIDE / RIM)
	for i in 41:
		shape.append(APEX + Vector2.UP.rotated(lerpf(-half, half, i / 40.0)) * RIM)
	shape.append(APEX + Vector2(HALF_WIDE, -FOOT))
	shape.append(APEX)
	return shape


# Black around the sector, over the picture of the ground.
static func _mask(on: Control) -> void:
	var shape := sector()
	for s in 2:
		var part := PackedVector2Array([Vector2(256, 0), Vector2(s * 512, 0), Vector2(s * 512, TALL), Vector2(256, TALL), APEX])
		var edge := shape.slice(0, 22) if s == 0 else shape.slice(21, 43)
		if s == 1:
			edge.reverse()
		part.append_array(edge)
		on.draw_colored_polygon(part, NIGHT)


static func _net(on: Control, pen: Stroke, see: Picture) -> void:
	pen.path(sector(), true)
	for part: float in [.5]:
		pen.arc(APEX, RIM * part, -PI / 2 - 1.1, -PI / 2 + 1.1, 48)
	var half := asin(HALF_WIDE / RIM)
	pen.arc(APEX, RIM + 18, -PI / 2 - half, -PI / 2 + half, 48)
	pen.flush(on, WHITE, 1, 2.4)
	for i in 36:
		var turn := wrapf(i * TAU / 36 - see.heading, -PI, PI)
		if absf(turn) > half:
			continue
		var way := Vector2.UP.rotated(turn)
		pen.line(APEX + way * (RIM + 18), APEX + way * (RIM + 26))
		if i % 2 == 0:
			pen.text(APEX + way * (RIM + 38) + Vector2(0, 7), "%02d" % i, 14, .5)
	pen.path([Vector2(249, APEX.y - RIM - 4), Vector2(256, APEX.y - RIM - 17), Vector2(263, APEX.y - RIM - 4)])
	for side: int in [-1, 1]:
		pen.text(APEX + Vector2(side * 198, -88), str(snappedf(see.nav.km * .5, .1)).trim_suffix(".0"), 14, .5)
	pen.flush(on, WHITE, 1, 2.6)


static func _profile(on: Control, pen: Stroke, see: Picture) -> void:
	on.draw_rect(STRIP, GROUND.darkened(.12))
	pen.box(STRIP)
	pen.line(Vector2(STRIP.position.x, STRIP.end.y), Vector2(STRIP.position.x + 30, STRIP.position.y))
	pen.line(STRIP.get_center() - Vector2(0, STRIP.size.y * .5), STRIP.get_center() + Vector2(0, STRIP.size.y * .5))
	pen.flush(on, Color(WHITE, .8), 1, 2)
	var reach := see.nav.km * 1000.0
	if see.reach > 0:
		# How far the chosen missile goes, and from where it does not miss.
		for part: float in [.62, 1.0]:
			var x := STRIP.position.x + STRIP.size.x * see.reach * part / reach
			if x < STRIP.end.x - 2:
				pen.line(Vector2(x, STRIP.position.y), Vector2(x, STRIP.end.y))
				for i in 6:
					var y := STRIP.position.y + (i + .5) * STRIP.size.y / 6
					pen.line(Vector2(x - 5, y), Vector2(x + 5, y))
		pen.flush(on, LIME if see.shoot else WHITE, 1, 2.4)
	var level := func(feet: float) -> float: return STRIP.end.y - clampf(feet / CEILING, 0, 1) * STRIP.size.y
	var mine: float = level.call(see.panel.altitude_ft)
	pen.path([Vector2(STRIP.position.x - 12, mine - 7), Vector2(STRIP.position.x - 1, mine), Vector2(STRIP.position.x - 12, mine + 7)], true)
	pen.flush(on, LIME, 1, 2.8)
	pen.text(Vector2(STRIP.position.x - 1, STRIP.position.y - 4), "60", 12)
	pen.flush(on, WHITE, 1, 2.4)
	if not see.nav.radar:
		return
	for contact in see.contacts:
		if place_of(contact, reach) == Vector2.INF or contact.kind == Picture.MISSILE:
			continue
		var at := Vector2(STRIP.position.x + STRIP.size.x * contact.distance / reach, level.call(contact.place.y * 3.28084))
		var way := 1.0 if cos(contact.course - see.heading) > 0 else -1.0
		var ink: Color = {Picture.ALLY: LIME, Picture.TRAFFIC: WHITE}.get(contact.kind, SUN)
		at.y = minf(at.y, STRIP.end.y - 6)
		on.draw_colored_polygon([at + Vector2(way * 8, 0), at + Vector2(-way * 6, -6), at + Vector2(-way * 6, 6)], ALARM if contact.locked else ink)
		pen.line(at, at + Vector2(way * 26, 0))
		pen.flush(on, ALARM if contact.locked else ink, 1, 2.2)


static func _words(on: Control, pen: Stroke, see: Picture) -> void:
	var way := steering(see)
	pen.text(Vector2(70, 190), way[0] if way[0] else "NO WP", 15)
	pen.text(Vector2(56, 214), "R " + (way[1] if way[0] else "--"), 17)
	pen.flush(on, WHITE, 1, 2.8)
	Marks.plaque(on, Vector2(66, 240), str(see.nav.km), 13, WHITE, true)
	var lines := ["NO TRACK", "", ""]
	if see.target:
		lines = [see.target.label.get_slice(" ", 0) + "  " + range_text(see.target.distance) + " KM", "%d KT  %03d'" % [roundi(see.target.speed * 1.94384), degrees(see.target.course)],
			"%d FT  VC %d" % [roundi(see.target.place.y * 3.28084), see.closure(see.target)]]
	for i in 3:
		pen.text(Vector2(196, 181 + i * 18), lines[i], 13)
	pen.flush(on, WHITE if see.target else Color(WHITE, .6), 1, 2.6)
	var seconds := see.impact()
	if seconds >= 0:
		Marks.plaque(on, Vector2(420, 214), "TTI %02d" % ceili(seconds), 17, ALARM, true)
	elif see.shoot and Marks.flash(see):
		Marks.plaque(on, Vector2(420, 214), "SHOOT", 18, LIME, true)
	pen.text(Vector2(42, 650), "PARK" if see.systems.parked else ("A/A" if see.nav.armed else "NAV"), 24)
	pen.text(Vector2(472, 650), "STT" if see.target else ("TWS" if see.nav.radar else "OFF"), 24, 1)
	pen.flush(on, WHITE, 1, 3)
