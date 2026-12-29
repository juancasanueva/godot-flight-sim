extends "res://flight/cockpit/gripen_pages/signs.gd"
## FLT: speed and height on round dials, the ball, tapes for the angle of attack, the load and the
## throttle, both dials of the engine, and what hangs from each station.
const BALL := Vector2(256, 252)
const LINE := 398.0 # Between flight and engine.
const STATIONS := ["AIM9X", "AIM120", "AGM65", "AGM65", "AIM120", "AIM9X"] # From the left wing tip to the right one.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	speed_dial(on, pen, see, Vector2(104, 100), 68)
	height_dial(on, pen, see, Vector2(404, 96), 68)
	pen.text(Vector2(254, 32), "1013 HPA", 14, .5)
	pen.text(Vector2(480, 18), clock(see), 10, 1)
	pen.flush(on, WHITE, 1, 2.6)
	ball(on, pen, see, BALL, 128, 2.8)
	banks(on, pen, see, BALL, 128)
	_tapes(on, pen, jet, see.throttle)
	pen.line(Vector2(MARGIN + 4, LINE), Vector2(484, LINE))
	pen.text(Vector2(256, LINE + 25), "ENGINE", 16, .5)
	pen.flush(on, WHITE, 1, 2.8)
	_engine(on, pen, see)
	_stores(on, pen, see)


static func _tapes(on: Control, pen: Stroke, jet: Systems, throttle: float) -> void:
	const TOP := 190.0
	const FOOT := 346.0
	var place := func(share: float) -> float: return lerpf(FOOT, TOP, clampf(share, 0, 1))
	for item: Array in [[70.0, 30, 10, jet.alpha], [108.0, 9, 3, jet.load]]:
		var x: float = item[0]
		pen.line(Vector2(x, TOP), Vector2(x, FOOT))
		for i in 4:
			var y: float = place.call(i / 3.0)
			pen.line(Vector2(x, y), Vector2(x + 8, y))
			pen.text(Vector2(x - 5, y + 6), str(i * item[2]), 13, 1)
			if i < 3:
				for k: int in [1, 2]:
					y = place.call((i + k / 3.0) / 3.0)
					pen.line(Vector2(x, y), Vector2(x + 5, y))
		pen.flush(on, WHITE, 1, 2.4)
		var from: float = place.call(0.0 if item[1] == 30 else 1.0 / 9)
		var to: float = place.call(item[3] / float(item[1]))
		on.draw_line(Vector2(x + 5, from), Vector2(x + 5, to if absf(to - from) > 6 else from - 6), WHITE, 6)
	pen.arc(Vector2(68, TOP - 14), 4, .7, TAU - .7, 14)
	pen.path([Vector2(71, TOP - 11), Vector2(77, TOP - 18)])
	pen.path([Vector2(71, TOP - 17), Vector2(77, TOP - 10)])
	pen.text(Vector2(109, TOP - 8), "G", 12, .5)
	# Dry power fills the scale up to 1, the afterburner the rest of it.
	const X := 418.0
	var dry := clampf(throttle / jet.MILITARY, 0, 1)
	var wet := clampf((throttle - jet.MILITARY) / (1 - jet.MILITARY), 0, 1)
	pen.line(Vector2(X, TOP - 18), Vector2(X, FOOT + 6))
	pen.line(Vector2(X - 12, TOP - 18), Vector2(X, TOP - 18))
	pen.line(Vector2(X, FOOT + 6), Vector2(X + 14, FOOT + 6))
	for i in 11:
		var y := lerpf(FOOT + 6, TOP + 26, i / 10.0)
		pen.line(Vector2(X, y), Vector2(X - (9 if i % 5 == 0 else 5), y))
	pen.text(Vector2(X - 13, TOP + 32), "1", 13, 1)
	pen.text(Vector2(X - 13, (FOOT + TOP) * .5 + 23), ".5", 13, 1)
	pen.text(Vector2(X - 16, TOP - 12), "AB", 13, 1)
	for i in 3:
		pen.text(Vector2(X + 22, 306 + i * 18), "THR"[i], 13, .5)
	pen.flush(on, WHITE, 1, 2.4)
	var top := lerpf(lerpf(FOOT + 6, TOP + 26, dry), TOP - 18, wet)
	on.draw_line(Vector2(X + 6, FOOT + 6), Vector2(X + 6, top), SUN if wet > 0 else WHITE, 6)


