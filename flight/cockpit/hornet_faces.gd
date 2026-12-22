extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the Hornet's combiner, its touchscreen, the engine and fuel
## display, the caution lights and the threat scope.
const Systems := preload("res://flight/cockpit/hornet_systems.gd")
const TOUCH := Rect2(512, 0, 536, 416) # Up-front control display.
const ENGINE := Rect2(1056, 0, 460, 356)
const CAUTIONS := Rect2(1056, 364, 444, 312)
const SCOPE_FACE := Rect2(512, 424, 288, 288)
const HEIGHT := Rect2(808, 424, 240, 90)
const BARO := Rect2(808, 522, 170, 60)

const CAPTIONS := [
	"CK SEAT", "APU ACC", "BATT SW",
	"FCS HOT", "GEN TIE", "CABIN",
	"FUEL LO", "FCES", "CK ECS",
	"L GEN", "R GEN", ""]
const LIT := Color("5dff86")
const PALE := Color("e6fff0")
const PIXELS := 9.0 # Of the heading scale, for each degree.
const DEGREE_ := 33.5 # Pixels of the combiner for each degree near its middle.
const ALPHA_SIGN := [Vector2(8, -6), Vector2(3, 3), Vector2(-2, 6), Vector2(-6, 3), Vector2(-6, -3), Vector2(-2, -6), Vector2(3, -3), Vector2(8, 6)]

var notes := {} # Captions that the aircraft lights by itself.
var testing := false # Every light on.
var _peak := 1.0


func _draw() -> void:
	ink = Color("b8ebd9") if panel.night else Color("eaeadf")
	draw_set_transform(Vector2.ZERO)
	for face: Rect2 in [TOUCH, ENGINE, SCOPE_FACE]:
		draw_rect(face, Color("05090c"))
	_drum(HEIGHT, "%05d" % (panel.altitude_ft / 10 * 10), 62)
	_drum(BARO, "2992", 40)
	_cautions(panel.powered)
	if not panel.powered:
		return
	_combiner()
	_threats(SCOPE_FACE)
	_touchscreen()
	_engines()


# --- Head-up display -------------------------------------------------------------------

func _combiner() -> void:
	var jet: Systems = see.systems
	_peak = maxf(_peak, jet.load)
	draw_set_transform(COMBINER.get_center())
	var nose := _on_glass(Vector3.FORWARD)
	var path := _on_glass(see.path)
	if path == Vector2.INF:
		path = nose
	path = path.clamp(Vector2(-150, -170), Vector2(150, 165))
	_ladder(Vector2(150, 148))
	_marker(path)
	_pen.flush(self, GREEN, 1, 2.9)
	if see.gear:
		_approach(nose, path, jet)
	_headings()
	# Boxed speed and height at eye level, with the vertical speed on top.
	for item in [[-226.0, 92.0, str(panel.speed_kt), 24], [112.0, 114.0, str(panel.altitude_ft), 24]]:
		_pen.box(Rect2(item[0], -112, item[1], 38))
		_symbols(item[0] + item[1] - 9, -93, item[2], item[3], 1)
	_symbols(218, -128, "%d" % (roundi(panel.climb * 19.685) * 10), 17, 1)
	if panel.clearance_ft < 5000:
		_symbols(222, -56, "%d R" % panel.clearance_ft, 18, 1)
	for point in ALPHA_SIGN.size() - 1:
		_pen.line(Vector2(-210, -2) + ALPHA_SIGN[point], Vector2(-210, -2) + ALPHA_SIGN[point + 1])
	_symbols(-192, -2, "%.1f" % jet.alpha, 19, 0)
	_symbols(-216, 25, "M %.2f" % jet.mach, 19, 0)
	_symbols(-214, 52, "G %.1f" % jet.load, 19, 0)
	if _peak > 4:
		_symbols(-190, 79, "%.1f" % _peak, 19, 0)
	_weapon()
	_pen.flush(self, GREEN, 1, 3)
	_bank()
	_break_away()


