extends "res://flight/cockpit/typhoon_pages/signs.gd"
## ENG, FUEL and HYD: a pair of dials for the engines, the tanks with their pipes, and both
## hydraulic systems from their reservoirs down.
const FROM := -PI / 2 # Where a dial begins,
const SPAN := PI * 1.5 # and how far it goes round.
const REDLINE := .92
## Middle and size of each tank; the wings are drawn as such.
const TANKS := {"FWD UPPER": Rect2(214, 64, 58, 44), "FWD": Rect2(206, 114, 74, 58), "REAR": Rect2(206, 316, 74, 58)}


static func engines(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	for side in 2:
		var top := Vector2(128 + side * 256, 146)
		_dial(on, pen, top, 88, jet.fan[side] / 105, jet.lit("LR"[side] + " OIL"))
		pen.text(top + Vector2(0, 24), "%.1f" % jet.fan[side], 23, .5)
		pen.text(top + Vector2(0, -40), "%.1f" % jet.nozzles[side], 19, .5)
		pen.flush(on, WHITE, 1, 3)
		pen.text(top + Vector2(0, 50), "NL", 17, .5)
		pen.text(top + Vector2(0, -14), "AJ", 17, .5)
		pen.flush(on, AMBER, 1, 2.8)
		var low := Vector2(128 + side * 256, 380)
		var hot: bool = jet.egt[side] > 980
		_dial(on, pen, low, 88, jet.egt[side] / 1100, hot)
		pen.text(low + Vector2(-8, -4), "TBT", 18, .5)
		pen.flush(on, AMBER, 1, 2.8)
		pen.text(low + Vector2(-8, 28), str(roundi(jet.egt[side])), 21, .5)
		pen.flush(on, ALARM if hot else WHITE, 1, 3)
	for row in [["FF", jet.supply, 36, .0166667], ["NH", jet.core, 272, 1.0]]:
		pen.text(Vector2(256, row[2]), row[0], 18, .5)
		pen.flush(on, AMBER, 1, 3)
		for side in 2:
			pen.text(Vector2(216 + side * 80, row[2]), "%.1f" % (row[1][side] * row[3]), 19, 1 - side)
		pen.flush(on, WHITE, 1, 3)
	pen.text(Vector2(256, 492), "APU %d" % roundi(jet.apu) if jet.apu > 1 else "APU OFF", 16, .5)
	pen.flush(on, LIME if jet.apu > 90 else WHITE, 1, 2.8)
	if jet.burning and flash(see, .6):
		plaque(on, Vector2(256, 312), "R ENGINE FIRE", 22, ALARM, true)


# A blue ring with a white arc up to the reading and a hand at its end.
static func _dial(on: Control, pen: Stroke, at: Vector2, radius: float, share: float, bad: bool) -> void:
	share = clampf(share, 0, 1)
	pen.arc(at, radius, FROM, FROM + SPAN, 64)
	pen.flush(on, BLUE, 1, 4.4)
	on.draw_arc(at, radius - 1, FROM, FROM + SPAN * share, 48, ALARM if bad or share > REDLINE + .04 else WHITE, 11, true)
	var mark := Vector2.from_angle(FROM + SPAN * REDLINE)
	pen.line(at + mark * (radius - 9), at + mark * (radius + 11))
	pen.flush(on, ALARM, 1, 4)
	var way := Vector2.from_angle(FROM + SPAN * share)
	pen.line(at + way * radius * .62, at + way * radius)
	pen.flush(on, WHITE, 1, 3)


static func fuel(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	var held := jet.cells()
	# Pipes first: from the wings to the rear group, and both groups down to the engines.
	pen.path([Vector2(120, 306), Vector2(120, 292), Vector2(366, 292), Vector2(366, 306)])
	pen.line(Vector2(243, 292), Vector2(243, 316))
	pen.path([Vector2(206, 143), Vector2(186, 143), Vector2(186, 440)])
	pen.path([Vector2(280, 345), Vector2(300, 345), Vector2(300, 440)])
	pen.line(Vector2(186, 404), Vector2(300, 404))
	for x: float in [186, 300]:
		pen.arc(Vector2(x, 424), 7, 0, TAU, 16)
		pen.path([Vector2(x - 7, 440), Vector2(x + 7, 440), Vector2(x, 452)], true)
	pen.path([Vector2(280, 84), Vector2(322, 84), Vector2(334, 70), Vector2(346, 74)])
	pen.flush(on, AQUA, 1, 2.8)
	for title: String in TANKS:
		var box: Rect2 = TANKS[title]
		var share: float = held[title] / (jet.INTERNAL * jet.CELLS[title])
		on.draw_rect(box, NIGHT)
		on.draw_rect(Rect2(box.position.x, box.end.y - box.size.y * share, box.size.x, box.size.y * share), TANK)
		pen.box(box)
		pen.text(box.get_center() + Vector2(0, 8), str(roundi(held[title] / 10) * 10), 18, .5)
	for side in 2:
		var way := Vector2(side * 2 - 1, 1)
		var root := Vector2(243, 0)
		var share: float = held["WING L" if side == 0 else "WING R"] / (jet.INTERNAL * jet.CELLS["WING L"])
		var shape := PackedVector2Array([root + Vector2(62, 306) * way, root + Vector2(148, 312) * way, root + Vector2(176, 352) * way, root + Vector2(62, 352) * way])
		on.draw_colored_polygon(shape, NIGHT)
		var cut := lerpf(352, 306, share)
		for part in Geometry2D.intersect_polygons(shape, PackedVector2Array([Vector2(0, cut), Vector2(SIZE, cut), Vector2(SIZE, 352), Vector2(0, 352)])):
			on.draw_colored_polygon(part, TANK)
		pen.path(shape, true)
		pen.text(root + Vector2(108, 340) * way, str(roundi(held["WING L" if side == 0 else "WING R"] / 10) * 10), 16, .5)
	pen.flush(on, WHITE, 1, 3)
	var low := jet.lit("FUEL LOW") or jet.lit("BINGO")
	pen.text(Vector2(18, 48), "%d KG" % (roundi(jet.fuel / 10) * 10), 24)
	pen.flush(on, AMBER if low else WHITE, 1, 3.4)
	pen.box(Rect2(350, 56, 58, 34))
	pen.text(Vector2(379, 81), "RDY", 17, .5)
	pen.text(Vector2(18, 80), "BINGO %d" % jet.bingo, 16)
	var away := jet.fuel / maxf(jet.flow, 1)
	pen.text(Vector2(18, 482), "FLOW %d KG/MIN" % roundi(jet.flow / 60), 16)
	pen.text(Vector2(494, 482), "%d:%02d TO GO" % [mini(int(away), 9), int(away * 60) % 60], 16, 1)
	for side in 2:
		pen.text(Vector2(174 + side * 138, 430), "%d'C" % roundi(78 + jet.core[side] * .15), 16, 1 - side)
	pen.flush(on, WHITE, 1, 2.8)


static func hydraulics(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	for side in 2:
		var x := 176.0 + side * 160
		var out := side * 2 - 1
		var bar := jet.bar(side)
		var litres := 13.6 - (2.4 if side == 1 and jet.burning else 0.0)
		pen.line(Vector2(x, 122), Vector2(x, 154))
		pen.line(Vector2(x, 256), Vector2(x, 300))
		pen.line(Vector2(x, 330), Vector2(x, 366))
		pen.arc(Vector2(x, 315), 15, 0, TAU, 28)
		pen.flush(on, LIME, 1, 2.8)
		_tube(on, pen, Rect2(x - 21, 64, 42, 58), litres / 15)
		_tube(on, pen, Rect2(x - 11, 154, 22, 102), bar / 310)
		_tube(on, pen, Rect2(x - 11, 366, 22, 102), bar * .985 / 310)
		pen.text(Vector2(x, 48), "LR"[side], 18, .5)
		for row in [["%.1f" % litres, 122 - 58 * litres / 15], [str(roundi(bar)), 256 - 102 * minf(bar / 310, 1)], [str(roundi(bar * .985)), 468 - 102 * minf(bar * .985 / 310, 1)]]:
			var near := x + out * (28 if row[1] < 124 else 18)
			pen.path([Vector2(near + out * 11, row[1] - 5), Vector2(near, row[1]), Vector2(near + out * 11, row[1] + 5)], true)
			pen.text(Vector2(near + out * 17, row[1] + 8), row[0], 17, 1 - side)
		pen.flush(on, AMBER if jet.lit("LR"[side] + " HYD") else WHITE, 1, 2.8)
		pen.text(Vector2(x + out * 34, 322), "AUTO", 16, 1 - side)
		# Temperature of the fluid.
		var scale := x + out * 126
		var heat := clampf(38 + jet.core[side] * .5, 38, 96)
		pen.line(Vector2(scale, 64), Vector2(scale, 150))
		for i in 3:
			pen.line(Vector2(scale - 6, 64 + i * 43), Vector2(scale + 6, 64 + i * 43))
		pen.flush(on, LIME, 1, 2.8)
		pen.text(Vector2(scale, 48), "'C", 16, .5)
		pen.text(Vector2(scale + out * 12, 156 - heat), str(roundi(heat)), 15, 1 - side)
		pen.flush(on, WHITE, 1, 2.6)
	for row in [["QTY\nLTR", 86], ["FLT\nCONT\nPRES", 184], ["ISOL", 322], ["UTIL\nPRES", 408]]:
		var lines: PackedStringArray = row[0].split("\n")
		for i in lines.size():
			pen.text(Vector2(256, row[1] + i * 25), lines[i], 17, .5)
	pen.flush(on, WHITE, 1, 2.8)


static func _tube(on: Control, pen: Stroke, box: Rect2, share: float) -> void:
	share = clampf(share, 0, 1)
	on.draw_rect(Rect2(box.position.x, box.end.y - box.size.y * share, box.size.x, box.size.y * share), TANK)
	pen.box(box)
	pen.flush(on, LIME, 1, 2.8)
	pen.line(box.position + Vector2(2, box.size.y * .5), Vector2(box.end.x - 2, box.position.y + box.size.y * .5))
	pen.flush(on, WHITE, 1, 2.6)
