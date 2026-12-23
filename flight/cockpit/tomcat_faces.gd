extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the F-14A's round combiner, its tapes and flags, the fuel
## panel, the caution lights and the threat scope.
const Systems := preload("res://flight/cockpit/tomcat_systems.gd")
const SCOPE_FACE := Rect2(512, 0, 344, 344)
const FUEL := Rect2(860, 0, 360, 456)
const HYDRAULIC := Rect2(1224, 0, 216, 160)
const TAPES := [Rect2(1224, 170, 104, 400), Rect2(1334, 170, 104, 400), Rect2(1444, 170, 104, 400)]
const GEAR := Rect2(512, 350, 320, 240)
const SURFACES := Rect2(512, 596, 280, 224)
const CAUTIONS := Rect2(800, 600, 552, 432)
const ADVICE_LEFT := Rect2(0, 620, 230, 410)
const ADVICE_RIGHT := Rect2(236, 620, 230, 190)
const ALPHA_TAPE := Rect2(1560, 0, 135, 395)
const SWEEP := Rect2(1700, 0, 135, 395)
const TURN := Rect2(1560, 400, 210, 125)
const STATIONS := [Rect2(1360, 720, 540, 52), Rect2(1360, 776, 540, 52)]
const RADIOS := [Rect2(1360, 832, 408, 66), Rect2(1360, 902, 408, 66), Rect2(1360, 972, 360, 72)]
const HEIGHT := Rect2(1560, 530, 179, 91)
const BARO := Rect2(1745, 530, 112, 48)
const DISTANCE := Rect2(1745, 582, 112, 56)
const ROUNDS := Rect2(1860, 530, 132, 60)
const LEAD := Rect2(1860, 594, 162, 66)

const CAPTIONS := [
	"PITCH STAB 1", "ROLL STAB 1", "YAW STAB OP", "EMERG JETT",
	"PITCH STAB 2", "ROLL STAB 2", "YAW STAB OUT", "LADDER",
	"FLAP", "", "SPOILERS", "START VALVE",
	"HZ TAIL AUTH", "RUDDER AUTH", "AUTO PILOT", "INLET ICE",
	"L INLET", "R INLET", "OIL PRESS", "BLEED DUCT",
	"L RAMPS", "R RAMPS", "L ENG SEC", "R ENG SEC",
	"L GEN", "R GEN", "CANOPY", "BINGO",
	"L OIL HOT", "R OIL HOT", "CADC", "HYD PRESS",
	"L FUEL PRESS", "R FUEL PRESS", "L FUEL LOW", "R FUEL LOW",
	"", "WING SWEEP", "RATS", "",
	"TRANS/RECT", "MACH TRIM", "WSHLD HOT", "LAUNCH BAR",
	"INTER TRIM", "", "AHRS", "",
	"ENG FIRE EXT", "AUX FIRE EXT", "", ""]
const ADVISORY := 36 # From here on the lights are green.
const ADVICE := [["ADJ A/C", "LANDING CHK", "ACL READY", "A/P CPLR", "CMD CONTROL", "10 SECONDS", "TILT", "VOICE", "", "AUTO THROT", "A/P REF"],
	["WAVEOFF", "WING SWEEP", "REDUCE SPEED", "ALT LOW"]]
const LED := Color("ff4a3c")
const PAPER := Color("e9e9e2")
const BACK := Color("0a0c0d")
## What each store hangs on, from the left: stations 1A, 1B, 3, 4, 5, 6, 8B and 8A.
const RACKS := ["AIM9X", "AIM120", "AGM65", "AGM65", "AGM65", "AGM65", "AIM120", "AIM9X"]
const LEGENDS := {"GUN": "G", "AIM-9X": "SW", "AIM-120": "PH", "AGM-65": "AG"}
## Printed scales of the engine tapes: the reading and its share of the way up.
const RPM := [[0, 0], [60, .228], [110, 1]]
const TIT := [[0, 0], [600, .14], [1400, 1]]
const FLOW_ := [[0, 0], [5000, .595], [13000, 1]]
## The glass is round: its middle and radius, in pixels from the middle of COMBINER.
const RING := Vector2(0, 118)
const RING_RADIUS := 288.0