# Thirty degrees of heading above everything else, with a mark for the next waypoint.
func _headings() -> void:
	const Y := -196.0
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 5) - 3
	for i in 8:
		var mark := (first + i) * 5
		var x := (mark - hdg) * PIXELS
		if absf(x) > 137:
			continue
		_pen.line(Vector2(x, Y), Vector2(x, Y - (11 if mark % 10 == 0 else 6)))
		if mark % 10 == 0:
			_symbols(x, Y - 24, "%03d" % posmod(mark, 360), 17)
	_pen.path([Vector2(-8, Y + 15), Vector2(0, Y + 4), Vector2(8, Y + 15)])
	if panel.avionics.route.is_empty():
		return
	var line := panel.avionics.route[0] - Vector2(see.position.x, see.position.z)
	var off := rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI))
	var at := clampf(off * PIXELS, -137, 137)
	_pen.line(Vector2(at - 3, Y + 4), Vector2(at - 3, Y + 20))
	_pen.line(Vector2(at + 3, Y + 4), Vector2(at + 3, Y + 20))
	# A diamond stands on the waypoint itself.
	var spot := _on_glass((see.frame.transposed() * (Vector3(line.x, -see.position.y, line.y))).normalized())
	if spot != Vector2.INF and absf(spot.x) < 220 and absf(spot.y) < 210:
		_pen.path([spot + Vector2(0, -10), spot + Vector2(10, 0), spot + Vector2(0, 10), spot + Vector2(-10, 0)], true)


## Height of the bracket beside the flight path, in pixels: the pilot flies the marker
## into its middle, which is where the angle of attack is right.
static func bracket(alpha: float, band: Vector2) -> float:
	return clampf(-(alpha - (band.x + band.y) * .5) * DEGREE_, -90, 90)


func _approach(nose: Vector2, path: Vector2, jet: Systems) -> void:
	# The waterline shows where the nose points.
	_pen.path([nose + Vector2(-26, 0), nose + Vector2(-11, 0), nose + Vector2(-6, 11), nose, nose + Vector2(6, 11), nose + Vector2(11, 0), nose + Vector2(26, 0)])
	var half := (jet.on_speed.y - jet.on_speed.x) * .5 * DEGREE_
	var middle := path + Vector2(-46, bracket(jet.alpha, jet.on_speed))
	_pen.line(middle + Vector2(0, -half), middle + Vector2(0, half))
	for y in [-half, 0, half]:
		_pen.line(middle + Vector2(0, y), middle + Vector2(12, y))
	_pen.flush(self, GREEN, 1, 3)


func _weapon() -> void:
	var nav := panel.avionics
	if see.weapon:
		var left := -1
		for item in see.weapons:
			if item.selected:
				left = item.count
		_symbols(0, 172, see.weapon + (" %d" % left if left >= 0 else ""), 21)
		if not nav.armed:
			_pen.line(Vector2(-60, 187), Vector2(60, 157))
			_pen.line(Vector2(-60, 157), Vector2(60, 187))
	if see.target:
		_symbols(208, 98, "%d VC" % see.closure(see.target), 19, 1)
		_symbols(208, 125, "%s RNG" % Look.range_text(see.target.distance), 19, 1)
	elif nav.guidance and not nav.route.is_empty():
		var away := Vector2(see.position.x, see.position.z).distance_to(nav.route[0])
		_symbols(208, 125, "%s %s" % [Look.range_text(away), nav.guidance.get_slice(" ", 0)], 19, 1)
	if see.flares >= 0:
		_symbols(-208, 125, "F%d C%d" % [see.flares, see.chaff], 17, 0)


# Bank scale at the foot of the glass.
func _bank() -> void:
	for at in [-45, -30, -15, 0, 15, 30, 45]:
		var way := Vector2.DOWN.rotated(deg_to_rad(at))
		_pen.line(way * 212, way * (226 if at % 45 == 0 else 220))
	var low := Vector2.DOWN.rotated(clampf(panel.bank, -.82, .82))
	_pen.path([low * 210, low * 198 + low.orthogonal() * 7, low * 198 - low.orthogonal() * 7], true)
	_pen.flush(self, GREEN, 1, 2.6)


