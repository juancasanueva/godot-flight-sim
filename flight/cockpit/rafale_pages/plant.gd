extends "res://flight/cockpit/rafale_pages/signs.gd"
## The pages of the jet itself: ENG with four arcs for each engine, FUEL with the tanks and their
## pipes, HYDR with both circuits and the control surfaces, MISC and WDNS.
const FROM := PI * .82 # Where an arc begins,
const SPAN := PI * 1.18 # and how far it goes round.
const REDLINE := .93
## Tanks as they lie in the page: the forward pair above the wings', the feeders inside of them.
const TANKS := {"FORWARD L": Rect2(40, 62, 38, 86), "FORWARD R": Rect2(434, 62, 38, 86), "WING L": Rect2(40, 182, 38, 86), "WING R": Rect2(434, 182, 38, 86),
	"FEEDER L": Rect2(134, 182, 38, 86), "FEEDER R": Rect2(340, 182, 38, 86), "CENTRE": Rect2(238, 204, 36, 38)}


static func engines(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	for side in 2:
		var x := 92.0 + side * 328
		var bad: bool = jet.burning and side == 1
		var hot: bool = jet.egt[side] > 960
		_arc(on, pen, Vector2(x, 98), jet.fan[side] / 104, "%d" % roundi(jet.fan[side]), "N1", bad)
		_arc(on, pen, Vector2(x, 198), jet.egt[side] / 1000, "%d" % roundi(jet.egt[side]), "T49", hot)
		_arc(on, pen, Vector2(x, 298), jet.core[side] / 104, "%d" % roundi(jet.core[side]), "N2", bad)
		_petals(on, pen, Vector2(x, 398), jet.nozzles[side])
		var in_ := 190.0 + side * 132
		say(on, pen, Vector2(in_, 216), str(roundi(jet.supply[side] / 60)), 24, LIME, .5)
		say(on, pen, Vector2(in_, 300), str(roundi(38 + jet.core[side] * .6)), 24, LIME, .5)
		var oil: float = jet.pressure[side] * Systems.OIL_BAR
		say(on, pen, Vector2(in_, 384), "%.1f" % oil, 24, ALARM if jet.lit("OIL " + "LR"[side]) else LIME, .5)
	for row in [["F/F", 214], ["TT", 298], ["OIL", 382]]:
		pen.text(Vector2(256, row[1]), row[0], 19, .5)
	pen.flush(on, PAPER, 1, 2.6)
	say(on, pen, Vector2(256, 236), "KG/MIN", 11, Color(PAPER, .7), .5)
	say(on, pen, Vector2(256, 404), "BAR", 11, Color(PAPER, .7), .5)
	if jet.apu > 1:
		say(on, pen, Vector2(256, 96), "APU %d" % roundi(jet.apu), 20, LIME if jet.apu > 90 else AMBER, .5)
	var wet: bool = see.throttle > jet.MILITARY and jet.core[0] > jet.GENERATOR
	if wet:
		say(on, pen, Vector2(256, 136), "REHEAT", 18, YELLOW, .5)
	if jet.burning and flash(see, .6):
		key(on, pen, Rect2(166, 152, 180, 34), "R ENG FIRE", false, 19, ALARM)


# A white arc with a green one inside that grows to the reading, and the mark of the limit.
static func _arc(on: Control, pen: Stroke, at: Vector2, share: float, reading: String, title: String, bad: bool) -> void:
	share = clampf(share, 0, 1)
	pen.arc(at, 45, FROM, FROM + SPAN, 40)
	var mark := Vector2.from_angle(FROM + SPAN * REDLINE)
	for turn in [-.05, .05]:
		var way: Vector2 = mark.rotated(turn)
		pen.line(at + way * 38, at + way * 56)
	pen.flush(on, PAPER, 1, 2.8)
	on.draw_arc(at, 38, FROM, FROM + SPAN * share, 36, ALARM if bad else LIME, 7, true)
	say(on, pen, at + Vector2(0, 5), reading, 20 if reading.length() < 3 else 18, ALARM if bad else LIME, .5)
	say(on, pen, at + Vector2(0, 33), title, 17, PAPER, .5)


# The nozzle: petals that open from behind.
static func _petals(on: Control, pen: Stroke, at: Vector2, open: float) -> void:
	pen.arc(at, 45, FROM, FROM + SPAN, 40)
	pen.flush(on, PAPER, 1, 2.8)
	var inner := lerpf(18, 36, clampf(open / 90, 0, 1))
	pen.arc(at, inner, FROM, FROM + SPAN, 32)
	for i in 8:
		var way := Vector2.from_angle(FROM + SPAN * i / 7.0)
		pen.line(at + way * inner, at + way * 41)
	pen.flush(on, LIME, 1, 2.6)
	say(on, pen, at + Vector2(0, 34), str(roundi(open)), 20, LIME, .5)
	say(on, pen, at + Vector2(0, 55), "A8", 17, PAPER, .5)


static func fuel(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	var held := jet.cells()
	# The outer tanks feed the inner ones, and those the engines.
	for s in [-1, 1]:
		for pipe: Array in [[Vector2(178, 105), Vector2(148, 105), Vector2(148, 250), Vector2(178, 250)], [Vector2(148, 224), Vector2(122, 224)],
				[Vector2(84, 190), Vector2(0, 190)], [Vector2(84, 256), Vector2(13, 256)]]:
			var line := PackedVector2Array()
			for point: Vector2 in pipe:
				line.append(Vector2(256 + s * point.x, point.y))
			pen.path(line)
		pen.path([Vector2(256 + s * 122, 224), Vector2(256 + s * 131, 218), Vector2(256 + s * 131, 230)], true)
	pen.arc(Vector2(256, 256), 13, 0, TAU, 24)
	pen.line(Vector2(256, 243), Vector2(256, 269))
	for i in 3:
		if jet.outside[i]:
			pen.path([Vector2(214 + i * 42, 90), Vector2(214 + i * 42, 190), Vector2(256, 190), Vector2(256, 204)])
	pen.flush(on, PAPER, 1, 2.4)
	for i in 3:
		if jet.outside[i]:
			_ball(on, pen, Vector2(214 + i * 42, 74), 16, jet.spare())
	for title: String in TANKS:
		_tank(on, pen, TANKS[title], held[title] / Systems.room(title))
	var sides := jet.sides()
	for side in 2:
		var x := 205.0 + side * 102
		say(on, pen, Vector2(x, 216), "GAUG", 14, LIME, .5)
		say(on, pen, Vector2(x, 238), str(roundi(sides[side])), 16, LIME, .5)
		# Down to the engine, past its pump.
		var down := 178.0 + side * 156
		pen.arc(Vector2(down, 304), 13, 0, TAU, 24)
		pen.line(Vector2(down, 317), Vector2(down, 404))
		pen.line(Vector2(down, 268), Vector2(down, 291))
		pen.path([Vector2(down - 6, 404), Vector2(down + 6, 404), Vector2(down, 415)], true)
		pen.flush(on, LIME, 1, 2.4)
		say(on, pen, Vector2(down, 310), "P", 13, LIME, .5)
		say(on, pen, Vector2(down + (30 if side == 0 else -30), 300), "F/F", 14, LIME, float(side))
		say(on, pen, Vector2(down + (30 if side == 0 else -30), 322), str(roundi(jet.supply[side] / 60)), 16, LIME, float(side))
	pen.line(Vector2(178, 344), Vector2(334, 344))
	pen.arc(Vector2(256, 344), 12, 0, TAU, 24)
	pen.line(Vector2(256, 332), Vector2(256, 356))
	pen.flush(on, LIME, 1, 2.4)
	pen.path([Vector2(8, 298), Vector2(136, 298), Vector2(136, 448)])
	pen.line(Vector2(8, 372), Vector2(136, 372))
	pen.line(Vector2(8, 448), Vector2(504, 448))
	pen.flush(on, PAPER, 1, 2.2)
	var low := jet.lit("CAUTION FUEL") or jet.lit("CAUTION BINGO")
	say(on, pen, Vector2(126, 330), "GAUGE", 18, LIME, 1)
	say(on, pen, Vector2(126, 362), str(roundi(jet.fuel)), 24, AMBER if low else LIME, 1)
	say(on, pen, Vector2(126, 404), "RMN", 18, LIME, 1)
	say(on, pen, Vector2(126, 436), str(roundi(jet.fuel - .4 * jet.LEVEL)), 24, MAGENTA, 1)
	var minutes := maxf(0, jet.fuel - jet.bingo) / maxf(jet.flow, 1) * 60
	say(on, pen, Vector2(422, 372), "TTB", 18, LIME, 1)
	say(on, pen, Vector2(500, 372), "%d:%02d" % [mini(int(minutes / 60), 9), int(minutes) % 60], 18, PAPER, 1)
	say(on, pen, Vector2(500, 404), "BINGO", 18, AMBER if jet.lit("CAUTION BINGO") else LIME, 1)
	say(on, pen, Vector2(500, 436), str(roundi(jet.bingo)), 22, MAGENTA, 1)


static func _tank(on: Control, pen: Stroke, box: Rect2, share: float) -> void:
	share = clampf(share, 0, 1)
	pen.box(box)
	pen.flush(on, LIME, 1, 2)
	on.draw_rect(Rect2(box.position.x, box.end.y - box.size.y * share, box.size.x, box.size.y * share), LIME)


# A drop tank seen from the front.
static func _ball(on: Control, pen: Stroke, at: Vector2, radius: float, share: float) -> void:
	var skin := PackedVector2Array()
	var cut := at.y + radius * (1 - 2 * share)
	for i in 33:
		var point := at + Vector2.from_angle(i * TAU / 32) * radius
		skin.append(Vector2(point.x, maxf(point.y, cut)))
	if share > .04:
		on.draw_colored_polygon(skin.slice(0, 32), LIME)
	pen.arc(at, radius, 0, TAU, 32)
	pen.flush(on, LIME, 1, 2.4)


static func hydraulics(on: Control, pen: Stroke, see: Picture) -> void:
	const MID := Vector2(256, 262)
	const TALL := 206.0
	var jet: Systems = see.systems
	pen.path(outline(HALF, MID, TALL), true)
	pen.flush(on, PAPER, 1, 2.2)
	var turned_ := jet.surfaces()
	var weak: Array = [jet.bar(0) < jet.WEAK, jet.bar(1) < jet.WEAK]
	for side in 2:
		var s := side * 2 - 1
		var tone := ALARM if weak[side] else (AMBER if jet.lit("CAUTION FCS") and side == 1 else LIME)
		# Each surface grows or shrinks with its angle, as it looks from above.
		for item in [
				["CANARD", [Vector2(.13, -.50), Vector2(.33, -.29)], [Vector2(.13, -.25), Vector2(.33, -.21)]],
				["INNER", [Vector2(.17, .56), Vector2(.44, .56)], [Vector2(.17, .685), Vector2(.44, .645)]],
				["OUTER", [Vector2(.45, .56), Vector2(.715, .56)], [Vector2(.45, .643), Vector2(.715, .605)]],
				["SLAT", [Vector2(.25, -.08), Vector2(.68, .43)], [Vector2(.25, -.02), Vector2(.68, .49)]]]:
			var angle: float = turned_[item[0]][side]
			var reach := clampf(angle * .0042, -.07, .07)
			var shape := PackedVector2Array()
			for point: Vector2 in item[1] + [item[2][1] + Vector2(0, reach), item[2][0] + Vector2(0, reach)]:
				shape.append(MID + point * Vector2(s, 1) * TALL)
			on.draw_colored_polygon(shape, Color(tone, .92))
		say(on, pen, MID + Vector2(s * 80, -78), "%d" % roundi(turned_.CANARD[side]), 15, tone, .5)
		say(on, pen, MID + Vector2(s * 58, 164), "%d" % roundi(turned_.INNER[side]), 15, tone, .5)
		say(on, pen, MID + Vector2(s * 122, 156), "%d" % roundi(turned_.OUTER[side]), 15, tone, .5)
	var rudder := Vector2.DOWN.rotated(deg_to_rad(-turned_.RUDDER[0] * 2))
	var root := MID + Vector2(0, .58 * TALL)
	on.draw_colored_polygon([root - rudder.orthogonal() * 9, root + rudder.orthogonal() * 9, root + rudder * 62 + rudder.orthogonal() * 3, root + rudder * 62 - rudder.orthogonal() * 3], LIME)
	for side in 2:
		var x := 12.0 + side * 488
		var pressure := roundi(jet.bar(side))
		var ink := ALARM if weak[side] else LIME
		say(on, pen, Vector2(x, 152), "CIRCUIT %d" % (side + 1), 17, PAPER, float(side))
		var rows := [["SERV", pressure], ["ANC", pressure + (3 if pressure else 0)], ["TEMP", roundi(24 + jet.core[side] * .42)]]
		for i in rows.size():
			var words: String = "%s %d" % rows[i] if side == 0 else "%d %s" % [rows[i][1], rows[i][0]]
			say(on, pen, Vector2(x, 178 + i * 25), words, 17, ink, float(side))
	say(on, pen, Vector2(12, 74), "NORMAL U/C", 17, LIME)
	say(on, pen, Vector2(12, 100), ["GEAR UP", "GEAR MOVES", "GEAR DOWN"][0 if jet.wheels == 0 else 2 if jet.wheels == 1 else 1], 17, AMBER if jet.wheels > 0 and jet.wheels < 1 else LIME)
	# Three wheels, on their line when they are down.
	for i in 3:
		var at := Vector2(384 + i * 42, 84 - 14 * (1 - jet.wheels))
		pen.arc(at, 13, 0, TAU, 24)
		pen.flush(on, AMBER if jet.wheels > 0 and jet.wheels < 1 else LIME if jet.wheels == 1 else PAPER, 1, 2.6)
	pen.line(Vector2(362, 99), Vector2(490, 99))
	pen.flush(on, PAPER, 1, 2.2)
	say(on, pen, Vector2(12, 262), "PARK %d" % (jet.BRAKES if jet.parked else 0), 17, LIME)
	say(on, pen, Vector2(500, 262), "HOOK " + ("DOWN" if jet.hook else "UP"), 17, YELLOW if jet.hook else LIME, 1)
	say(on, pen, MID + Vector2(0, -12), "BRK", 15, LIME if not see.braking else YELLOW, .5)


static func misc(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	var cabin := maxf(0, minf(see.panel.altitude_ft, 8000 + maxf(0, see.panel.altitude_ft - 25000) * .45))
	if jet.lit("CAUTION OXY"):
		cabin = see.panel.altitude_ft
	var rows := [
		["GEN LEFT", "OFF" if jet.lit("CAUTION GEN L") else "115 V", jet.lit("CAUTION GEN L")],
		["GEN RIGHT", "OFF" if jet.lit("CAUTION GEN R") else "115 V", jet.lit("CAUTION GEN R")],
		["BATTERY", "28.0 V", false],
		["APU", "%d" % roundi(jet.apu) if jet.apu > 1 else "OFF", false],
		["OXYGEN", "LOW" if jet.lit("CAUTION OXY") else "OK", jet.lit("CAUTION OXY")],
		["CABIN", "%d FT" % (roundi(cabin / 100) * 100), false],
		["RBE2", "ON" if see.nav.radar else "STANDBY", not see.nav.radar],
		["OUTSIDE AIR", "%d'C" % roundi(15 - see.panel.altitude_ft * .00198), false]]
	for i in rows.size():
		var y := 100 + i * 44
		say(on, pen, Vector2(56, y), rows[i][0], 20, PAPER)
		say(on, pen, Vector2(456, y), rows[i][1], 20, AMBER if rows[i][2] else LIME, 1)
	for i in rows.size() - 1:
		pen.line(Vector2(56, 116 + i * 44), Vector2(456, 116 + i * 44))
	pen.flush(on, Color(PAPER, .22), 1, 1.4)


static func warnings(on: Control, pen: Stroke, see: Picture) -> void:
	var list: Array = (see.systems as Systems).messages()
	if list.is_empty():
		say(on, pen, Vector2(256, 256), "NO WARNINGS", 26, LIME, .5)
		return
	for i in mini(list.size(), 11):
		var level_: int = list[i][1]
		var y := 92 + i * 35
		on.draw_rect(Rect2(56, y - 24, 6, 28), LEVELS[level_])
		say(on, pen, Vector2(80, y), list[i][0], 22, LEVELS[level_])
		say(on, pen, Vector2(456, y), ["WARN", "CAUT", "ADV"][level_], 15, Color(LEVELS[level_], .8), 1)
