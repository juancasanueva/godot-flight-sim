extends "res://flight/cockpit/viper_pages/look.gd"
## HSD, or TAD in the A-10: heading-up moving map with the route, the airfields and everything in the air.
const OWN := Vector2(256, 318)
const RING := 236.0 # Pixels to the selected range.
const THREAT := 2600.0 # Reach of the enemy heat seekers.


static func project(point: Vector2, see: Picture, own := OWN, ring := RING) -> Vector2:
	return own + (point - Vector2(see.position.x, see.position.z)).rotated(-see.heading) * ring / (see.nav.km * 1000.0)


## Lay the chart picture under the symbols; it turns around the jet.
static func place(chart: Control, see: Picture, own := OWN, ring := RING) -> void:
	var unit := ring / (see.nav.km * 1000.0)
	chart.size = see.nav.bounds.size * unit
	chart.position = own + (see.nav.bounds.position - Vector2(see.position.x, see.position.z)) * unit
	chart.pivot_offset = own - chart.position
	chart.rotation = -see.heading


static func draw(on: Control, pen: Stroke, see: Picture, traffic := true) -> void:
	on.draw_rect(Rect2(0, 0, SIZE, SIZE), Color(0, .03, .04, .25)) # Mute the chart under the symbols.
	for strip in see.nav.runways():
		on.draw_line(project(strip[0], see), project(strip[1], see), WHITE, 4, true)
	var named := see.nav.places()
	var taken: Array[Rect2] = []
	for title: String in named:
		var at := project(named[title], see)
		if not Rect2(20, 60, 470, 400).has_point(at):
			continue
		on.draw_circle(at, 5, CYAN, true, -1, true)
		var words := Rect2(at + Vector2(10, -20), Vector2(Stroke.width(title, 19), 22))
		if taken.any(func(other: Rect2) -> bool: return other.intersects(words)):
			continue
		taken.append(words)
		pen.text(at + Vector2(10, -4), title, 19)
	pen.flush(on, CYAN, 1, 2.6)
	_rose(on, pen, see)
	var last := OWN
	for i in see.nav.route.size():
		var at := project(see.nav.route[i], see)
		pen.line(last, at)
		pen.arc(at, 9, 0, TAU, 14)
		last = at
	pen.flush(on, PINK, 1, 3.6)
	for contact in see.contacts if traffic else []:
		_contact(on, pen, see, contact)
	aircraft(on, OWN, 0, 20, WHITE)
	pen.line(OWN + Vector2(0, -26), OWN + Vector2(0, -RING))
	pen.flush(on, Color(WHITE, .3), 1, 1.6)
	pen.text(Vector2(28, 46), "%d KM" % see.nav.km, 30)
	pen.flush(on, WHITE, 1, 3.4)
	if see.nav.guidance:
		pen.text(Vector2(484, 46), see.nav.guidance.get_slice(" ", 0), 30, 1)
		pen.text(Vector2(484, 78), "%s KM" % range_text(Vector2(see.position.x, see.position.z).distance_to(see.nav.route[0])), 22, 1)
		pen.flush(on, PINK, 1, 3.2)


static func _rose(on: Control, pen: Stroke, see: Picture) -> void:
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		pen.line(OWN + way * RING * .5, OWN + way * RING * (.46 if i % 3 == 0 else .48))
	pen.arc(OWN, RING * .5, 0, TAU, 64)
	pen.arc(OWN, RING, 0, TAU, 80)
	pen.flush(on, Color(GREEN, .75), 1, 2.2)
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12 - see.heading)
		pen.text(OWN + way * RING * .385 + Vector2(0, 9), "NESW"[i / 3] if i % 3 == 0 else str(i * 3), 24 if i % 3 == 0 else 15, .5)
	pen.flush(on, GREEN, 1, 2.8)
	tab(on, Vector2(256, 34), "%03d" % degrees(see.heading), 28, GREEN)


static func _contact(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact, own := OWN, ring := RING) -> void:
	var at := project(Vector2(contact.place.x, contact.place.z), see, own, ring)
	var away := at - own
	var color := tint(contact)
	var turn := contact.course - see.heading
	if away.length() > ring * 1.05:
		if contact.kind == Picture.HOSTILE:
			# Off the map: an arrow on the rim points the way.
			var rim := own + away.normalized() * ring * 1.02
			aircraft(on, rim.clamp(Vector2(24, 70), Vector2(488, 446)), away.angle() + PI / 2, 13, Color(color, .8))
		return
	match contact.kind:
		Picture.MISSILE:
			if fposmod(see.now, .3) < .2:
				on.draw_line(at, own, Color(RED, .5), 3, true)
				aircraft(on, at, turn, 14, RED)
		Picture.TRAFFIC:
			on.draw_circle(at, 4.5, color, true, -1, true)
		Picture.SURFACE:
			on.draw_rect(Rect2(at - Vector2.ONE * 8, Vector2.ONE * 16), color, false, 4)
		_:
			if contact.hunting:
				var reach := THREAT * ring / (see.nav.km * 1000.0)
				on.draw_circle(at, reach, Color(RED, .13), true, -1, true)
				on.draw_arc(at, reach, 0, TAU, 40, Color(RED, .8), 2.4, true)
			aircraft(on, at, turn, 15, color)
			if contact.locked:
				pen.arc(at, 23, 0, TAU, 24)
				pen.flush(on, RED, 1, 3.4)
