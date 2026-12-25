extends "res://flight/cockpit/gripen_pages/signs.gd"
## FUEL: what is left in percent and in each tank, how long it lasts, and the systems that the engine drives.
const TANKS := {"FWD": Rect2(218, 130, 76, 62), "FEED": Rect2(210, 200, 92, 84), "AFT": Rect2(218, 292, 76, 62)}
const MID := Vector2(256, 236)
const FILL := Color("2a49d8")


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	pen.path(Marks.outline(HALF, MID, 0, 206), true)
	pen.flush(on, Color(WHITE, .45), 1, 2.4)
	var held := jet.cells()
	for title: String in TANKS:
		_tank(on, pen, TANKS[title], held[title], jet.INTERNAL * jet.CELLS[title])
	for side: int in [-1, 1]:
		_tank(on, pen, Rect2(256 + side * 88 - 27, 300, 54, 46), held["WING"] * .5, jet.INTERNAL * jet.CELLS["WING"] * .5)
		pen.line(Vector2(256 + side * 61, 323), Vector2(256 + side * 38, 323))
	pen.line(Vector2(256, 192), Vector2(256, 200))
	pen.line(Vector2(256, 284), Vector2(256, 292))
	pen.flush(on, AQUA, 1, 3)
	var low := jet.lit("FUEL LOW") or jet.lit("BINGO")
	pen.text(Vector2(40, 52), "%d%%" % jet.percent(), 32)
	pen.flush(on, CAPTION if low else WHITE, 1, 4)
	pen.text(Vector2(472, 44), "%d KG" % (roundi(jet.fuel / 10) * 10), 19, 1)
	pen.text(Vector2(472, 72), "BINGO %d" % jet.bingo, 14, 1)
	pen.flush(on, WHITE, 1, 2.8)
	pen.line(Vector2(34, 462), Vector2(478, 462))
	pen.flush(on, WHITE, 1, 2.4)
	var minutes := int(minf(jet.fuel / maxf(jet.flow, 1) * 60, 599))
	var rows := [["FLOW", "%d KG/MIN" % roundi(jet.flow / 60), false], ["TIME LEFT", "%d.%02d" % [minutes / 60, minutes % 60], false],
		["HYDR 1", "%d BAR" % roundi(jet.hydraulic[0]), jet.lit("HYDR 1")], ["HYDR 2", "%d BAR" % roundi(jet.hydraulic[1]), jet.lit("HYDR 2")],
		["OIL", "%.1f BAR" % jet.oil, jet.lit("OIL")], ["NOZZLE", "%d%%" % roundi(jet.nozzle), false],
		["GEN", "OFF" if jet.lit("GEN") else "ON", jet.lit("GEN")], ["APU", "%d%%" % roundi(jet.apu) if jet.apu > 1 else "OFF", false]]
	for i in rows.size():
		var y := 494 + i * 23.0
		pen.text(Vector2(42, y), rows[i][0], 15)
		pen.text(Vector2(470, y), rows[i][1], 15, 1)
		pen.flush(on, CAPTION if rows[i][2] else WHITE, 1, 2.7)


static func _tank(on: Control, pen: Stroke, box: Rect2, kilograms: float, whole: float) -> void:
	var share := clampf(kilograms / whole, 0, 1)
	on.draw_rect(box, NIGHT)
	on.draw_rect(Rect2(box.position.x, box.end.y - box.size.y * share, box.size.x, box.size.y * share), FILL)
	pen.box(box)
	pen.text(box.get_center() + Vector2(0, 7), str(roundi(kilograms / 5) * 5), 15, .5)
	pen.flush(on, WHITE, 1, 2.6)
