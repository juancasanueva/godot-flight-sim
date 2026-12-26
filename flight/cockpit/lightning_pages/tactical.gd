extends "res://flight/cockpit/lightning_pages/signs.gd"
## TSD: everything the sensors have fused around the jet, heading up; TSD-1 on black and TSD-2 over the
## chart. ASR: what the radar alone sees ahead.
const Faces := preload("res://flight/cockpit/viper_faces.gd")
const BEAM := .61 # Half the width of the radar's search, radians.


static func here(room: Vector2) -> Vector2:
	return Vector2(room.x * .5, room.y * .74)


## Pixels to the selected range.
static func reach(room: Vector2) -> float:
	return here(room).y - 84


static func show(on: Control, pen: Stroke, see: Picture, room: Vector2, chart: bool) -> void:
	var own := here(room)
	var rim := reach(room)
	if chart:
		on.draw_rect(Rect2(Vector2.ZERO, room), Color(0, .015, .03, .30))
	_rings(on, pen, see, room)
	_places(on, pen, see, room)
	_route(on, pen, see, own, rim)
	if see.nav.radar:
		_beam(on, pen, own, rim)
		for contact in see.contacts:
			_track(on, pen, see, contact, own, rim, room)
	else:
		pen.text(own - Vector2(0, rim * .5), "SENSORS STBY", 22, .5)
		pen.flush(on, YELLOW, 1, 3)
	planform(pen, own, 21, false)
	pen.flush(on, AQUA, 1, 2.8)
	title(on, pen, see, "TSD-2" if chart else "TSD-1")
	_heading(on, pen, see, Vector2(own.x, 34))
	scale(on, pen, see)
	_words(on, pen, see, room)


