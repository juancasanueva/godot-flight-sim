extends "res://flight/cockpit/viper_pages/map.gd"
## TSD: the moving map fills the glass; legends stand on black blocks.
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const HERE := Vector2(256, 316)
const REACH := 262.0 # Pixels to the selected range.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	on.draw_rect(Rect2(0, 0, SIZE, SIZE), Color(0, .02, .02, .12))
	for strip in see.nav.runways():
		on.draw_line(project(strip[0], see, HERE, REACH), project(strip[1], see, HERE, REACH), WHITE, 4, true)
	_bases(on, pen, see)
	for i in range(1, 3):
		pen.arc(HERE, REACH * i / 2, 0, TAU, 72)
	pen.line(HERE + Vector2(0, -22), HERE + Vector2(0, -REACH - 40))
	pen.flush(on, Color(WHITE, .55), 1, 2)
	var last := HERE
	for i in see.nav.route.size():
		var at := project(see.nav.route[i], see, HERE, REACH)
		var way := (at - last).normalized()
		pen.line(last + way * (0 if i == 0 else 11), at - way * 11)
		pen.arc(at, 11, 0, TAU, 20)
		pen.text(at + Vector2(14, -10), str(i + 1), 17)
		last = at
	pen.flush(on, WHITE, 1, 3.4)
	for contact in see.contacts if see.nav.radar else []:
		_contact(on, pen, see, contact, HERE, REACH)
	aircraft(on, HERE, 0, 19, BACK)
	aircraft(on, HERE, 0, 15, WHITE)
	_block(on, Vector2(256, 26), "%03d" % degrees(see.heading), 24)
	_block(on, Vector2(256 - 170, 26), "HDG UP", 17)
	if see.nav.guidance and not see.nav.route.is_empty():
		_block(on, Vector2(82, 62), Rose.steering(see, see.nav.route[0])[0], 18)
	if not see.nav.radar:
		_block(on, Vector2(82, 446), "LINK OFF", 17)


static func _block(on: Control, at: Vector2, words: String, height: float) -> void:
	var pen := Stroke.new()
	var room := Vector2(Stroke.width(words, height) + 14, height + 12)
	on.draw_rect(Rect2(at - room * .5, room), BACK)
	pen.text(at + Vector2(0, height * .5), words, height, .5)
	pen.flush(on, WHITE, 1, 2.8)


# Airfields and places: a pentagon with the name on a black block.
static func _bases(on: Control, pen: Stroke, see: Picture) -> void:
	var named := see.nav.places()
	var taken: Array[Rect2] = [Rect2(170, 0, 172, 50)]
	for title: String in named:
		var at := project(named[title], see, HERE, REACH)
		if not Rect2(16, 50, 480, 400).has_point(at):
			continue
		var shape := PackedVector2Array()
		for i in 5:
			shape.append(at + Vector2.UP.rotated(i * TAU / 5) * 9)
		pen.path(shape, true)
		pen.flush(on, WHITE, 1, 3)
		var words := Rect2(at + Vector2(12, -26), Vector2(Stroke.width(title, 16) + 14, 28))
		if words.end.x > 500 or taken.any(func(other: Rect2) -> bool: return other.intersects(words)):
			continue
		taken.append(words)
		_block(on, words.get_center(), title, 16)