var testing := false # Every light on.


## What the pilot has pressed on the panel DISPLAYS: TO, CRUISE, AA, AG or LDG.
static func mode(now: Picture) -> String:
	if now.nav.armed and now.weapon != "":
		return "AG" if now.weapon.begins_with("AGM") else "AA"
	if now.gear:
		return "TO" if now.panel.clearance_ft < 40 else "LDG"
	return "CRUISE"


## Reading of a printed scale, given its points in order.
static func read(points: Array, value: float) -> float:
	for i in range(1, points.size()):
		if value <= points[i][0]:
			return remap(maxf(value, points[0][0]), points[i - 1][0], points[i][0], points[i - 1][1], points[i][1])
	return points[-1][1]


## The flag of a station: 0 empty, 1 ready, 2 selected.
func flag(station: int) -> int:
	for item in see.weapons:
		if item.code != RACKS[station]:
			continue
		var before := RACKS.slice(0, station).count(item.code)
		if not item.carried or (item.count >= 0 and before >= item.count):
			return 0
		return 2 if item.selected and panel.avionics.armed else 1
	return 0


func _draw() -> void:
	ink = Color("b8ebd9") if panel.night else Color("eaeadf")
	var power := panel.powered
	draw_set_transform(Vector2.ZERO)
	for face: Rect2 in [SCOPE_FACE, FUEL, HYDRAULIC, GEAR, SURFACES, CAUTIONS, ADVICE_LEFT, ADVICE_RIGHT, ALPHA_TAPE, SWEEP, TURN] \
			+ TAPES + STATIONS + RADIOS:
		draw_rect(face, BACK)
	_counters()
	_engines(power)
	_pressures(power)
	_fuel()
	_angles(power)
	_configuration()
	_surfaces()
	_turning()
	for side in 2:
		_flags(side, power)
	_cautions(power)
	_advice(ADVICE_LEFT, ADVICE[0], power)
	_advice(ADVICE_RIGHT, ADVICE[1], power)
	if not power:
		return
	_combiner()
	_threats(SCOPE_FACE)
	_radios()


# --- Head-up display -------------------------------------------------------------------

func _inside(at: Vector2, room := 0.0) -> bool:
	return at.distance_to(RING) < RING_RADIUS - room and at.y < 262 - room * .5


func _combiner() -> void:
	draw_set_transform(COMBINER.get_center())
	var middle := _on_glass(Vector3.FORWARD)
	var doing := mode(see)
	_pitch()
	match doing:
		"AA", "AG":
			_attack(middle, doing == "AA")
		_:
			_wings(middle)
			_course(middle)
			_climb()
			_height()
			var path := _on_glass(see.path)
			if doing != "TO" and path != Vector2.INF and _inside(path, 30):
				_marker(path)
	_pen.flush(self, GREEN, 1, 2.7)
	_break_away()


# The aircraft: two bent wings and a dot.
func _wings(at: Vector2) -> void:
	for s in [-1, 1]:
		_pen.path([at + Vector2(s * 52, 0), at + Vector2(s * 20, 0), at + Vector2(s * 20, 13)])
	_pen.line(at + Vector2(-1.5, 0), at + Vector2(1.5, 0))


