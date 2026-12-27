extends "res://flight/cockpit/widow_pages/signs.gd"
## VMS, FUEL and TEST: the jet from above with its surfaces or its tanks, and what reports.
const NOSE := Vector2(170, 76)
const DATA := Vector2(300, 96) # Of the first line at the right,
const WIDE := 180.0 # and how far its readings stand from the names.
const STEP := 31.0
## Hinge of each surface, inner and outer end, and how far its edge lies behind it, in feet.
const HINGES := {"LEF": [Vector2(9.2, 32.6), Vector2(21, 42.6), -2.0], "FLAP": [Vector2(10.4, 51.2), Vector2(14.6, 47.7), 3.0],
	"AIL": [Vector2(15.4, 47), Vector2(20.8, 42.6), 3.0], "TAIL": [Vector2(11.4, 55.4), Vector2(16.2, 60), 4.0]}
## Middle and size of each tank, in feet.
const TANKS := {"F1": Rect2(0, 27, 6, 7), "F2": Rect2(0, 36.5, 7, 9), "WING": Rect2(12, 42, 6.6, 5), "AFT": Rect2(6.4, 48, 4.4, 8)}
const WHEELS := [Vector2(0, 17), Vector2(-6, 44), Vector2(6, 44)]
## Equipment and the fault that stops it.
const UNITS := [["VMS 1", ""], ["VMS 2", "VMS"], ["MISSION", ""], ["RADAR", "-"], ["INS", ""], ["BRAKES", "BBW"], ["L ENGINE", "L GEN"], ["R ENGINE", "R GEN"],
	["L HYD", "L HYD"], ["R HYD", "R HYD"], ["COOLING", "ECS"], ["SKIN", "SKIN"]]


static func surfaces(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	jet_above(on, pen, NOSE)
	var angles := jet.surfaces()
	for title: String in HINGES:
		var hinge: Array = HINGES[title]
		for i in 2:
			var angle: float = angles[title][i]
			var side := i * 2 - 1
			# The deeper the colour, the further the surface stands from rest.
			var plate := PackedVector2Array([spot(hinge[0], NOSE, side), spot(hinge[1], NOSE, side),
				spot(hinge[1] + Vector2(0, hinge[2]), NOSE, side), spot(hinge[0] + Vector2(0, hinge[2]), NOSE, side)])
			on.draw_colored_polygon(plate, Color(ICE, .14 + .8 * clampf(absf(angle) / 22, 0, 1)))
			pen.path(plate, true)
	pen.flush(on, ICE, 1, 1.8)
	if see.gear:
		for wheel: Vector2 in WHEELS:
			on.draw_circle(spot(wheel, NOSE), 6, GREEN, true, -1, true)
	var state := "FAIL" if jet.lit("BBW") else ("DEGD" if jet.lit("VMS") else "OK")
	entry(on, pen, DATA, WIDE, "VMS", state, GREEN if state == "OK" else AMBER)
	for i in 4:
		var title: String = ["LEF", "FLAP", "AIL", "TAIL"][i]
		var pair: Array = angles[title]
		entry(on, pen, DATA + Vector2(0, (i + 1) * STEP), WIDE, title, "%d  %d" % [roundi(pair[0]), roundi(pair[1])], ICE)
	entry(on, pen, DATA + Vector2(0, 5 * STEP), WIDE, "AOA", "%.1f" % jet.alpha)
	entry(on, pen, DATA + Vector2(0, 6 * STEP), WIDE, "LOAD", "%.1f G" % jet.load)
	for i in 2:
		entry(on, pen, DATA + Vector2(0, (7 + i) * STEP), WIDE, "LR"[i] + " HYD", str(roundi(jet.psi(i) / 50) * 50), AMBER if jet.lit("LR"[i] + " HYD") else WHITE)
	# What the pilot asks for.
	var cross := Vector2(432, 408)
	pen.box(Rect2(cross - Vector2(46, 32), Vector2(92, 64)))
	pen.line(cross - Vector2(46, 0), cross + Vector2(46, 0))
	pen.line(cross - Vector2(0, 32), cross + Vector2(0, 32))
	pen.flush(on, Color(GREEN, .7), 1, 2)
	on.draw_circle(cross + jet.stick * Vector2(40, 27), 6, GOLD, true, -1, true)
	pen.text(Vector2(DATA.x, 414), "STICK", 17)
	pen.flush(on, GREEN, 1, 2.6)


static func fuel(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	jet_above(on, pen, NOSE)
	var held := jet.cells()
	for title: String in jet.CELLS:
		var place: Rect2 = TANKS[title.get_slice(" ", 0)]
		var side := -1 if title.ends_with("L") else 1
		var room := place.size * SCALE
		var box := Rect2(spot(place.position, NOSE, side) - room * .5, room)
		var share: float = held[title]
		on.draw_rect(Rect2(box.position.x, box.end.y - room.y * share, room.x, room.y * share), Color(ICE, .8))
		pen.box(box)
	pen.flush(on, ICE, 1, 2.2)
	var low := jet.lit("FUEL LOW") or jet.lit("BINGO")
	var hours := jet.fuel / maxf(jet.flow, 1)
	var rows := [["TOTAL", str(roundi(jet.fuel / 10) * 10)], ["BINGO", str(roundi(jet.bingo))], ["FLOW", str(roundi(jet.flow / 100) * 100)],
		["TIME", "%d:%02d" % [mini(int(hours), 9), int(hours * 60) % 60]], ["RNG KM", str(mini(9999, roundi(hours * see.speed * 3.6)))],
		["CG %", "%.1f" % jet.balance()]]
	for i in rows.size():
		entry(on, pen, DATA + Vector2(0, i * 38), WIDE, rows[i][0], rows[i][1], AMBER if low and i == 0 else WHITE)
	# Where the centre of gravity may lie.
	var bar := Rect2(DATA + Vector2(0, 226), Vector2(WIDE, 16))
	pen.box(bar)
	pen.flush(on, GREEN, 1, 2.2)
	on.draw_rect(Rect2(bar.position.x + bar.size.x * .2, bar.position.y + 3, bar.size.x * .6, 10), Color(GREEN, .35))
	var x := bar.position.x + bar.size.x * clampf(inverse_lerp(20, 33, jet.balance()), 0, 1)
	on.draw_colored_polygon([Vector2(x, bar.position.y + 2), Vector2(x + 9, bar.position.y - 13), Vector2(x - 9, bar.position.y - 13)], GOLD)
	for i in 2:
		pen.text(Vector2(DATA.x, 376 + i * 30), "%s %d%%" % ["LR"[i], roundi(jet.core[i])], 18)
		pen.text(Vector2(DATA.x + WIDE, 376 + i * 30), "%d C" % (roundi(jet.egt[i] / 10) * 10), 18, 1)
	pen.flush(on, GREEN, 1, 2.8)


static func tests(on: Control, pen: Stroke, see: Picture) -> void:
	pen.text(Vector2(256, 96), "SELF TEST", 23, .5)
	pen.flush(on, WHITE, 1, 3.2)
	for i in UNITS.size():
		var at := Vector2(24 + i / 6 * 240, 146 + i % 6 * 46)
		var radar: bool = UNITS[i][1] == "-"
		var bad: bool = not see.nav.radar if radar else see.systems.lit(UNITS[i][1])
		pen.text(at, UNITS[i][0], 19)
		pen.text(at + Vector2(216, 0), ("STBY" if radar else "FAIL") if bad else "GO", 21, 1)
		pen.flush(on, AMBER if bad else GREEN, 1, 3)