static func _engine(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	pen.text(Vector2(66, 456), "RPM%", 14)
	pen.text(Vector2(256, 456), "TGT'C", 14)
	pen.flush(on, WHITE, 1, 2.6)
	var burning := jet.burning and Marks.flash(see, .6)
	_dial(on, pen, Vector2(148, 545), RPM_SCALE, [60, 90], jet.rpm, RPM_LIMIT, false)
	_dial(on, pen, Vector2(346, 545), HEAT_SCALE, [480, 680, 900], jet.ftit, HEAT_LIMIT, burning)
	if burning:
		Marks.plaque(on, Vector2(256, 476), "ENGINE FIRE", 20, ALARM, true)


# Three quarters of a circle from the foot to the right, grey as far as the hand has come.
static func _dial(on: Control, pen: Stroke, at: Vector2, points: Array, figures: Array, value: float, limit: float, bad: bool) -> void:
	const RADIUS := 68.0
	var turn := deg_to_rad(read(points, value))
	var ink := ALARM if bad or value > limit else WHITE
	var shape := PackedVector2Array([at])
	for i in 33:
		shape.append(at + Vector2.DOWN.rotated(turn * i / 32) * RADIUS)
	if turn > .05:
		on.draw_colored_polygon(shape, Color(ALARM, .5) if ink == ALARM else GROUND)
	pen.arc(at, RADIUS, PI / 2, PI * 2, 56)
	pen.line(at, at + Vector2(0, RADIUS))
	for i in 10:
		var way := Vector2.DOWN.rotated(deg_to_rad(i * 30))
		pen.line(at + way * RADIUS, at + way * (RADIUS + 5))
	for figure: int in figures:
		var way := Vector2.DOWN.rotated(deg_to_rad(read(points, figure)))
		pen.line(at + way * RADIUS, at + way * (RADIUS + 9))
		pen.text(at + way * (RADIUS + 14) + Vector2(0, 6 + way.y * 5), str(figure), 14, .5 - way.x * .5)
	pen.flush(on, WHITE, 1, 2.4)
	var way := Vector2.DOWN.rotated(deg_to_rad(read(points, limit)))
	pen.line(at + way * (RADIUS - 8), at + way * (RADIUS + 9))
	pen.flush(on, ALARM, 1, 3.4)
	var hand := Vector2.DOWN.rotated(turn)
	pen.line(at, at + hand * RADIUS)
	pen.path([at + hand * (RADIUS - 11) + hand.orthogonal() * 4, at + hand * RADIUS, at + hand * (RADIUS - 11) - hand.orthogonal() * 4])
	# The figure stands in a box whose last digit rolls.
	var box := Rect2(at + Vector2(9, 22), Vector2(66, 28))
	pen.path([Vector2(box.end.x - 18, box.position.y), box.position, Vector2(box.position.x, box.end.y), Vector2(box.end.x - 18, box.end.y)])
	pen.box(Rect2(box.end.x - 18, box.position.y - 6, 20, box.size.y + 12))
	var digits := str(roundi(value))
	pen.text(Vector2(box.end.x - 8, box.end.y - 7), digits[-1], 15, .5)
	pen.text(Vector2(box.end.x - 23, box.end.y - 7), digits.left(-1), 15, 1)
	pen.flush(on, ink, 1, 2.7)


# The wing from behind, a box below each station: filled for the weapon that is chosen.
static func _stores(on: Control, pen: Stroke, see: Picture) -> void:
	var weapons := {}
	for item in see.weapons:
		weapons[Picture.rack(item.code)] = item
	pen.text(Vector2(96, 634), "LIVE" if see.nav.armed else "STBY", 15)
	pen.flush(on, ALARM if see.nav.armed else WHITE, 1, 2.8)
	pen.path([Vector2(66, 662), Vector2(66, 650), Vector2(196, 645)])
	pen.path([Vector2(446, 662), Vector2(446, 650), Vector2(316, 645)])
	for x: float in [142, 218, 294, 370]:
		pen.line(Vector2(x, 647), Vector2(x, 662))
	var gun: Dictionary = weapons.get("GUN", {})
	var rounds := "G %d" % (gun.count if gun.count >= 0 else GUN) if gun else ""
	pen.flush(on, Color(WHITE, .75), 1, 2.2)
	_tag(on, pen, Rect2(196, 630, 120, 22), rounds + " LDP", bool(gun.get("selected", false)), WHITE)
	for i in STATIONS.size():
		var item: Dictionary = weapons.get(STATIONS[i], {})
		var left := Racks.on_wing(item.count, int(i > 2)) if item and item.carried else 0
		_tag(on, pen, Rect2(41 + i * 76, 662, 50, 21), short_name(item.get("code", STATIONS[i])) + (str(left) if left else "-"), left > 0 and item.selected, WHITE if left else Color(WHITE, .4))


static func _tag(on: Control, pen: Stroke, box: Rect2, words: String, chosen: bool, ink: Color) -> void:
	pen.box(box)
	if chosen:
		on.draw_rect(box, ink)
		pen.flush(on, ink, 1, 2.2)
		Marks.print_dark(on, Vector2(box.get_center().x, box.end.y - 5), words, 12, .5)
		return
	pen.text(Vector2(box.get_center().x, box.end.y - 5), words, 12, .5)
	pen.flush(on, ink, 1, 2.2)
