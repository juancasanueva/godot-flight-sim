extends "res://flight/cockpit/widow_pages/signs.gd"
## SIT: the moving map with everything the data link knows.
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const HERE := Vector2(256, 330)
const REACH := 232.0 # Pixels to the selected range.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	on.draw_rect(Rect2(0, 0, SIZE, SIZE), Color(0, .03, .05, .2)) # Mute the chart under the symbols.
	for strip in see.nav.runways():
		on.draw_line(project(strip[0], see, HERE, REACH), project(strip[1], see, HERE, REACH), WHITE, 4, true)
	for i in range(1, 3):
		pen.arc(HERE, REACH * i / 2, 0, TAU, 72)
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		pen.line(HERE + way * REACH * .5, HERE + way * REACH * (.455 if i % 3 == 0 else .48))
	pen.line(HERE + Vector2(0, -24), HERE + Vector2(0, -REACH))
	pen.flush(on, Color(WHITE, .55), 1, 2)
	_fields(on, pen, see)
	var last := HERE
	for i in see.nav.route.size():
		var at := project(see.nav.route[i], see, HERE, REACH)
		var way := (at - last).normalized()
		pen.line(last + way * (0 if i == 0 else 10), at - way * 10)
		pen.arc(at, 10, 0, TAU, 20)
		last = at
	pen.flush(on, MAGENTA, 1, 3.6)
	for contact in see.contacts if see.nav.radar else []:
		_contact(on, pen, see, contact, HERE, REACH)
	aircraft(on, HERE, 0, 20, BACK)
	aircraft(on, HERE, 0, 16, WHITE)
	plaque(on, Vector2(256, 84), "%03d" % degrees(see.heading), 24, WHITE, true)
	plaque(on, Vector2(444, 84), "%d KM" % see.nav.km, 21, GOLD)
	if see.nav.guidance and not see.nav.route.is_empty():
		var lines := Rose.steering(see, see.nav.route[0])
		plaque(on, Vector2(86, 84), lines[0], 21, MAGENTA)
		plaque(on, Vector2(456, 428), lines[1], 21, MAGENTA)
	if not see.nav.radar:
		plaque(on, Vector2(256, 428), "LINK OFF", 21, AMBER)


# Airfields and places, each with its name when there is room for it.
static func _fields(on: Control, pen: Stroke, see: Picture) -> void:
	var named := see.nav.places()
	var taken: Array[Rect2] = [Rect2(0, 64, 512, 40)]
	for title: String in named:
		var at := project(named[title], see, HERE, REACH)
		if not FRAME.grow(-14).has_point(at):
			continue
		pen.path([at + Vector2(0, -8), at + Vector2(8, 0), at + Vector2(0, 8), at + Vector2(-8, 0)], true)
		pen.flush(on, ICE, 1, 3)
		var words := Rect2(at + Vector2(12, -24), Vector2(Stroke.width(title, 17) + 14, 29))
		if words.end.x > 506 or taken.any(func(other: Rect2) -> bool: return other.intersects(words)):
			continue
		taken.append(words)
		plaque(on, words.get_center(), title, 17, ICE)