# Every bar lies at its true angle; those below the horizon are dashed.
func _pitch() -> void:
	var track := see.heading + atan2(see.path.x, -see.path.z)
	var level := Vector3(sin(track), 0, -cos(track))
	var home := see.frame.transposed()
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var nearest := roundi(rad_to_deg(asin(clampf((see.frame * Vector3.FORWARD).y, -1, 1))) / 5)
	for i in range(maxi(-17, nearest - 3), mini(17, nearest + 3) + 1):
		var angle := deg_to_rad(i * 5)
		var at := _on_glass(home * (level * cos(angle) + Vector3.UP * sin(angle)))
		if at == Vector2.INF:
			continue
		var half := 170 if i == 0 else 78
		if not _inside(at + tilt * half, 34) or not _inside(at - tilt * half, 34):
			continue
		for s in [-1, 1]:
			if i < 0:
				for dash in 3:
					_pen.line(at + tilt * s * (24 + dash * 20), at + tilt * s * (37 + dash * 20))
			else:
				_pen.line(at + tilt * s * (62 if i == 0 else 24), at + tilt * s * half)
			if i:
				var spot: Vector2 = at + tilt * s * (half + 15)
				_symbols(spot.x, spot.y, "%d" % absi(i * 5), 11)
	_pen.flush(self, GREEN, 1, 2.2)


# Heading scale at the top, with the way to the next steerpoint below it.
func _course(middle: Vector2) -> void:
	var y := middle.y - 116
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 5) - 2
	for i in 6:
		var mark := (first + i) * 5
		var x := (mark - hdg) * 9.5
		if absf(x) > 100:
			continue
		_pen.line(Vector2(x, y), Vector2(x, y - (12 if mark % 10 == 0 else 6)))
		if mark % 10 == 0:
			_symbols(x, y - 24, str(posmod(mark, 360) / 10), 17)
	_pen.path([Vector2(-7, y + 18), Vector2(0, y + 5), Vector2(7, y + 18)])
	if not panel.avionics.route.is_empty():
		var line := panel.avionics.route[0] - Vector2(see.position.x, see.position.z)
		var off := rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI))
		var x := clampf(off * 9.5, -112, 112)
		_pen.path([Vector2(x - 6, y + 22), Vector2(x - 6, y + 34), Vector2(x + 6, y + 34), Vector2(x + 6, y + 22)])


# A column of dots with its numbers, and the arrow that reads it. `at` places a value.
func _column(x: float, numbers: Array, dots: Array, at: Callable, value: float) -> void:
	var out := signf(x)
	for number in dots:
		var y: float = at.call(number)
		_pen.line(Vector2(x - 1.5, y), Vector2(x + 1.5, y))
	for item in numbers:
		_symbols(x + out * 13, at.call(item[0]), item[1], 17, 0.0 if out > 0 else 1.0)
	var y: float = at.call(value)
	_pen.path([Vector2(x - out * 17, y - 8), Vector2(x - out * 5, y), Vector2(x - out * 17, y + 8)])


# Thousands of feet per minute.
func _climb() -> void:
	var at := func(value: float) -> float: return 40 - value * 62
	_column(-172, [[1, "+1"], [0, "0"], [-1, "-1"]], range(-7, 8).map(func(i: int) -> float: return i * .2), at,
		clampf(panel.climb * .19685, -1.5, 1.5))


# Thousands of feet above the ground.
func _height() -> void:
	var at := func(value: float) -> float: return 150 - value * 82
	_column(172, [[2, "2"], [1, "1"], [0, "0"]], range(0, 11).map(func(i: int) -> float: return i * .2), at,
		clampf(panel.clearance_ft * .001, 0, 2.2))


