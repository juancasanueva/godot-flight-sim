extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the Typhoon's head-up display, the data window with the figures
## below it, the standby horizon, the warning panel, and the words on the keys under the shield.
const TyphoonSystems := preload("res://flight/cockpit/typhoon_systems.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const Signs := preload("res://flight/cockpit/typhoon_pages/signs.gd")
const SHEET := Vector2i(2048, 1400)
const ARCH := Rect2(0, 0, 768, 612)
const WARNINGS := Rect2(772, 0, 640, 520)
const BACKUP := Rect2(1416, 0, 408, 384)
const ENTRY := Rect2(1416, 388, 416, 280)
const TACAN := Rect2(1836, 0, 208, 77)
## Strips of ink over parts of the model that have no window of their own.
const LOW_HEIGHT := Rect2(1836, 81, 208, 77)
const NET := Rect2(1836, 162, 144, 200)
const SQUAWK := Rect2(1836, 366, 119, 546)
const CORNER := Rect2(1396, 672, 376, 264) # Pressure setting and lines of the warning panel.
const FIGURES := Rect2(0, 616, 858, 480) # Engines, fuel and radios: six pixels a millimetre.
const MESSAGES := Rect2(862, 672, 530, 290)
const PLATES := Rect2(862, 966, 622, 427) # Twelve keys at the left, under the shield.
const GLARE := Rect2(0, 1100, 858, 114) # Five keys of the head-up display.
## Middle of the glass in metres from the pilot's design eye, and how far its top leans toward the
## pilot: typhoon_front.py has the same.
const PLATE := Vector3(0, .010, -.590)
const TIP := PI / 10
const RING := 37.0 # Radius of the dots around the height.
const PIXELS := 5.2 # Of the heading scale, for each degree.
const FIGURE := Color("e9f04a")
const PALE := Color("58d2ff")
const GLOSS := Color("04060a")
const LEVELS := [Color("ff3a26"), Color("ff9226"), Color("ffe04d")] # Warning, caution, advisory.

var testing := false


## As project() of glass_faces.gd, for this glass.
static func through(way: Vector3, eye := Vector3.ZERO) -> Vector2:
	var up := Vector3(0, cos(TIP), sin(TIP))
	var normal := Vector3(0, -sin(TIP), cos(TIP))
	var fall := way.dot(normal)
	if fall > -.05:
		return Vector2.INF
	var spot := eye + way * ((PLATE - eye).dot(normal) / fall) - PLATE
	return Vector2(spot.x, -spot.dot(up)) * SCALE


func _on_glass(way: Vector3) -> Vector2:
	return through(way, see.eye)


func _draw() -> void:
	draw_set_transform(Vector2.ZERO)
	for face: Rect2 in [WARNINGS, BACKUP, ENTRY, TACAN, MESSAGES]:
		draw_rect(face, GLOSS)
	if not panel.powered:
		return
	_combiner()
	_data()
	_figures()
	_backup()
	_warnings()
	_entry()
	_plates()
	_small()


# --- Head-up display -------------------------------------------------------------------

func _combiner() -> void:
	var jet: TyphoonSystems = see.systems
	draw_set_transform(ARCH.get_center())
	var nose := _on_glass(Vector3.FORWARD)
	var path := _on_glass(see.path)
	if path == Vector2.INF:
		path = nose
	path = path.clamp(Vector2(-190, -170), Vector2(190, 205))
	_ladder(Vector2(170, 196), 88)
	_horizon()
	_marker(path)
	if see.gear:
		# The jet is on speed when the bracket stands level with the marker.
		var off := clampf(((jet.on_speed.x + jet.on_speed.y) * .5 - jet.alpha) * 11, -60, 60)
		_pen.path([path + Vector2(-34, off - 22), path + Vector2(-43, off - 22), path + Vector2(-43, off + 22), path + Vector2(-34, off + 22)])
	_pen.flush(self, GREEN, 1, 2.9)
	_pen.line(nose + Vector2(-26, 0), nose + Vector2(-7, 0))
	_pen.line(nose + Vector2(7, 0), nose + Vector2(26, 0))
	_pen.arc(nose, 6, 0, TAU, 16)
	_heading_scale()
	_speeds(jet)
	_height()
	_stores()
	_target()
	_pen.flush(self, GREEN, 1, 2.9)
	_banks()
	if see.shoot and fposmod(see.now, .45) < .3:
		_symbols(0, 92, "SHOOT", 28)
		_pen.flush(self, GREEN, 1, 3.8)
	_break_away()


# The horizon itself runs from one side of the glass to the other.
func _horizon() -> void:
	var course := see.heading + atan2(see.path.x, -see.path.z)
	var at := _on_glass(see.frame.transposed() * Vector3(sin(course), 0, -cos(course)))
	if at == Vector2.INF or absf(at.y) > 190 or absf(at.x) > 200:
		return
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	for side in [-1, 1]:
		_pen.line(at + tilt * side * 40, at + tilt * side * 262)


func _heading_scale() -> void:
	const Y := -158.0
	var hdg := rad_to_deg(see.heading)
	var first := roundi(hdg / 5) - 4
	for i in 9:
		var mark := (first + i) * 5
		var x := (mark - hdg) * PIXELS
		if absf(x) > 92:
			continue
		_pen.line(Vector2(x - 1.6, Y), Vector2(x + 1.6, Y))
		if mark % 10 == 0:
			_symbols(x, Y - 16, "%03d" % posmod(mark, 360), 13)
	_pen.path([Vector2(-9, Y + 22), Vector2(0, Y + 11), Vector2(9, Y + 22)])
	_symbols(-38, Y - 44, "HDG", 14, 1)
	_pen.box(Rect2(-28, Y - 57, 56, 26))
	_symbols(0, Y - 44, "%03d" % posmod(roundi(hdg), 360), 18)
	if panel.avionics.route.is_empty():
		return
	var line := panel.avionics.route[0] - Vector2(see.position.x, see.position.z)
	var off := rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI))
	var at := clampf(off * PIXELS, -92, 92)
	_pen.line(Vector2(at, Y + 4), Vector2(at, Y + 16))
	# A cross stands on the waypoint itself.
	var spot := _on_glass((see.frame.transposed() * Vector3(line.x, -see.position.y, line.y)).normalized())
	if spot != Vector2.INF and absf(spot.x) < 220 and absf(spot.y) < 200:
		_pen.path([spot + Vector2(0, -13), spot + Vector2(11, 0), spot + Vector2(0, 13), spot + Vector2(-11, 0)], true)


