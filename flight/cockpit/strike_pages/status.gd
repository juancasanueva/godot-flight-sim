extends "res://flight/cockpit/viper_pages/look.gd"
## ENG and BIT, and the cautions that stand over the other pages.
const Systems := preload("res://flight/cockpit/strike_systems.gd")
## Equipment and the lamp that reports its failure.
const UNITS := [["CC", "AV BIT"], ["RDR", ""], ["INS", ""], ["CAS", "FLT CONTR"], ["EEC L", "FIRE L"], ["EEC R", "ENGINE"],
	["HYD", "HYD"], ["L GEN", "L GEN"], ["R GEN", "R GEN"], ["TF", "TF FAIL"], ["ECS", "DSP FLO LO"], ["PACS", ""]]


static func engines(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	pen.text(Vector2(56, 70), "ENGINE", 21)
	pen.text(Vector2(300, 70), "L", 21, .5)
	pen.text(Vector2(404, 70), "R", 21, .5)
	var rows := [["RPM%", jet.core, 1], ["TEMP C", jet.egt, 5], ["FF/PPH", jet.supply, 100], ["NOZ POS%", jet.nozzles, 5], ["OIL PSI", jet.pressure, 1]]
	for i in rows.size():
		var y := 112.0 + i * 34
		pen.text(Vector2(56, y), rows[i][0], 20)
		for side in 2:
			pen.text(Vector2(330 + side * 106, y), str(roundi(rows[i][1][side] / rows[i][2]) * int(rows[i][2])), 22, 1)
	pen.flush(on, GREEN, 1, 3)
	pen.text(Vector2(256, 306), "CRUISE DATA", 20, .5)
	var hours: float = jet.fuel / maxf(jet.flow, 1)
	var lines := [["RANGE KM", str(mini(9999, roundi(hours * see.speed * 3.6)))], ["TIME", "%02d:%02d" % [mini(int(hours), 99), int(hours * 60) % 60]],
		["MACH", "%.2f" % jet.mach], ["FUEL LB", str(roundi(jet.fuel / 10) * 10)]]
	for i in lines.size():
		pen.text(Vector2(56, 342 + i * 31), lines[i][0], 20)
		pen.text(Vector2(436, 342 + i * 31), lines[i][1], 22, 1)
	pen.flush(on, GREEN, 1, 3)


static func tests(on: Control, pen: Stroke, see: Picture) -> void:
	pen.text(Vector2(256, 60), "BUILT IN TEST", 23, .5)
	pen.flush(on, WHITE, 1, 3.2)
	for i in UNITS.size():
		var at := Vector2(34 + i / 6 * 236, 122 + i % 6 * 50)
		var bad: bool = see.systems.lit(UNITS[i][1]) or UNITS[i][0] == "RDR" and not see.nav.radar
		pen.text(at, UNITS[i][0], 21)
		pen.text(at + Vector2(198, 0), ("STBY" if UNITS[i][0] == "RDR" else "FAIL") if bad else "GO", 21, 1)
		pen.flush(on, AMBER if bad else GREEN, 1, 3)


## Three columns on a dark block, the newest at the top.
static func cautions(on: Control, pen: Stroke, see: Picture) -> void:
	var lines := (see.systems as Systems).advisories().slice(0, 9)
	if lines.is_empty():
		return
	var rows := ceili(lines.size() / 3.0)
	var block := Rect2(6, 462 - rows * 26, 472, rows * 26 + 10)
	on.draw_rect(block, BACK)
	for i in lines.size():
		pen.text(Vector2(16 + i % 3 * 156, block.position.y + 24 + i / 3 * 26), lines[i], 13)
	pen.flush(on, AMBER, 1, 2.6)
