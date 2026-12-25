extends "res://flight/cockpit/gripen_pages/signs.gd"
## HSI: a small flight display in a frame, and below it the compass with the way to the next point.
const HUB := Vector2(256, 440)
const RIM := 152.0
const HERE := Rect2(32, 14, 448, 232)


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	pen.box(HERE)
	pen.flush(on, Color(WHITE, .8), 1, 2.4)
	ball(on, pen, see, Vector2(256, 108), 78, 1.75, Color("37a5e6"), Color("0b0b0c"), WHITE)
	speed_dial(on, pen, see, Vector2(110, 164), 64)
	height_dial(on, pen, see, Vector2(402, 164), 64)
	pen.box(Rect2(46, 26, 72, 48))
	pen.arc(Vector2(56, 40), 4, .7, TAU - .7, 14)
	pen.path([Vector2(59, 43), Vector2(65, 36)])
	pen.path([Vector2(59, 37), Vector2(65, 44)])
	pen.text(Vector2(112, 47), "%.1f" % jet.alpha, 13, 1)
	pen.text(Vector2(52, 68), "G", 13)
	pen.text(Vector2(112, 68), "%.1f" % jet.load, 13, 1)
	pen.text(Vector2(368, 34), "FUEL", 12, .5)
	pen.text(Vector2(472, 34), "1013", 12, 1)
	pen.flush(on, WHITE, 1, 2.4)
	pen.text(Vector2(368, 53), "%d%%" % jet.percent(), 13, .5)
	pen.flush(on, CAPTION if jet.lit("FUEL LOW") or jet.lit("BINGO") else WHITE, 1, 2.6)
	var low: int = see.panel.clearance_ft
	Marks.plaque(on, Vector2(434, 60), "RH %d" % low if low < 5000 else "RH ---", 12, WHITE, true)
	_tape(on, pen, see)
	_rose(on, pen, see)
	_wheels(on, pen, see)
	_blocks(on, pen, see)


static func _tape(on: Control, pen: Stroke, see: Picture) -> void:
	const BOX := Rect2(196, 200, 120, 36)
	pen.box(BOX)
	var hdg := rad_to_deg(see.heading)
	for i in range(-2, 3):
		var mark := (roundi(hdg / 10) + i) * 10
		var x := 256 + (mark - hdg) * 3.6
		if absf(x - 256) < 50:
			pen.text(Vector2(x, 220), "%02d" % (posmod(mark, 360) / 10), 13, .5)
			pen.line(Vector2(x, 224), Vector2(x, 229))
	pen.path([Vector2(251, 236), Vector2(256, 229), Vector2(261, 236)])
	pen.flush(on, WHITE, 1, 2.4)


static func _rose(on: Control, pen: Stroke, see: Picture) -> void:
	for i in 72:
		var way := Vector2.UP.rotated(i * TAU / 72 - see.heading)
		pen.line(HUB + way * RIM, HUB + way * (RIM - (16 if i % 2 == 0 else 10)))
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12 - see.heading)
		pen.text(HUB + way * (RIM - 32) + Vector2(0, 7), "NESW"[i / 3] if i % 3 == 0 else str(i * 3), 15, .5)
	pen.path([HUB + Vector2(-8, -RIM - 14), HUB + Vector2(0, -RIM - 2), HUB + Vector2(8, -RIM - 14)])
	pen.flush(on, WHITE, 1, 2.6)
	own(on, pen, HUB)
	for i: int in [-2, -1, 1, 2]:
		on.draw_circle(HUB + Vector2(i * 34, 0), 3, WHITE, true, -1, true)
	if see.nav.route.is_empty():
		return
	# The needle turns to the next point; its middle part moves aside when the jet leaves the line.
	var line: Vector2 = see.nav.route[0] - Vector2(see.position.x, see.position.z)
	var way := Vector2.UP.rotated(atan2(line.x, -line.y) - see.heading)
	on.draw_line(HUB + way * 58, HUB + way * 108, CAPTION, 4, true)
	on.draw_colored_polygon([HUB + way * 118, HUB + way * 98 + way.orthogonal() * 8, HUB + way * 98 - way.orthogonal() * 8], CAPTION)
	on.draw_line(HUB - way * 58, HUB - way * 108, CAPTION, 4, true)


static func _wheels(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	for i in 3:
		var at := Vector2(440, 280 + i * 24)
		if jet.wheels >= 1:
			on.draw_circle(at, 7, LIME, true, -1, true)
		pen.arc(at, 8, 0, TAU, 16)
		pen.flush(on, LIME if jet.wheels >= 1 else (CAPTION if jet.wheels > 0 else Color(WHITE, .5)), 1, 2.4)
		pen.text(at + Vector2(16, 6), "NLR"[i], 13)
	pen.box(Rect2(424, 264, 54, 74))
	pen.flush(on, WHITE, 1, 2.2)


static func _blocks(on: Control, pen: Stroke, see: Picture) -> void:
	# A clock with hands, as in every cockpit before.
	const FACE := Vector2(82, 610)
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12)
		pen.line(FACE + way * 34, FACE + way * 28)
	for hand: Array in [[see.hour / 12, 17.0], [fposmod(see.hour, 1), 26.0]]:
		pen.line(FACE, FACE + Vector2.UP.rotated(hand[0] * TAU) * hand[1])
	pen.text(Vector2(82, 664), "CLK", 13, .5)
	pen.flush(on, WHITE, 1, 2.6)
	var way := steering(see)
	var rows := [["HDG", "%03d" % see.panel.heading], ["TRK", "%03d" % degrees(see.heading + atan2(see.path.x, -see.path.z))], ["GS", str(Marks.ground_speed(see))]]
	for i in 3:
		pen.text(Vector2(150, 620 + i * 22), rows[i][0], 14)
		pen.text(Vector2(248, 620 + i * 22), rows[i][1], 15, 1)
	pen.flush(on, WHITE, 1, 2.6)
	rows = [["WP", way[0]], ["R", way[1] + " KM"], ["TT", way[2]]] if way[0] else [["WP", "--"], ["R", "--"], ["TT", "--"]]
	for i in 3:
		pen.text(Vector2(302, 620 + i * 22), rows[i][0], 14)
		pen.text(Vector2(476, 620 + i * 22), rows[i][1], 15, 1)
	pen.flush(on, SUN, 1, 2.6)
