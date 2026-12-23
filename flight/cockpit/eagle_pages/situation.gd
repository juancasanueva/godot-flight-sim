extends "res://flight/cockpit/strike_pages/chart.gd"
## SIT-P: everything that the sensors know in one picture: the chart, the sweep of the
## radar, every contact with its height, and the reach of the selected missile.
const SELF := Vector2(256, 340)
const FAR := 270.0 # Pixels to the selected range.
const SWEEP := PI / 3 # Half of the radar's sweep.


static func lay(chart: Control, see: Picture) -> void:
	place(chart, see, SELF, FAR)


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var unit := FAR / (see.nav.km * 1000.0)
	on.draw_rect(Rect2(0, 0, SIZE, SIZE), Color(.01, .03, .08, .45))
	if see.nav.radar:
		var fan := PackedVector2Array([SELF])
		for i in 25:
			fan.append(SELF + Vector2.UP.rotated(lerpf(-SWEEP, SWEEP, i / 24.0)) * FAR)
		on.draw_colored_polygon(fan, Color(CYAN, .09))
		var beam := Vector2.UP.rotated(lerpf(-SWEEP, SWEEP, pingpong(see.now * .8, 1)))
		on.draw_line(SELF, SELF + beam * FAR, Color(CYAN, .35), 5)
	for i in range(1, 5):
		pen.arc(SELF, FAR * i / 4, 0, TAU, 72)
	pen.flush(on, Color(WHITE, .32), 1, 1.8)
	for strip in see.nav.runways():
		on.draw_line(project(strip[0], see, SELF, FAR), project(strip[1], see, SELF, FAR), WHITE, 4, true)
	var last := SELF
	for i in see.nav.route.size():
		var at := project(see.nav.route[i], see, SELF, FAR)
		pen.line(last, at)
		pen.arc(at, 9, 0, TAU, 16)
		pen.text(at + Vector2(13, -8), str(i + 1), 16)
		last = at
	pen.flush(on, WHITE, 1, 3)
	if see.reach > 0:
		pen.arc(SELF, minf(see.reach * unit, 500), -PI / 2 - .5, -PI / 2 + .5, 24)
		pen.flush(on, AMBER, 1, 3)
	var known := 0
	for contact in see.contacts if see.nav.radar else []:
		var at := project(Vector2(contact.place.x, contact.place.z), see, SELF, FAR)
		if not Rect2(10, 60, 492, 400).has_point(at):
			continue
		known += 1
		_track(on, pen, see, contact, at)
	aircraft(on, SELF, 0, 19, BACK)
	aircraft(on, SELF, 0, 15, WHITE)
	_block(on, Vector2(256, 26), "%03d" % degrees(see.heading), 22)
	_block(on, Vector2(66, 26), "SIT-P", 17)
	_block(on, Vector2(66, 452), "TRK %d" % known, 16)
	if see.target:
		_block(on, Vector2(420, 62), "%s %s" % [see.target.label.get_slice(" ", 0), range_text(see.target.distance)], 17)


static func _track(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact, at: Vector2) -> void:
	var tone := tint(contact)
	var way := Vector2.UP.rotated(contact.course - see.heading)
	match contact.kind:
		Picture.MISSILE:
			on.draw_circle(at, 7 + 3 * sin(see.now * 18), RED, true, -1, true)
			return
		Picture.SURFACE:
			on.draw_rect(Rect2(at - Vector2(6, 6), Vector2(12, 12)), tone, false, 3)
		Picture.HOSTILE:
			pen.path([at + Vector2(-11, 8), at + Vector2(0, -12), at + Vector2(11, 8)])
		Picture.ALLY:
			pen.arc(at, 10, PI, TAU, 14)
			pen.line(at + Vector2(-10, 0), at + Vector2(10, 0))
		_:
			on.draw_rect(Rect2(at - Vector2(3, 3), Vector2(6, 6)), tone)
			return # Traffic stays plain, or the picture fills up.
	if contact.speed > 0:
		pen.line(at + way * 13, at + way * 34)
	if contact.locked:
		pen.arc(at, 20, 0, TAU, 24)
	pen.text(at + Vector2(17, 20), "%02d" % roundi(contact.place.y * .00328084), 15)
	pen.flush(on, tone, 1, 3)