## A small window: the scope alone.
static func mini(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var own := Vector2(room.x * .5, room.y * .62)
	var rim := room.y * .56
	for part in [1.0, .5]:
		pen.arc(own, rim * part, 0, TAU, 60)
	pen.flush(on, GREY, 1, 2.2)
	_route(on, pen, see, own, rim)
	if see.nav.radar:
		for contact in see.contacts:
			_track(on, pen, see, contact, own, rim, room, .7)
	planform(pen, own, 13, false)
	pen.flush(on, AQUA, 1, 2.4)
	pen.text(Vector2(12, 26), str(see.nav.km), 15)
	pen.flush(on, AQUA, 1, 2.6)


## The range with its two arrows at the left edge: a key.
static func scale(on: Control, pen: Stroke, see: Picture) -> void:
	for side: int in [-1, 1]:
		var at := Vector2(30, 150 + side * 32)
		on.draw_colored_polygon([at + Vector2(-13, -side * 9), at + Vector2(13, -side * 9), at + Vector2(0, side * 11)], AQUA)
	pen.text(Vector2(30, 158), str(see.nav.km), 17, .5)
	pen.flush(on, AQUA, 1, 3)


static func _heading(on: Control, pen: Stroke, see: Picture, at: Vector2) -> void:
	pen.box(Rect2(at - Vector2(31, 17), Vector2(62, 31)))
	pen.path([at + Vector2(-7, 15), at + Vector2(0, 26), at + Vector2(7, 15)])
	pen.text(at + Vector2(0, 8), "%03d" % degrees(see.heading), 20, .5)
	pen.flush(on, PALE, 1, 3)


static func _rings(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var own := here(room)
	var rim := reach(room)
	for part in [1.0, 2 / 3.0, 1 / 3.0]:
		pen.arc(own, rim * part, 0, TAU, 96)
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		pen.line(own + way * rim, own + way * (rim - (15 if i % 3 == 0 else 8)))
	pen.flush(on, GREY, 1, 2.2)
	for i in 12:
		var spot := own + Vector2.UP.rotated(i * TAU / 12 - see.heading) * (rim - 28) + Vector2(0, 7)
		if absf(spot.x - room.x * .5) < room.x * .5 - 14: # The edge of the window would cut it.
			pen.text(spot, "NESW"[i / 3] if i % 3 == 0 else str(i * 3), 16, .5)
	pen.flush(on, PALE, 1, 2.7)
	for part in [2 / 3.0, 1 / 3.0]: # The arrows tell the outer one.
		var spot: Vector2 = own + Vector2.UP.rotated(.52) * rim * part
		Shapes.plaque(on, spot, String.num(see.nav.km * part, 1).trim_suffix(".0"), 14, GREY.lightened(.3))


# What the radar looks at.
static func _beam(on: Control, pen: Stroke, own: Vector2, rim: float) -> void:
	for side: int in [-1, 1]:
		var way := Vector2.UP.rotated(side * BEAM)
		pen.line(own + way * 26, own + way * rim)
	pen.flush(on, Color(LIME, .55), 1, 2.2)


static func _places(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var own := here(room)
	var rim := reach(room)
	for strip in see.nav.runways():
		on.draw_line(project(strip[0], see, own, rim), project(strip[1], see, own, rim), PALE, 4, true)
	var named := see.nav.places()
	var taken: Array[Rect2] = [Rect2(own.x - 60, 0, 120, 70), Rect2(0, 0, 130, 210)]
	for name_: String in named:
		var at := project(named[name_], see, own, rim)
		if not Rect2(16, 70, room.x - 32, room.y - 90).has_point(at):
			continue
		pen.arc(at, 6, 0, TAU, 14)
		pen.flush(on, LIME, 1, 2.6)
		var words := Rect2(at + Vector2(8, -26), Vector2(Stroke.width(name_, 14) + 12, 24))
		if words.end.x > room.x - 6 or taken.any(func(other: Rect2) -> bool: return other.intersects(words)):
			continue
		taken.append(words)
		Shapes.plaque(on, words.get_center(), name_, 14, Color(LIME, .9))


static func _route(on: Control, pen: Stroke, see: Picture, own: Vector2, rim: float) -> void:
	var last := own
	for i in see.nav.route.size():
		var at := project(see.nav.route[i], see, own, rim)
		var way := (at - last).normalized()
		if at.distance_to(last) > 34:
			pen.line(last + way * (24 if i == 0 else 10), at - way * 10)
		pen.path([at + Vector2(0, -10), at + Vector2(10, 0), at + Vector2(0, 10), at + Vector2(-10, 0)], true)
		pen.text(at + Vector2(15, 6), str(i + 1), 15)
		last = at
	pen.flush(on, PURPLE, 1, 2.8)


static func tone_of(contact: Picture.Contact) -> Color:
	return [PALE, LIME, RED, YELLOW, RED][contact.kind]


# Friends are round, enemies pointed, what stands on the ground is square. The line shows the course.
static func _track(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact, own: Vector2, rim: float, room: Vector2, size := 1.0) -> void:
	var at := project(Vector2(contact.place.x, contact.place.z), see, own, rim)
	var tone := tone_of(contact)
	var turn := contact.course - see.heading
	var way := Vector2.UP.rotated(turn)
	var frame := Rect2(Vector2(14, 66), room - Vector2(28, 80)) if size == 1 else Rect2(Vector2.ONE * 8, room - Vector2.ONE * 16)
	if not frame.has_point(at):
		if contact.kind == Picture.HOSTILE: # Parked at the edge.
			var edge := (own + (at - own).normalized() * rim).clamp(frame.position, frame.end)
			aircraft(on, edge, (at - own).angle() + PI / 2, 12 * size, tone)
		return
	match contact.kind:
		Picture.MISSILE:
			if flash(see, .3):
				pen.line(at, own)
				pen.flush(on, Color(RED, .6), 1, 2.4)
				aircraft(on, at, turn, 13 * size, RED)
			return
		Picture.TRAFFIC:
			pen.arc(at, 5 * size, 0, TAU, 12)
			pen.line(at + way * 5 * size, at + way * 14 * size)
		Picture.ALLY:
			pen.arc(at, 10 * size, 0, TAU, 20)
			pen.line(at + way * 10 * size, at + way * 30 * size)
		Picture.SURFACE:
			pen.box(Rect2(at - Vector2.ONE * 9 * size, Vector2.ONE * 18 * size))
			on.draw_circle(at, 3 * size, tone, true, -1, true)
		_:
			if contact.hunting:
				var wide := THREAT * rim / (see.nav.km * 1000.0)
				on.draw_circle(at, wide, Color(RED, .13), true, -1, true)
				pen.arc(at, wide, 0, TAU, 40)
			pen.path([at + Vector2(-11, 8) * size, at + Vector2(0, -11) * size, at + Vector2(11, 8) * size], true)
			pen.line(at, at + way * 36 * size)
	pen.flush(on, tone, 1, 2.8)
	if contact.locked:
		pen.arc(at, 21 * size, 0, TAU, 28)
		pen.flush(on, PALE, 1, 2.8)


static func _words(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	if see.nav.guidance and not see.nav.route.is_empty():
		var lines := Rose.steering(see, see.nav.route[0])
		legend(pen, Vector2(room.x - 14, 28), ["STPT " + see.nav.guidance.get_slice(" ", 0), lines[0], lines[1]], 1, 15)
		pen.flush(on, PURPLE, 1, 2.8)
	else:
		var home := Vector2(see.position.x, see.position.z)
		legend(pen, Vector2(room.x - 14, 28), ["BULL", "%03d/%s" % [degrees(atan2(home.x, -home.y)), range_text(home.length())]], 1, 15)
		pen.flush(on, LIME, 1, 2.8)
	legend(pen, Vector2(14, room.y - 40), ["GS %d" % ground_speed(see), clock(see)], 0, 14)
	pen.flush(on, PALE, 1, 2.7)
	if see.target:
		target_box(on, pen, see, Rect2(room.x - 176, room.y - 118, 164, 104))


## What the sensors know about the target.
static func target_box(on: Control, pen: Stroke, see: Picture, box: Rect2) -> void:
	var target := see.target
	on.draw_rect(box, Color(NIGHT, .9))
	pen.box(box)
	pen.flush(on, PALE, 1, 2.2)
	legend(pen, box.position + Vector2(10, 23), [target.label.get_slice(" ", 0), "%03d/%s" % [degrees(target.bearing + see.heading), range_text(target.distance)],
		"ALT %d" % (roundi(target.place.y * .0328084) * 100), "VC %d" % see.closure(target)], 0, 14)
	pen.flush(on, RED, 1, 2.8)


# --- ASR --------------------------------------------------------------------------------------

const WIDE := .87 # Half the angle that the radar can look aside, radians.


static func radar(on: Control, pen: Stroke, see: Picture, room: Vector2, small := false) -> void:
	var foot := Vector2(room.x * .5, room.y - (22.0 if small else 62.0))
	var rim := minf(foot.y - (16.0 if small else 92.0), room.x * .5 / sin(WIDE) - 8)
	for part in [1.0, 2 / 3.0, 1 / 3.0]:
		pen.arc(foot, rim * part, -PI / 2 - WIDE, -PI / 2 + WIDE, 48)
	for side: int in [-1, 0, 1]:
		pen.line(foot, foot + Vector2.UP.rotated(side * WIDE) * rim)
	pen.flush(on, GREY, 1, 2.2)
	if not see.nav.radar:
		pen.text(foot - Vector2(0, rim * .5), "RDR STBY", 16 if small else 24, .5)
		pen.flush(on, YELLOW, 1, 3)
	else:
		# The beam goes from side to side.
		var beam := sin(see.now * 2.2) * WIDE
		var fan := PackedVector2Array([foot])
		for i in 9:
			fan.append(foot + Vector2.UP.rotated(beam + (i - 4) * .018) * rim)
		on.draw_colored_polygon(fan, Color(LIME, .16))
		for contact in see.contacts:
			if absf(contact.bearing) > WIDE or contact.distance > see.nav.km * 1000.0 or contact.kind == Picture.MISSILE:
				continue
			var at := foot + Vector2.UP.rotated(contact.bearing) * contact.distance / (see.nav.km * 1000.0) * rim
			var size := .7 if small else 1.0
			on.draw_rect(Rect2(at - Vector2(9, 3) * size, Vector2(18, 6) * size), tone_of(contact))
			if contact.locked:
				pen.arc(at, 19 * size, 0, TAU, 24)
				pen.flush(on, PALE, 1, 2.8)
			if not small and contact.kind != Picture.TRAFFIC:
				pen.text(at + Vector2(0, 26), str(roundi(contact.place.y * .00328084)), 13, .5)
				pen.flush(on, tone_of(contact), 1, 2.6)
	if small:
		return
	for part in [1.0, 2 / 3.0, 1 / 3.0]:
		var spot: Vector2 = foot + Vector2.UP.rotated(WIDE * .8) * rim * part
		Shapes.plaque(on, spot, String.num(see.nav.km * part, 1).trim_suffix(".0"), 14, GREY.lightened(.3))
	title(on, pen, see, "ASR")
	scale(on, pen, see)
	legend(pen, Vector2(room.x - 14, 28), ["MODE", "AIR" if see.weapon.begins_with("AIM") or see.weapon == "GUN" else "SURF"], 1, 15)
	pen.flush(on, LIME, 1, 2.8)
	if see.reach > 0:
		# Reach of the missile, as far as the scope shows it.
		var share := minf(see.reach / (see.nav.km * 1000.0), 1)
		pen.arc(foot, rim * share, -PI / 2 - .3, -PI / 2 + .3, 20)
		pen.flush(on, YELLOW, 1, 3)
	if see.target:
		target_box(on, pen, see, Rect2(room.x - 176, 74, 164, 104))


# --- TWD --------------------------------------------------------------------------------------

## Who listens and who aims at the jet, on a rose that turns with it.
static func threats(on: Control, pen: Stroke, see: Picture, room: Vector2, small := false) -> void:
	var mid := room * .5 + Vector2(0, 0 if small else 16)
	var rim := minf(room.x * .5 - (24 if small else 46), room.y * .5 - (12 if small else 76))
	for part in [1.0, .6, .15]:
		pen.arc(mid, rim * part, 0, TAU, 72)
	for i in 4:
		var way := Vector2.UP.rotated(i * TAU / 4)
		pen.line(mid + way * rim * .15, mid + way * rim)
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		pen.line(mid + way * rim, mid + way * (rim + (3 if small else 9)))
	pen.flush(on, GREY, 1, 2.2)
	if not small:
		for i in 4:
			pen.text(mid + Vector2.UP.rotated(i * TAU / 4 - see.heading) * (rim + 22) + Vector2(0, 7), "NESW"[i], 15, .5)
		pen.flush(on, PALE, 1, 2.7)
	planform(pen, mid, 9 if small else 17, false)
	pen.flush(on, AQUA, 1, 2.4)
	for contact in see.contacts:
		var at: Vector2 = mid + Faces.threat(contact) * rim
		if contact.kind == Picture.MISSILE:
			if flash(see, .3):
				pen.line(mid, at)
				pen.text(at + Vector2(0, 8), "M", 17, .5)
				pen.arc(at, 16, 0, TAU, 24)
				pen.flush(on, RED, 1, 3.4)
		elif contact.kind == Picture.HOSTILE and contact.speed > 0:
			var side := 9.0 if small else 13.0
			pen.box(Rect2(at - Vector2.ONE * side, Vector2.ONE * side * 2))
			pen.path([at + Vector2(-side, side + 6), at + Vector2(0, side), at + Vector2(side, side + 6)])
			if not small:
				pen.text(at + Vector2(0, 7), Faces.CODES.get(contact.label.get_slice(" ", 0), "U"), 14, .5)
			pen.flush(on, RED if contact.hunting else YELLOW, 1, 2.8)
			if contact.hunting:
				pen.line(at + (mid - at).normalized() * side * 1.4, mid)
				pen.flush(on, Color(RED, .6), 1, 2.2)
	if small:
		return
	title(on, pen, see, "TWD")
	pen.text(Vector2(room.x * .5, 34), ["QUIET", "TRACKED", "MISSILE"][see.warning], 20, .5)
	pen.flush(on, RED if see.warning > 1 else (YELLOW if see.warning else LIME), 1, 3.1)
	var stocked := see.flares >= 0
	legend(pen, Vector2(room.x - 14, 28), ["CHAFF %d" % (see.chaff if stocked else 60), "FLARE %d" % (see.flares if stocked else 60)], 1, 15)
	pen.flush(on, LIME, 1, 2.8)
	legend(pen, Vector2(14, room.y - 40), ["EMCON", "ACTIVE" if see.nav.radar else "SILENT"], 0, 14)
	pen.flush(on, LIME, 1, 2.8)