func _speeds(jet: TyphoonSystems) -> void:
	_symbols(-128, -28, str(panel.speed_kt), 25)
	_symbols(-222, -44, "GS", 15)
	_symbols(-222, -22, str(Signs.ground_speed(see)), 17)
	_symbols(-128, 6, "M %.2f" % jet.mach, 15)
	_alpha_sign(Vector2(-160, 56))
	_symbols(-144, 56, "%.1f" % jet.alpha, 17, 0)
	_symbols(-168, 84, "%.1f G" % jet.load, 16, 0)
	if see.gear:
		_symbols(-216, 118, "D D D", 17, 0)


# Ten dots, with a pointer that goes round once for each thousand feet, and the climb below it.
func _height() -> void:
	const HUB := Vector2(132, -28)
	for i in 10:
		var dot := HUB + Vector2.UP.rotated(i * TAU / 10) * RING
		_pen.line(dot - Vector2(1.6, 0), dot + Vector2(1.6, 0))
	var way := Vector2.UP.rotated(fposmod(panel.altitude_ft, 1000) / 1000.0 * TAU)
	_pen.line(HUB + way * (RING - 9), HUB + way * (RING + 6))
	_symbols(HUB.x, HUB.y, str(panel.altitude_ft), 19 if panel.altitude_ft < 10000 else 16)
	_symbols(232, -78, "1013", 14)
	if panel.clearance_ft < 5000:
		_symbols(224, -44, "R", 15)
		_symbols(224, -22, str(panel.clearance_ft), 17)
	for i in 5:
		var y := 30 + i * 21.0
		_pen.line(Vector2(128, y), Vector2(136, y))
		_symbols(122, y, str(2 - i), 13, 1)
	var rate := clampf(panel.climb * .19685, -2.3, 2.3)
	var at := Vector2(139, 72 - rate * 21)
	_pen.path([at + Vector2(12, -7), at, at + Vector2(12, 7)])


func _stores() -> void:
	if not see.nav.armed and not see.weapon:
		_symbols(-216, 152, "NAV", 16, 0)
		return
	var row := 0
	for item in see.weapons:
		if not item.carried:
			continue
		var y := 150 + row * 21.0
		var words := Signs.short_name(item.code)
		_symbols(154, y, words, 15, 0)
		_symbols(262, y, str(item.count) if item.count >= 0 else "-", 15, 1)
		if item.selected:
			_pen.box(Rect2(149, y - 11, 118, 22))
			if not see.nav.armed:
				_pen.line(Vector2(149, y + 11), Vector2(267, y - 11))
		row += 1


