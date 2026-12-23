extends "res://flight/cockpit/viper_pages/radar.gd"
## FCR: bearing across and range up, in the yellow frame of the colour displays.
const YELLOW := Color("ece63c")
const BLUE := Color("35b9ea")
const PURPLE := Color("bb45d6")
const AREA := Rect2(70, 66, 372, 372)
const LABELS := ["CRM", "RWS", "NORM", "OVRD", "CNTL"]


## Legend of a pushbutton, on a filled box for the page in view.
static func key(on: Control, pen: Stroke, at: Vector2, words: String, lit := false) -> void:
	const TALL := 18.0
	if lit:
		var room := Vector2(Stroke.width(words, TALL) + 12, TALL + 10)
		on.draw_rect(Rect2(at - room * .5, room), YELLOW)
	pen.text(at + Vector2(0, TALL * .5), words, TALL, .5)
	pen.flush(on, BACK if lit else YELLOW, 1, 3.2)


## The selected range between its two arrows.
static func distance(on: Control, pen: Stroke, see: Picture) -> void:
	for s in [-1, 1]:
		pen.path([Vector2(16, 146 + s * 22), Vector2(33, 146 + s * 40), Vector2(50, 146 + s * 22)], true)
	pen.text(Vector2(33, 156), str(see.nav.km), 20, .5)
	pen.flush(on, YELLOW, 1, 3)


static func draw(on: Control, pen: Stroke, see: Picture) -> void:
	_frame(on, pen)
	distance(on, pen, see)
	if not see.nav.radar:
		pen.text(AREA.get_center(), "FCR", 40, .5)
		pen.text(AREA.get_center() + Vector2(0, 50), "STANDBY", 30, .5)
		pen.flush(on, YELLOW, 1, 3.8)
		return
	_rules(on, pen, see)
	var reach := see.nav.km * 1000.0
	for contact in see.contacts:
		var at := plot(contact.bearing, contact.distance, reach, AREA)
		if at != Vector2.INF:
			_blip(on, pen, see, contact, at)
	_target(on, pen, see)
	_launch_zone(on, pen, see, reach)
	if see.shoot and fposmod(see.now, .4) < .26:
		tab(on, Vector2(AREA.get_center().x, AREA.end.y - 40), "SHOOT", 30, RED)


# A line around the glass that makes room for the legends.
static func _frame(on: Control, pen: Stroke) -> void:
	for i in 5:
		key(on, pen, Vector2(256 + (i - 2) * KEYS, 32), LABELS[i])
	for y: float in [20, 499]:
		for piece in [[12, 58], [122, 136], [204, 218], [288, 300], [370, 384], [454, 500]]:
			pen.line(Vector2(piece[0], y), Vector2(piece[1], y))
	pen.path([Vector2(12, 20), Vector2(12, 96)])
	pen.path([Vector2(12, 196), Vector2(12, 499)])
	pen.path([Vector2(500, 20), Vector2(500, 499)])
	pen.flush(on, YELLOW, 1, 3)


# Ticks for the height and the bearing of the antenna, its carets, and the horizon.
static func _rules(on: Control, pen: Stroke, see: Picture) -> void:
	for i in 7:
		var y := AREA.position.y + AREA.size.y * (.2 + i * .1)
		pen.line(Vector2(70, y), Vector2(84, y))
		var x := AREA.position.x + AREA.size.x * (.2 + i * .1)
		pen.line(Vector2(x, 446), Vector2(x, 460))
	pen.flush(on, BLUE, 1, 3)
	for i in 3:
		var y := AREA.position.y + AREA.size.y * (i + 1) / 4
		pen.line(Vector2(484, y), Vector2(500, y))
	pen.flush(on, WHITE, 1, 3)
	var x := AREA.position.x + AREA.size.x * pingpong(see.now / PERIOD, 1)
	pen.path([Vector2(x - 8, 466), Vector2(x + 8, 466)])
	pen.line(Vector2(x, 466), Vector2(x, 450))
	var y := AREA.get_center().y + clampf(see.panel.pitch * 90, -90, 90)
	pen.path([Vector2(58, y - 8), Vector2(58, y + 8)])
	pen.line(Vector2(58, y), Vector2(74, y))
	pen.flush(on, BLUE, 1, 4)
	var middle := AREA.get_center() + Vector2(0, clampf(see.panel.pitch * 190, -140, 140))
	for side in [-1, 1]:
		pen.line(middle + Vector2(26 * side, 0).rotated(see.panel.bank), middle + Vector2(128 * side, 0).rotated(see.panel.bank))
		pen.line(middle + Vector2(128 * side, 0).rotated(see.panel.bank), middle + Vector2(128 * side, 11).rotated(see.panel.bank))
	pen.flush(on, PURPLE, 1, 3.4)


static func _blip(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact, at: Vector2) -> void:
	var turn := Vector2.UP.rotated(contact.course - see.heading)
	match contact.kind:
		Picture.MISSILE:
			on.draw_circle(at, 7 + 3 * sin(see.now * 18), RED, true, -1, true)
		Picture.TRAFFIC:
			on.draw_rect(Rect2(at - Vector2(6, 5), Vector2(12, 10)), WHITE)
		Picture.ALLY:
			pen.arc(at, 10, 0, TAU, 18)
			pen.line(at + turn * 10, at + turn * 26)
			pen.flush(on, GREEN, 1, 3.4)
		_:
			var color := RED if contact.locked else YELLOW
			on.draw_rect(Rect2(at - Vector2(9, 7), Vector2(18, 14)), color)
			pen.line(at, at + turn * 30)
			if contact.locked:
				pen.arc(at, 21, 0, TAU, 28)
			pen.flush(on, color, 1, 3.4)


static func _target(on: Control, pen: Stroke, see: Picture) -> void:
	var locked := see.target
	if not locked:
		return
	pen.text(Vector2(70, 80), locked.label, 25)
	pen.text(Vector2(472, 80), range_text(locked.distance) + " KM", 25, 1)
	pen.flush(on, RED, 1, 3.8)
	pen.text(Vector2(70, 108), "%03d'" % degrees(locked.course), 19)
	if locked.speed > 0:
		pen.text(Vector2(262, 108), "%+d KT" % see.closure(locked), 19, .5)
	pen.text(Vector2(472, 108), "%.1f KFT" % (locked.place.y * .00328084), 19, 1)
	pen.flush(on, WHITE, 1, 3)


# Reach of the selected missile beside the scope, with the target sliding along it.
static func _launch_zone(on: Control, pen: Stroke, see: Picture, reach: float) -> void:
	if see.reach <= 0:
		return
	const X := 456.0
	var top := AREA.end.y - minf(see.reach / reach, 1) * AREA.size.y
	pen.path([Vector2(X + 12, top), Vector2(X, top), Vector2(X, AREA.end.y), Vector2(X + 12, AREA.end.y)])
	pen.flush(on, WHITE, 1, 3)
	if see.target:
		var y := AREA.end.y - minf(see.target.distance / reach, 1) * AREA.size.y
		var color := RED if see.target.distance <= see.reach else YELLOW
		on.draw_colored_polygon([Vector2(X + 3, y), Vector2(X + 22, y - 11), Vector2(X + 22, y + 11)], color)
	var seconds := see.impact()
	if seconds >= 0:
		pen.text(Vector2(490, 146), "%02d" % ceili(seconds), 26, 1)
		pen.flush(on, WHITE, 1, 3.6)