# --- Touchscreen -----------------------------------------------------------------------

func _touchscreen() -> void:
	const COLUMN := 107.2
	const ROW := 83.2
	draw_set_transform(TOUCH.position)
	var nav := panel.avionics
	# The scratchpad shows where the jet is going.
	draw_rect(Rect2(4, 4, 3 * COLUMN - 8, ROW - 8), Color("0d1c18"))
	_pen.box(Rect2(4, 4, 3 * COLUMN - 8, ROW - 8))
	_pen.flush(self, LIT, 1, 2.6)
	if nav.guidance and not nav.route.is_empty():
		var line := nav.route[0] - Vector2(see.position.x, see.position.z)
		_symbols(16, 28, nav.guidance.get_slice(" ", 0), 25, 0)
		_symbols(16, 60, "%03d'" % Look.degrees(atan2(line.x, -line.y)), 23, 0)
		_symbols(304, 60, Look.range_text(line.length()) + " KM", 23, 1)
	else:
		_symbols(16, 28, "HDG %03d'" % panel.heading, 25, 0)
		_symbols(16, 60, "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 23, 0)
	_pen.flush(self, PALE, 1, 3.4)
	var keys := ["1", "2 N", "3", "4 W", "5", "6 E", "7", "8 S", "9", "CLR", "0", "ENT"]
	for i in keys.size():
		var cell := Rect2(Vector2(i % 3 * COLUMN, (i / 3 + 1) * ROW), Vector2(COLUMN, ROW)).grow(-3)
		draw_rect(cell, Color("152029"))
		_symbols(cell.get_center().x, cell.get_center().y, keys[i], 30 if keys[i].length() == 1 else 24)
	_pen.flush(self, PALE, 1, 3.2)
	var launch := see.warning > 1
	var options := [
		["D/L", "ILS", nav.radar], ["A/P", "BALT", false], ["TCN", "112X", true], ["IFF", "M4 C", true], ["DDI", "HSEL", false],
		["1", "118.50", true], ["RALT", str(panel.clearance_ft) if panel.clearance_ft < 5000 else "5000", panel.clearance_ft < 5000],
		["EW", "LAUNCH" if launch else ("LOCK" if see.warning else "CLEAR"), true],
		["FLR", str(see.flares) if see.flares >= 0 else "120", true], ["2", "119.50", true]]
	for i in options.size():
		var cell := Rect2(Vector2((3 + i / 5) * COLUMN, i % 5 * ROW), Vector2(COLUMN, ROW)).grow(-3)
		var alarm: bool = options[i][0] == "EW" and see.warning > 0
		draw_rect(cell, Color("5a1812") if alarm else Color("10232b"))
		if i % 5 in [0, 4] and i > 4:
			draw_rect(Rect2(cell.position, Vector2(cell.size.x, cell.size.y * .4)), Color("1f4a58"))
		if options[i][2]:
			draw_rect(Rect2(cell.end - Vector2(14, 14), Vector2(12, 12)), RED if alarm else LIT)
		_symbols(cell.get_center().x, cell.position.y + 22, options[i][0], 21)
		_pen.flush(self, Color("7fdcff"), 1, 3)
		_symbols(cell.get_center().x, cell.position.y + 53, options[i][1], 17)
		_pen.flush(self, PALE, 1, 2.7)
	for x in range(1, 5):
		_line(Vector2(x * COLUMN, ROW if x < 3 else 0.0), Vector2(x * COLUMN, TOUCH.size.y), Color(LIT, .3), 2)


# --- Engine and fuel display -----------------------------------------------------------

func _engines() -> void:
	draw_set_transform(ENGINE.position)
	var jet: Systems = see.systems
	var short := jet.lit("BINGO")
	_symbols(128, 34, str(roundi(jet.fuel / 10) * 10), 44)
	_pen.flush(self, GOLD if short else PALE, 1, 4.4)
	_symbols(18, 74, "BINGO", 18, 0)
	_symbols(18, 100, "INT", 18, 0)
	_pen.flush(self, LIT, 1, 2.8)
	_symbols(206, 74, str(roundi(jet.bingo)), 20, 1)
	_symbols(206, 100, str(roundi(jet.fuel / 10) * 10), 20, 1)
	_pen.flush(self, PALE, 1, 2.9)
	# All the fuel in one bar, with the bingo mark over it.
	var rail := Rect2(246, 22, 196, 24)
	draw_rect(Rect2(rail.position, Vector2(rail.size.x * jet.fuel / jet.full, rail.size.y)), Color(GOLD if short else LIT, .6))
	var mark := rail.position.x + rail.size.x * jet.bingo / jet.full
	_pen.box(rail)
	_pen.line(Vector2(mark, rail.position.y - 6), Vector2(mark, rail.end.y + 6))
	_symbols(mark, 10, "B", 13)
	_pen.flush(self, PALE, 1, 2.6)
	var tanks := jet.tanks()
	for i in tanks.size():
		var well := Rect2(248 + i * 33, 62, 24, 42)
		var share: float = tanks[i] / (jet.CAPACITY * jet.TANKS[i])
		draw_rect(Rect2(well.position.x, well.end.y - well.size.y * share, well.size.x, well.size.y * share), Color(LIT, .45))
		_pen.box(well)
		_symbols(well.get_center().x, 118, ["1", "2", "3", "4", "L", "R"][i], 14)
	_pen.flush(self, LIT, 1, 2.4)
	_line(Vector2(8, 136), Vector2(452, 136), Color(LIT, .5), 2)
	var rows := [["RPM", jet.core, 1, 102.0], ["TEMP", jet.egt, 1, 952.0], ["FF", jet.supply, 100, INF], ["OIL", jet.pressure, 1, INF]]
	for i in rows.size():
		var y := 164 + i * 34
		_symbols(230, y, rows[i][0], 18)
		_pen.flush(self, LIT, 1, 2.8)
		for side in 2:
			var value: float = rows[i][1][side]
			var bad: bool = value > rows[i][3] or i == 3 and jet.lit("LR"[side] + " OIL PR")
			_symbols(186 if side == 0 else 348, y, str(roundi(value / rows[i][2]) * int(rows[i][2] if i != 2 else 1)), 25, 1)
			_pen.flush(self, RED if bad else PALE, 1, 3.2)
	_symbols(230, 316, "NOZ", 18)
	_pen.flush(self, LIT, 1, 2.8)
	for side in 2:
		var centre := Vector2(56 if side == 0 else 404, 296)
		var from := PI * (.5 if side == 0 else .5)
		var turn := (1 if side == 0 else -1) * TAU * .75
		draw_arc(centre, 40, from, from + turn, 40, Color(LIT, .25), 7, true)
		draw_arc(centre, 40, from, from + turn * clampf(jet.nozzles[side] / 100, 0, 1), 40, LIT, 7, true)
		_symbols(centre.x, centre.y, str(roundi(jet.nozzles[side])), 23)
		_pen.flush(self, PALE, 1, 3)


# --- Caution lights --------------------------------------------------------------------

## True when a caption of the panel is lit.
func alight(caption: String) -> bool:
	if not panel.powered or caption.is_empty():
		return false
	return testing or notes.get(caption, false) or see.systems.lit(caption)


func _cautions(power: bool) -> void:
	draw_set_transform(CAUTIONS.position)
	draw_rect(Rect2(Vector2.ZERO, CAUTIONS.size), Color("0a0c0d"))
	var cell := CAUTIONS.size / Vector2(3, 4)
	for i in CAPTIONS.size():
		var box := Rect2(Vector2(i % 3, i / 3) * cell, cell).grow(-4)
		var on := power and alight(CAPTIONS[i])
		draw_rect(box, Color("4a3208") if on else Color("15191a"))
		draw_rect(box, Color("2a2f31"), false, 2)
		_text(box.get_center().x, box.get_center().y, CAPTIONS[i], 28, Color("ffc13a") if on else Color("3f4646"))