func _attack(middle: Vector2, air: bool) -> void:
	_pen.line(middle + Vector2(-13, 0), middle + Vector2(13, 0))
	_pen.line(middle + Vector2(0, -13), middle + Vector2(0, 13))
	_wings(middle + Vector2(0, 104))
	if see.weapon == "GUN" or not air:
		# The pipper: a dot in a broken ring of 50 mils.
		for i in 4:
			_pen.arc(middle, 48, i * TAU / 4 + .22, (i + 1) * TAU / 4 - .22, 10)
			var way := Vector2.UP.rotated(i * TAU / 4)
			_pen.line(middle + way * 40, middle + way * 58)
	var word: String = LEGENDS.get(see.weapon, see.weapon.left(2))
	_symbols(0, middle.y + 146, word, 21)
	for item in see.weapons:
		if item.selected and item.count >= 0:
			_symbols(0, middle.y + 174, str(item.count / 1000 if item.code == "GUN" else item.count), 21)
	if not see.target:
		if not air:
			_climb()
		_height()
		return
	# Closing rate at the left in hundreds of knots, range at the right in nautical miles.
	var closing := func(value: float) -> float: return 104 - value * 16
	_column(-172, [[10, "10"], [0, "0"], [-2, "-2"]], range(-2, 11, 2), closing, clampf(see.closure(see.target) * .01, -2.4, 10.4))
	var miles := see.target.distance / 1852
	var most := 10 if miles < 10 else (50 if miles < 50 else 100)
	var gap := func(value: float) -> float: return 136 - value / most * 192
	_column(172, [[most, str(most)], [0, "0"]], range(0, 11).map(func(i: int) -> float: return i * most * .1), gap, minf(miles, most))
	if see.reach > 0:
		var y: float = gap.call(minf(see.reach / 1852, most))
		_pen.line(Vector2(162, y), Vector2(188, y))
	var line := see.frame.transposed() * (see.target.place - see.position)
	var spot := _on_glass(line.normalized())
	if spot == Vector2.INF or not _inside(spot, 24):
		# Out of the glass: the diamond waits at the edge on the side of the target.
		spot = RING + (Vector2(line.x, -line.y) + Vector2(0, .001)).normalized() * (RING_RADIUS - 30)
	for size in [15, 9] if see.shoot else [15]:
		_pen.path([spot + Vector2(0, -size), spot + Vector2(size, 0), spot + Vector2(0, size), spot + Vector2(-size, 0)], true)


# --- Tapes -----------------------------------------------------------------------------

func _engines(power: bool) -> void:
	var jet: Systems = see.systems
	_pair(TAPES[0], "RPM", "% X 10", RPM, range(0, 111, 10), 10, 60, jet.core, power)
	_pair(TAPES[1], "TIT", "'C X 100", TIT, range(0, 1401, 100), 100, 600, jet.egt, power)
	_pair(TAPES[2], "FF", "PPH X 1000", FLOW_, [0, 1000, 2000, 3000, 4000, 5000, 7000, 9000, 11000, 13000], 1000, 0, [jet.dry(0), jet.dry(1)], power)


# A scale between two white tapes that rise from the bottom, left and right engine.
func _pair(face: Rect2, title: String, unit: String, scale_: Array, marks: Array, divide: int, first: int, values: Array, power: bool) -> void:
	const TOP := 56.0
	const LOW := 378.0
	draw_set_transform(face.position)
	_text(52, 16, title, 20, ink)
	_text(52, 35, unit, 12, ink)
	for mark: int in marks:
		var y := lerpf(LOW, TOP, read(scale_, mark))
		var named: bool = mark == 0 or mark >= first
		for s in [-1, 1]:
			_line(Vector2(52 + s * 33, y), Vector2(52 + s * (18 if named else 24), y), ink, 2.5)
		if named:
			_text(52, y, str(mark / divide), 18, ink)
	for i in marks.size() - 1:
		var y := lerpf(LOW, TOP, read(scale_, (marks[i] + marks[i + 1]) * .5))
		for s in [-1, 1]:
			_line(Vector2(52 + s * 33, y), Vector2(52 + s * 26, y), ink, 1.6)
	for i in 2:
		var x := 5 + i * 84
		if power:
			var y := lerpf(LOW, TOP, read(scale_, values[i]))
			draw_rect(Rect2(x, y, 10, LOW - y), PAPER)
		else:
			_off(Rect2(x - 3, TOP, 16, 44))


func _off(box: Rect2) -> void:
	draw_rect(box, Color("b42318"))
	for i in 3:
		_text(box.get_center().x, box.position.y + (i + .5) * box.size.y / 3, "OFF"[i], 13, PAPER)


