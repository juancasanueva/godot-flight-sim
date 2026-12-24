extends "res://flight/cockpit/raptor_pages/signs.gd"
## ENG and FUEL: a pair of dials for each reading, and the tanks inside the outline of the jet.
const ROWS := [["RPM", 110.0, 102.0], ["EGT", 1200.0, 1120.0], ["NOZ", 100.0, INF], ["OIL", 120.0, INF]]
const TOP := 92.0
const STEP := 73.0
## Middle and size of each tank in the picture of the jet.
const TANKS := {"F1A": Rect2(238, 128, 36, 30), "F1B": Rect2(232, 166, 48, 34), "F2": Rect2(224, 208, 64, 46), "WING L": Rect2(146, 264, 66, 42),
	"WING R": Rect2(300, 264, 66, 42), "A1 L": Rect2(220, 264, 32, 66), "A1 R": Rect2(260, 264, 32, 66)}
const PLANFORM := [Vector2(0, 62), Vector2(14, 92), Vector2(26, 118), Vector2(40, 190), Vector2(150, 286), Vector2(150, 322), Vector2(74, 340),
	Vector2(110, 388), Vector2(92, 408), Vector2(46, 376), Vector2(30, 384), Vector2(26, 372), Vector2(0, 372)]


static func engines(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	var data := [jet.core, jet.egt, jet.nozzles, jet.pressure]
	for i in ROWS.size():
		var y := TOP + i * STEP
		pen.text(Vector2(256, y + 9), ROWS[i][0], 20, .5)
		pen.flush(on, GREEN, 1, 3)
		for side in 2:
			var at := Vector2(160 + side * 192, y)
			var value: float = data[i][side]
			var bad: bool = value > ROWS[i][2] or i == 3 and jet.lit("LR"[side] + " OIL")
			var color := RED if bad else GREEN
			if i == 2:
				_nozzle(on, pen, at, side, value)
			else:
				gauge(on, pen, at, 27, str(roundi(value)), value / ROWS[i][1], color)
	pen.text(Vector2(256, 382), "FF", 20, .5)
	for side in 2:
		pen.text(Vector2(160 + side * 192, 382), str(roundi(jet.supply[side] / 20) * 20), 22, .5)
	pen.flush(on, GREEN, 1, 3.1)
	pen.line(Vector2(20, 396), Vector2(492, 396))
	pen.line(Vector2(330, 396), Vector2(330, 470))
	pen.flush(on, WHITE, 1, 2.2)
	pen.text(Vector2(176, 448), "HYD", 17, .5)
	pen.flush(on, GREEN, 1, 2.8)
	for side in 2:
		var low := jet.lit("LR"[side] + " HYD")
		gauge(on, pen, Vector2(94 + side * 172, 440), 21, str(roundi(jet.psi(side) / 100)), jet.psi(side) / 5000, YELLOW if low else GREEN)
	pen.text(Vector2(372, 424), "APU", 17, .5)
	pen.flush(on, GREEN, 1, 2.8)
	gauge(on, pen, Vector2(440, 440), 21, str(roundi(jet.apu)), jet.apu / 110)
	if jet.burning and flash(see, .6):
		plaque(on, Vector2(256, 54), "R ENGINE FIRE", 22, RED, true)


# The flat nozzle opens from below, with its reading in the box.
static func _nozzle(on: Control, pen: Stroke, at: Vector2, side: int, open: float) -> void:
	var box := Rect2(at - Vector2(20, 26), Vector2(40, 52))
	var tall := 50 * clampf(open / 100, 0, 1)
	on.draw_rect(Rect2(box.position.x, box.end.y - tall, 40, tall), Color(GREEN, .85))
	pen.box(box)
	var out := side * 2 - 1
	pen.path([at + Vector2(20 * out, -18), at + Vector2(29 * out, -14), at + Vector2(29 * out, 6), at + Vector2(20 * out, 10)])
	pen.flush(on, GREEN, 1, 2.8)
	pen.text(at + Vector2(0, -5), str(roundi(open)), 15, .5)
	pen.flush(on, NIGHT if tall > 40 else GREEN, 1, 2.6)


static func fuel(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	for half in [1, -1]:
		pen.path(PLANFORM.map(func(p: Vector2) -> Vector2: return Vector2(256 + p.x * half, p.y)))
	pen.flush(on, GREEN, 1, 3.4)
	var held := jet.cells()
	for title: String in TANKS:
		var box: Rect2 = TANKS[title]
		var share: float = held[title]
		on.draw_rect(Rect2(box.position.x, box.end.y - box.size.y * share, box.size.x, box.size.y * share), FILL)
		pen.box(box)
		pen.flush(on, FILL, 1, 2.4)
		if box.size.x > 40:
			pen.text(box.get_center() + Vector2(0, 7), str(roundi(share * jet.INTERNAL * jet.CELLS[title] / 100)), 15, .5)
			pen.flush(on, NIGHT if share > .6 else FILL, 1, 2.8)
	var low := jet.lit("FUEL LOW") or jet.lit("BINGO")
	pen.text(Vector2(18, 90), "TOTAL", 16)
	pen.text(Vector2(18, 124), str(roundi(jet.fuel / 10) * 10), 24)
	pen.flush(on, YELLOW if low else WHITE, 1, 3.4)
	pen.text(Vector2(494, 90), "BINGO", 16, 1)
	pen.text(Vector2(494, 124), str(roundi(jet.bingo)), 24, 1)
	pen.flush(on, GREEN, 1, 3.2)
	pen.text(Vector2(18, 418), "FLOW", 16)
	pen.text(Vector2(18, 450), "%d" % (roundi(jet.flow / 100) * 100), 21)
	var hours := jet.fuel / maxf(jet.flow, 1)
	pen.text(Vector2(494, 418), "TIME", 16, 1)
	pen.text(Vector2(494, 450), "%d:%02d" % [mini(int(hours), 9), int(hours * 60) % 60], 21, 1)
	pen.flush(on, GREEN, 1, 3)