func _target() -> void:
	if not see.target:
		if see.nav.guidance and not see.nav.route.is_empty():
			var lines := Rose.steering(see, see.nav.route[0])
			_symbols(-216, 176, "%s/%s" % [see.nav.guidance.get_slice(" ", 0), lines[0].get_slice("/", 1)], 15, 0)
			_symbols(-216, 198, lines[1], 15, 0)
		return
	var seconds := see.impact()
	_symbols(-216, 176, "R %s" % Signs.range_text(see.target.distance), 15, 0)
	_symbols(-216, 198, "TTI %02d" % ceili(seconds) if seconds >= 0 else "VC %d" % see.closure(see.target), 15, 0)
	if not see.nav.armed or see.reach <= 0:
		return
	# How far the missile reaches, with the target on the same scale.
	const X := 196.0
	const FOOT := 126.0
	const TALL := 104.0
	var far := see.reach * 1.35
	var place := func(metres: float) -> float: return FOOT - clampf(metres / far, 0, 1) * TALL
	var longest: float = place.call(see.reach)
	var sure: float = place.call(see.reach * .62)
	_pen.line(Vector2(X, FOOT), Vector2(X, longest))
	for y: float in [FOOT, sure, longest]:
		_pen.line(Vector2(X, y), Vector2(X + 10, y))
	var at: float = place.call(see.target.distance)
	_pen.path([Vector2(X - 13, at - 7), Vector2(X - 2, at), Vector2(X - 13, at + 7)])


# Bank scale at the foot of the glass.
func _banks() -> void:
	const HUB := Vector2(0, 8)
	const FAR := 212.0
	for at in [-30, -20, -10, 0, 10, 20, 30]:
		var way := Vector2.DOWN.rotated(deg_to_rad(at))
		_pen.line(HUB + way * FAR, HUB + way * (FAR + (13 if at % 30 == 0 else 8)))
	var low := Vector2.DOWN.rotated(clampf(panel.bank, -.6, .6))
	_pen.path([HUB + low * (FAR - 3), HUB + low * (FAR - 15) + low.orthogonal() * 7, HUB + low * (FAR - 15) - low.orthogonal() * 7], true)
	_pen.flush(self, GREEN, 1, 2.6)


# --- Below the glass --------------------------------------------------------------------

func _count(kind: int) -> int:
	return see.contacts.reduce(func(sum: int, contact) -> int: return sum + int(contact.kind == kind), 0)


## What the formation and the ground controller have for the pilot over the data link.
func dispatches() -> Array[String]:
	var lines: Array[String] = ["HDG %03d' %d FT" % [panel.heading, panel.altitude_ft]]
	if see.nav.guidance and not see.nav.route.is_empty():
		var way := Rose.steering(see, see.nav.route[0])
		lines = ["STEER %s' %sKM" % [way[0].get_slice("/", 0), way[0].get_slice("/", 1)], "TTG %s" % way[1]]
	var bandits := _count(Picture.HOSTILE)
	if see.warning:
		lines.append("DEFEND " + ["", "- TRACKED", "- MISSILE"][see.warning])
	elif bandits:
		lines.append("%d BANDIT%s IN AREA" % [bandits, "S" if bandits > 1 else ""])
	elif _count(Picture.ALLY):
		lines.append("FORMATION OK")
	return lines