func _angles(power: bool) -> void:
	var jet: Systems = see.systems
	draw_set_transform(ALPHA_TAPE.position)
	_text(67, 17, "AOA", 21, ink)
	_text(67, 36, "UNITS", 13, ink)
	var height := func(value: float) -> float: return lerpf(372, 58, value / 30)
	for i in 31:
		var y: float = height.call(i)
		for s in [-1, 1]:
			_line(Vector2(74 + s * 10, y), Vector2(74 + s * (28 if i % 5 == 0 else 21), y), ink, 3 if i % 5 == 0 else 1.6)
		if i % 10 == 0:
			_text(22, y, str(i), 22, ink)
	_line(Vector2(40, height.call(15)), Vector2(108, height.call(15)), ink, 5) # On speed.
	for item in [[8.5, Color("7fd36b")], [5, Color("7fd36b")], [29, GOLD]]: # Cruise, climb and stall.
		var y: float = height.call(item[0])
		draw_colored_polygon([Vector2(108, y), Vector2(122, y - 6), Vector2(122, y + 6)], item[1])
	if power:
		var y: float = height.call(jet.units())
		draw_rect(Rect2(68, y, 12, 372 - y), PAPER)
	else:
		_off(Rect2(66, 60, 16, 50))

	draw_set_transform(SWEEP.position)
	_text(67, 17, "SWEEP", 20, ink)
	height = func(value: float) -> float: return lerpf(52, 336, (value - 20) / 48)
	for value: int in range(20, 69, 2):
		var y: float = height.call(value)
		_line(Vector2(56, y), Vector2(72 if value % 10 == 0 or value == 68 else 65, y), ink, 3 if value % 10 == 0 or value == 68 else 1.6)
		if value % 10 == 0 or value == 68:
			_text(91, y, str(value), 21, ink)
	for i in 4:
		var word: String = ["OFF", "AUTO", "MAN", "OVER"][i]
		draw_rect(Rect2(110, 60 + i * 78, 21, 72), Color("050607"))
		if (i == 1 and power) or (i == 0 and not power):
			for j in word.length():
				_text(120.5, 60 + i * 78 + 12 + j * 16, word[j], 15, ink)
	if power:
		var y: float = height.call(jet.program)
		draw_colored_polygon([Vector2(4, y - 8), Vector2(20, y), Vector2(4, y + 8)], PAPER)
		for item in [[25, jet.program], [40, jet.sweep]]:
			y = height.call(item[1])
			draw_rect(Rect2(item[0], y, 9, 372 - y), PAPER)


# --- Counters and small faces ------------------------------------------------------------

func _counters() -> void:
	_drum(HEIGHT, "%03d" % clampi(panel.altitude_ft / 100, 0, 999), 62)
	_drum(BARO, "2992", 32)
	var home := _tacan()
	_drum(DISTANCE, "%03d" % mini(999, roundi(home.distance_to(Vector2(see.position.x, see.position.z)) / 1852)) if home != Vector2.INF else "---", 38)
	var rounds: int = see.weapons[0].count if not see.weapons.is_empty() else 0
	_drum(ROUNDS, "%03d" % clampi(rounds / 10, 0, 999), 40) # In tens.
	_drum(LEAD, "000", 44)


## The nearest runway stands in for the TACAN station.
func _tacan() -> Vector2:
	return preload("res://flight/cockpit/strike_pages/rose.gd").nearest(see)


func _radios() -> void:
	for i in 3:
		draw_set_transform(RADIOS[i].position)
		_text(RADIOS[i].size.x * .5, RADIOS[i].size.y * .5, ["251.000", "124.000", "251.000"][i], 52, LED)


