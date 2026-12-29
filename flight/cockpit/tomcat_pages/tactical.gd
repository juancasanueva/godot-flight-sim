extends "res://flight/cockpit/viper_pages/look.gd"
## HSD with the picture of the back seat's tactical display: the jet at the bottom, and the
## tracks of the radar ahead of it, north at any side.
const HOME := Vector2(256, 566)
const DEEP := 480.0 # Pixels to the edge of the range scale.
const FAN := deg_to_rad(65) # What the antenna sweeps to each side.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var reach := see.nav.km * 1000.0
	pen.line(HOME + Vector2(-11, 8), HOME)
	pen.line(HOME + Vector2(11, 8), HOME)
	pen.flush(on, WHITE, 1, 4)
	if not see.nav.radar:
		pen.text(Vector2(256, 300), "AWG-9", 32, .5)
		pen.text(Vector2(256, 350), "STANDBY", 32, .5)
		pen.flush(on, GREEN, 1, 4)
		return
	# Edges of the search and the antenna between them.
	for s in [-1, 1]:
		var way := Vector2.UP.rotated(FAN * s * .55)
		pen.line(HOME + way * 26, HOME + way * 150)
		pen.line(HOME + way * 300, HOME + way * 430)
	pen.flush(on, Color(GREEN, .75), 1, 2.8)
	var beam := Vector2.UP.rotated(lerpf(-FAN, FAN, pingpong(see.now / 2, 1)) * .55)
	on.draw_line(HOME + beam * 26, HOME + beam * DEEP, Color(GREEN, .2), 7, true)
	_horizon(on, pen, see)
	for point in see.nav.route:
		var at := _place(point, see, reach)
		if at != Vector2.INF:
			pen.line(at - Vector2(9, 9), at + Vector2(9, 9))
			pen.line(at - Vector2(9, -9), at + Vector2(9, -9))
	pen.flush(on, GREEN, 1, 3)
	for contact in see.contacts:
		var at := _place(Vector2(contact.place.x, contact.place.z), see, reach)
		if at != Vector2.INF:
			_track(on, pen, see, contact, at)
	_figures(on, pen, see)


static func _place(point: Vector2, see: Picture, reach: float) -> Vector2:
	var off := (point - Vector2(see.position.x, see.position.z)).rotated(-see.heading) / reach * DEEP
	var at := HOME + off
	return at if off.length() < DEEP and Rect2(10, 60, 492, 560).has_point(at) else Vector2.INF


# Friends wear a dome above their dot, foes a peak and unknown jets a box; the line shows
# where they are going, the digit at the left their height in thousands of feet.
static func _track(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact, at: Vector2) -> void:
	on.draw_circle(at, 4.5 if contact.kind != Picture.MISSILE else 7.5, WHITE, true, -1, true)
	match contact.kind:
		Picture.ALLY: pen.arc(at, 14, PI, TAU, 12)
		Picture.HOSTILE: pen.path([at + Vector2(-14, 0), at + Vector2(0, -17), at + Vector2(14, 0)])
		Picture.TRAFFIC: pen.path([at + Vector2(-12, 0), at + Vector2(-12, -13), at + Vector2(12, -13), at + Vector2(12, 0)])
		Picture.SURFACE: pen.path([at + Vector2(-12, 0), at + Vector2(-12, 12), at + Vector2(12, 12), at + Vector2(12, 0)])
	if contact.kind != Picture.SURFACE:
		var way := Vector2.UP.rotated(contact.course - see.heading)
		pen.line(at, at + way * (44 if contact.locked else 26))
	if contact.kind != Picture.MISSILE and contact.kind != Picture.SURFACE:
		pen.text(at + Vector2(-19, 8), str(clampi(roundi(contact.place.y * .00328084), 0, 99)), 17, 1)
	if contact.locked:
		pen.arc(at, 25, 0, TAU, 24)
	pen.flush(on, WHITE if contact.locked or contact.kind == Picture.MISSILE else GREEN, 1, 3.6)


static func _horizon(on: Control, pen: Stroke, see: Picture) -> void:
	var at := Vector2(256, 318 + clampf(rad_to_deg(see.panel.pitch) * 3, -120, 120))
	var way := Vector2.RIGHT.rotated(see.panel.bank)
	for s in [-1, 1]:
		pen.line(at + way * s * 30, at + way * s * 120)
	pen.flush(on, Color(GREEN, .7), 1, 2.8)


static func _figures(on: Control, pen: Stroke, see: Picture) -> void:
	pen.text(Vector2(18, 50), "MH %03d" % degrees(see.heading), 22)
	pen.text(Vector2(494, 50), "RNG %d" % see.nav.km, 22, 1)
	if see.target:
		var target := see.target
		pen.text(Vector2(18, 84), "VC %+d" % see.closure(target), 22)
		pen.text(Vector2(494, 84), "RA %s" % range_text(target.distance), 22, 1)
		pen.text(Vector2(256, 640), target.label.get_slice(" ", 0), 24, .5)
	for item in see.weapons:
		if item.selected and see.weapon and item.count >= 0:
			pen.text(Vector2(18, 640), "%s %d" % [{"GUN": "G", "AIM-9X": "SW", "AIM-120": "PH", "AGM-65": "AG"}.get(see.weapon, "AG"), item.count], 24)
	var seconds := see.impact()
	if seconds >= 0:
		pen.text(Vector2(494, 640), "TTI %02d" % ceili(seconds), 24, 1)
	pen.flush(on, GREEN, 1, 3.4)