func _data() -> void:
	draw_set_transform(MESSAGES.position)
	_symbols(16, 30, "PEND FMT", 24, 0)
	_symbols(514, 30, "TX/RX %02d" % _count(Picture.ALLY) if see.nav.radar else "NO TX/RX 00", 24, 1)
	var lines := dispatches()
	for i in lines.size():
		_symbols(40, 92 + i * 48, lines[i], 27, 0)
	for side in 2:
		for i in 2:
			_symbols(16 + side * 498, 92 + i * 48, "*", 22, side)
	_symbols(514, 264, "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 24, 1)
	_pen.flush(self, FIGURE, 1, 3.8)


# Two dials for the engines, the fuel between them and the radios below, where the model has their
# windows. Figures in millimetres from the middle of the strip.
func _figures() -> void:
	const UNIT := 6.0
	var jet: TyphoonSystems = see.systems
	draw_set_transform(FIGURES.position + Vector2(68, 29) * UNIT, 0, Vector2.ONE * UNIT)
	for side in 2:
		var at := Vector2(side * 82 - 41, 0)
		var share := clampf(jet.fan[side] / 105, 0, 1)
		draw_arc(at, 12.4, -PI * .5, -PI * .5 + PI * 1.5 * share, 40, LEVELS[0] if side == 1 and jet.burning else GREEN, 2.7, true)
		_symbols(at.x, at.y, "%.1f" % jet.fan[side], 4.4)
	var groups := jet.groups()
	var low := jet.lit("FUEL LOW") or jet.lit("BINGO")
	for row in [[10, -23, groups.x], [10, -9, groups.y], [1, 14, jet.fuel]]:
		_symbols(row[0], row[1], str(roundi(row[2] / 10) * 10), 5 if row[1] < 0 else 6)
	_pen.flush(self, LEVELS[1] if low and fposmod(see.now, 1) < .6 else FIGURE, 1, .8)
	for side in 2:
		var x := side * 80 - 37.0
		_symbols(x - 17, 39, "CLR GU", 4, 0)
		_symbols(x - 17, 45, ["377.550", "279.075"][side], 4, 0)
		_symbols(x + 30 - (13 if side == 0 else 0), 42, ["16", "1"][side], 6)
	_pen.flush(self, FIGURE, 1, .65)


func _backup() -> void:
	const FACE := Rect2(8, 8, 392, 368)
	const PITCH := 6.4 # Pixels for each degree.
	draw_set_transform(BACKUP.position)
	var middle := Vector2(204, 176)
	var corners := PackedVector2Array([FACE.position, Vector2(FACE.end.x, FACE.position.y), FACE.end, Vector2(FACE.position.x, FACE.end.y)])
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var down := Vector2.DOWN.rotated(panel.bank)
	var level := middle + down * rad_to_deg(panel.pitch) * PITCH
	for run in Geometry2D.intersect_polyline_with_polygon(PackedVector2Array([level - tilt * 900, level + tilt * 900]), corners):
		draw_polyline(run, Color.WHITE, 4, true)
	for i in range(-18, 19):
		var at := level - down * i * 5 * PITCH
		if i == 0 or absf((at - middle).dot(down)) > 128 or at.y < 84:
			continue
		var half := 54.0 if i % 2 == 0 else 24.0
		for side in [-1, 1]:
			_pen.line(at + tilt * side * 12, at + tilt * side * half)
			if i % 2 == 0:
				_pen.line(at + tilt * side * half, at + tilt * side * half + down * signi(i) * 9)
				_symbols((at + tilt * side * (half + 24)).x, (at + tilt * side * (half + 24)).y, str(absi(i * 5)), 17)
		_pen.flush(self, PALE if i > 0 else Color("d9a066"), 1, 3)
	# The jet, and an arc of the compass under it.
	_pen.path([middle + Vector2(-74, 0), middle + Vector2(-24, 0), middle + Vector2(-12, 16), middle, middle + Vector2(12, 16), middle + Vector2(24, 0), middle + Vector2(74, 0)])
	_pen.flush(self, Color.WHITE, 1, 4)
	const HUB := Vector2(204, 372)
	for i in 36:
		var turn := wrapf(i * TAU / 36 - see.heading, -PI, PI)
		if absf(turn) > 1.45:
			continue
		var way := Vector2.UP.rotated(turn)
		_pen.line(HUB + way * 96, HUB + way * (84 if i % 3 == 0 else 90))
		if i % 3 == 0:
			_symbols((HUB + way * 70).x, (HUB + way * 70).y, "NESW"[i / 9] if i % 9 == 0 else str(i), 15)
	_pen.path([HUB + Vector2(-8, -114), HUB + Vector2(0, -99), HUB + Vector2(8, -114)], true)
	_pen.flush(self, Color.WHITE, 1, 2.8)
	for item in [[16.0, str(panel.speed_kt), 0.0], [392.0, str(panel.altitude_ft), 1.0]]:
		var wide := Signs.Stroke.width(item[1], 25) + 16
		draw_rect(Rect2(item[0] - wide * item[2], 24, wide, 39), GLOSS)
		_symbols(item[0] + (8 if item[2] == 0 else -8), 44, item[1], 25, item[2])
	_pen.flush(self, Color.WHITE, 1, 4)
	_symbols(16, 356, "M %.2f" % see.systems.mach, 17, 0)
	_symbols(392, 356, "1013", 17, 1)
	_pen.flush(self, GREEN, 1, 3)


# --- Dedicated warning panel -------------------------------------------------------------

# Two columns of captions. The test of the lamps shows every one of them.
func _warnings() -> void:
	draw_set_transform(WARNINGS.position)
	var jet: TyphoonSystems = see.systems
	var trouble: Array = TyphoonSystems.WORDS.values() if testing else jet.messages()
	for i in mini(trouble.size(), 18):
		var level: int = trouble[i][1]
		var at := Vector2(24 + i % 2 * 306, 22 + i / 2 * 54)
		if level == 0 and not testing and fposmod(see.now, .5) > .34:
			continue
		draw_rect(Rect2(at, Vector2(286, 42)), LEVELS[level])
		Signs.print_dark(self, at + Vector2(143, 32), trouble[i][0], 23, .5)


# --- Panels that face the pilot from the sides --------------------------------------------

func _entry() -> void:
	draw_set_transform(ENTRY.position)
	draw_rect(Rect2(Vector2.ZERO, ENTRY.size), Color("0b2a6b"))
	var lines := ["WP --", "NO ROUTE", ""]
	if see.nav.guidance and not see.nav.route.is_empty():
		var way := Rose.steering(see, see.nav.route[0])
		lines = ["WP " + see.nav.guidance.get_slice(" ", 0), "%s'  %s KM" % [way[0].get_slice("/", 0), way[0].get_slice("/", 1)], "TTG " + way[1]]
	for i in 3:
		_symbols(24, 52 + i * 62, lines[i], 32, 0)
	_symbols(24, 242, "FL %03d" % (panel.altitude_ft / 100), 26, 0)
	_symbols(392, 242, "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 26, 1)
	_pen.flush(self, Color("bfe6ff"), 1, 4.6)


# Words of the keys: those of the head-up display, and twelve under the shield at the left.
func _plates() -> void:
	draw_set_transform(GLARE.get_center())
	var keys := [[["LOCK", "VV"], 1], [["GS", "M"], 0], [["DCLT"], -1], [["BARO", "RAD"], int(panel.clearance_ft < 5000)], [["FLIR"], -1]]
	for i in 5:
		Signs.legend(self, _pen, Vector2((i - 2) * 186, 0), keys[i][0], keys[i][1], 24)
	draw_set_transform(PLATES.get_center())
	var nav := panel.avionics
	var steered: bool = nav.guidance != "" and not nav.route.is_empty()
	var words := [
		["A/S", str(panel.speed_kt)], ["HDG", "%03d" % panel.heading], ["ALT", "%d" % panel.altitude_ft], ["VV", "%.1f" % (panel.climb * .19685)],
		["RALT", str(panel.clearance_ft) if panel.clearance_ft < 5000 else "---"], ["WPT", nav.guidance.get_slice(" ", 0) if steered else "--"],
		["MASS", "LIVE" if nav.armed else "SAFE"], ["LINK", "ON" if nav.radar else "OFF"],
		["GEAR", "DOWN" if see.gear else "UP"], ["LAND"] if see.gear else [], ["CAPT", "ON" if nav.radar else "STBY"], ["CHAF", str(see.chaff if see.chaff >= 0 else 212)]]
	for i in words.size():
		if not words[i].is_empty():
			Signs.legend(self, _pen, Vector2((i % 4 - 1.5) * 165.2, (i / 4 - 1) * 154), words[i], -1, 23, FIGURE if i == 6 and nav.armed else Signs.LIME)


func _small() -> void:
	draw_set_transform(TACAN.get_center())
	_symbols(0, 0, "112X", 44)
	_pen.flush(self, FIGURE, 1, 7)
	draw_set_transform(LOW_HEIGHT.get_center())
	_symbols(0, 0, "0200", 46)
	_pen.flush(self, LEVELS[1] if see.systems.lit("ALT LOW") else FIGURE, 1, 7)
	draw_set_transform(NET.get_center())
	for i in 3:
		_symbols(0, (i - 1) * 64, ["12", "04", "1"][i], 36)
	_pen.flush(self, FIGURE, 1, 6)
	draw_set_transform(SQUAWK.get_center())
	for i in 6:
		_symbols(0, (i - 2.5) * 86, ["1", "2", "3A", "C", "4", "SBY"][i], 32)
	_pen.flush(self, Signs.LIME, 1, 5.4)
	# Eight pixels a millimetre here.
	draw_set_transform(CORNER.position)
	_symbols(280, 64, "1013", 46)
	for i in 2:
		_symbols(88, 158 + i * 66, ["003", "004"][i], 40)
	_pen.flush(self, PALE, 1, 6.4)