func _pressures(power: bool) -> void:
	var jet: Systems = see.systems
	draw_set_transform(HYDRAULIC.position)
	_text(108, 16, "HYD PRESS", 17, ink)
	_text(28, 36, "COMB", 15, ink)
	_text(188, 36, "FLT", 15, ink)
	for i in 2:
		var out := i * 2 - 1
		var middle := Vector2(108 + out * 26, 74)
		for step in 9:
			var way := Vector2.DOWN.rotated(-out * PI * step / 8)
			_line(middle + way * 34, middle + way * (24 if step % 2 == 0 else 29), ink, 3 if step % 2 == 0 else 1.8)
		draw_arc(middle, 34, PI * .5, PI * .5 - out * PI, 24, ink, 2.5, true)
		for value in [0, 2, 4]:
			var way := Vector2.DOWN.rotated(-out * PI * value / 4)
			_text(middle.x + way.x * 47 + (out * 5 if value != 2 else 0), middle.y + way.y * 41, str(value), 14, ink)
		var needle := Vector2.DOWN.rotated(-out * PI * clampf(jet.hydraulic[1 - i] / 4000, 0, 1))
		_line(middle, middle + needle * 30, PAPER, 6)
		draw_circle(middle, 6, Color("24282a"))
	var words := ["SPOIL", "HI", "LOW"]
	for i in 3:
		var box := Rect2(20 + i * 62, 132, 48, 20)
		_text(box.get_center().x, 123, words[i], 11, ink)
		draw_rect(box, PAPER if i == 0 and power else Color("050607"))
		_text(box.get_center().x, 142, "ON" if i == 0 and power else "OFF", 14, Color("101314") if i == 0 and power else ink)


func _fuel() -> void:
	var jet: Systems = see.systems
	var home := FUEL.position
	draw_set_transform(home)
	_text(180, 24, "BINGO", 17, ink)
	_text(180, 86, "TOTAL", 17, ink)
	_text(62, 146, "FUEL", 31, ink)
	_text(298, 146, "QTY", 31, ink)
	_text(180, 162, "FUS & FEED", 15, ink)
	_text(180, 440, "LBS X 1000", 13, ink)
	var height := func(pounds: float) -> float: return lerpf(422, 184, clampf(pounds / 7000, 0, 1))
	for i in 36:
		var y: float = height.call(i * 200)
		for s in [-1, 1]:
			_line(Vector2(180 + s * 30, y), Vector2(180 + s * (15 if i % 5 == 0 else 22), y), ink, 3 if i % 5 == 0 else 1.8)
		if i % 5 == 0:
			_text(180, y, str(i / 5), 20, ink)
	var held := jet.body()
	for i in 2:
		var x := 132 + i * 82
		var y: float = height.call(held[i])
		draw_rect(Rect2(x, y, 14, 422 - y), PAPER)
		var side := 96 + i * 168
		var words: String = ["AFT&L", "FWD&R"][i]
		for j in words.length():
			_text(side + 8 * (1 if i == 0 else -1), 268 + j * 19, words[j], 15, ink)
		_text(62 + i * 236, 186, "LR"[i], 17, ink)
	_drum(Rect2(home + Vector2(122, 38), Vector2(116, 32)), "%05d" % jet.bingo, 26)
	_drum(Rect2(home + Vector2(118, 100), Vector2(124, 34)), "%05d" % (roundi(jet.fuel / 100) * 100), 28)
	var fed := jet.feed()
	for i in 2:
		_drum(Rect2(home + Vector2(16 + i * 236, 200), Vector2(92, 30)), "%04d" % (roundi(fed[i] / 50) * 50), 25)


# Flaps and slats, the three wheels and the speed brake.
func _configuration() -> void:
	var jet: Systems = see.systems
	draw_set_transform(GEAR.position)
	_text(62, 18, "SLATS", 15, ink)
	_text(232, 18, "FLAPS", 15, ink)
	_window_(Vector2(56, 52), 0.0 if jet.flaps <= 0 else (1.0 if jet.flaps >= jet.FLAPS else .5), "DN")
	# A white wing whose tip points at the setting.
	var way := Vector2.RIGHT.rotated(jet.flaps / jet.FLAPS * .42)
	var root := Vector2(88, 46)
	draw_colored_polygon([root + Vector2(0, -7), root + way * 90 + way.orthogonal() * 9, root + way * 162, root + way * 90 - way.orthogonal() * 3, root + Vector2(0, 9)], PAPER)
	_text(276, 46, "UP", 14, ink)
	_text(268, 116, "DN", 14, ink)
	for i in 5:
		var tick := Vector2.RIGHT.rotated(i * .105)
		_line(root + tick * 166, root + tick * 174, ink, 2)
	for item in [[Vector2(160, 108), "N"], [Vector2(62, 134), "L"], [Vector2(246, 150), "R"]]:
		_window_(item[0], jet.wheels, "")
		_text(item[0].x, item[0].y + 30, item[1], 15, ink)
	_text(160, 156, "- LDG GEAR -", 13, ink)
	_window_(Vector2(160, 192), 0, "")
	_text(160, 224, "SPD BRK", 14, ink)


# A window that shows UP, stripes on the way, and either a word or a wheel at the other end.
func _window_(at: Vector2, travel: float, word: String) -> void:
	var box := Rect2(at - Vector2(19, 18), Vector2(38, 36))
	draw_rect(box, Color("15181a"))
	if travel > 0 and travel < 1:
		draw_rect(box, PAPER)
		for i in 3:
			var x := box.position.x + i * 14
			draw_colored_polygon([Vector2(x, box.end.y), Vector2(x + 6, box.end.y), Vector2(minf(x + 14, box.end.x), box.position.y), Vector2(x + 7, box.position.y)], Color("c5271c"))
	elif travel <= 0:
		_text(at.x, at.y, "UP", 20, PAPER)
	elif word:
		_text(at.x, at.y, word, 20, PAPER)
	else:
		draw_circle(at + Vector2(0, 5), 9, PAPER)
		draw_circle(at + Vector2(0, 5), 4, Color("15181a"))
		_line(at + Vector2(0, -15), at + Vector2(0, 0), PAPER, 4)
	draw_rect(box, Color(ink, .7), false, 2)


func _surfaces() -> void:
	var moved: Dictionary = see.systems.surfaces()
	draw_set_transform(SURFACES.position)
	_text(92, 18, "SPOILER", 15, ink)
	_text(214, 38, "RUDDER", 14, ink)
	_text(92, 210, "HORIZ TAIL", 13, ink)
	var middle := Vector2(92, 116)
	# Spoilers above the middle, tail below it; both open toward the right.
	for i in 9:
		var way := Vector2.LEFT.rotated(.25 + i * .33)
		_line(middle + way * 78, middle + way * (64 if i % 2 == 0 else 70), ink, 2.5)
	for i in 6:
		var way := Vector2.RIGHT.rotated(.35 + i * .33)
		_line(middle + way * 78, middle + way * 68, ink, 2.5)
	for s in 2:
		var roll: float = see.systems.stick.x * (1 if s else -1)
		var up := maxf(0, roll)
		var way := Vector2.LEFT.rotated(.25 + (1 - up) * 2.6)
		_line(middle, middle + way * 60, PAPER if s else Color(PAPER, .75), 5)
		way = Vector2.RIGHT.rotated(1.2 + deg_to_rad(moved.STAB[s]) * 2)
		_line(middle, middle + way * 50, PAPER if s else Color(PAPER, .75), 4)
	draw_circle(middle, 8, Color("24282a"))
	var hinge := Vector2(214, 96)
	for i in range(-3, 4):
		var way := Vector2.UP.rotated(i * .35)
		_line(hinge + way * 44, hinge + way * (32 if i % 3 == 0 else 37), ink, 2.5)
	_line(hinge, hinge + Vector2.UP.rotated(moved.RUD[0] * .035) * 34, PAPER, 5)
	draw_circle(hinge, 6, Color("24282a"))
	_text(176, 122, "L", 14, ink)
	_text(252, 122, "R", 14, ink)


# The needle leans with the rate of turn; the ball rolls with the sideways load.
func _turning() -> void:
	draw_set_transform(TURN.position)
	var rate := rad_to_deg(9.81 * tan(clampf(panel.bank, -1.3, 1.3)) / maxf(see.speed, 60))
	for i in [-1, 0, 1]:
		_block(Vector2(105, 118), i * .5, Vector2(84, 100), 12, PAPER)
	_block(Vector2(105, 118), clampf(rate / 3, -1.5, 1.5) * .5, Vector2(38, 80), 10, PAPER)
	for x in [89, 121]:
		_line(Vector2(x, 90), Vector2(x, 120), PAPER, 3)
	draw_circle(Vector2(105 + clampf(-see.slip * 90, -46, 46), 104 - absf(clampf(-see.slip * 90, -46, 46)) * .12), 12, PAPER, true, -1, true)


func _block(root: Vector2, turn: float, span: Vector2, wide: float, tone: Color) -> void:
	var way := Vector2.UP.rotated(turn)
	_line(root + way * span.x, root + way * span.y, tone, wide)


func _flags(side: int, power: bool) -> void:
	var face: Rect2 = STATIONS[side]
	draw_set_transform(face.position)
	for i in 4:
		var x := face.size.x * .5 + (i - 1.5) * 146.4
		var box := Rect2(x - 44, 4, 88, 44)
		var state := flag(side * 4 + i) if power else 0
		if state == 0:
			continue
		draw_rect(box, PAPER)
		if state == 2:
			for column in 6:
				for row in 3:
					if (column + row) % 2:
						draw_rect(Rect2(box.position + Vector2(column, row) * Vector2(88 / 6.0, 44 / 3.0), Vector2(88 / 6.0, 44 / 3.0)), Color("101314"))


# --- Lights ----------------------------------------------------------------------------

## True when a light of the caution panel or of the ladders beside the VDI is lit.
func alight(caption: String) -> bool:
	if not panel.powered or caption.is_empty():
		return false
	if testing:
		return true
	match caption:
		"LANDING CHK": return mode(see) == "LDG" and panel.deck_status == "APPROACH"
		"WAVEOFF": return see.gear and see.systems.lit("SINK")
		"REDUCE SPEED": return see.gear and panel.speed_kt > 280
		"CMD CONTROL": return not panel.avionics.route.is_empty()
		"ADJ A/C": return see.contacts.any(func(contact) -> bool: return contact.kind < Picture.SURFACE and contact.distance < 1500)
		"CANOPY", "LADDER": return see.systems.parked and see.systems.core[1] < 40
		"LAUNCH BAR": return panel.deck_status.begins_with("CAT")
	return see.systems.lit(caption)


func _cautions(power: bool) -> void:
	draw_set_transform(CAUTIONS.position)
	var cell := CAUTIONS.size / Vector2(4, 13)
	for i in CAPTIONS.size():
		var box := Rect2(Vector2(i % 4, i / 4) * cell, cell).grow(-2.5)
		var on := power and alight(CAPTIONS[i])
		var tone := Color("6dff7c") if i >= ADVISORY else Color("ffbe35")
		draw_rect(box, tone.darkened(.78) if on else Color("121516"))
		draw_rect(box, Color("262b2d"), false, 1.6)
		_text(box.get_center().x, box.get_center().y, CAPTIONS[i], 16, tone if on else Color("3a4142"))


func _advice(face: Rect2, words: Array, power: bool) -> void:
	draw_set_transform(face.position)
	var tall := face.size.y / words.size()
	for i in words.size():
		var box := Rect2(4, i * tall + 2, face.size.x - 8, tall - 4)
		var on := power and alight(words[i])
		draw_rect(box, Color("43120c") if on else Color("141618"))
		draw_rect(box, Color("2a2e30"), false, 1.6)
		_text(face.size.x * .5, box.get_center().y, words[i], 22, Color("ff6a48") if on else Color("4a3a38"))
