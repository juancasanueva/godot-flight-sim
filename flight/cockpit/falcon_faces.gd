extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the F-16's wide combiner, its data entry and fault displays,
## the threat scope, the square situation indicator and the drums and tapes of the gauges.
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const SHEET := Vector2i(1536, 1024)
const FRAME := Rect2(0, 0, 700, 700)
const ENTRY := Rect2(708, 0, 468, 160)
const FUEL_FLOW := Rect2(1184, 0, 240, 96)
const TOTAL := Rect2(1184, 104, 230, 72)
const HEIGHT := Rect2(708, 168, 400, 107)
const COUNTERS := Rect2(708, 284, 558, 60)
const SCOPE_FACE := Rect2(0, 708, 312, 312)
const SITUATION := Rect2(320, 708, 312, 312)
const ALPHA_TAPE := Rect2(640, 708, 90, 310)
const CLIMB_TAPE := Rect2(740, 708, 90, 310)
const FAULTS := Rect2(840, 708, 536, 160)

## Middle of the glass in metres from the pilot's design eye, and how far its top leans
## toward the pilot: viper_front.py gives its corners.
const PANE := Vector3(0, -.023, -.7363)
const RAKE := atan(46.0 / 242.0)
const CLEAR := Rect2(-318, -330, 636, 660) # Pixels of the glass that symbols may use.
const LASER := Color("52ff96")
const ENTRY_INK := Color("c4ff3c")
const LED := Color("8cff5a")
const PALE := Color("e4e6df")
const DARK := Color("101314")
const TAPE := 188.0 # Distance of the speed and height scales from the middle,
const TAPE_AT := 70.0 # how far below it they stand,
const TAPE_HALF := 86.0 # and half their length.

var _peak := 1.0 # Highest load of the sortie.


## As project() of glass_faces.gd, for this glass.
static func through(way: Vector3, eye := Vector3.ZERO) -> Vector2:
	var up := Vector3(0, cos(RAKE), sin(RAKE))
	var normal := Vector3(0, -sin(RAKE), cos(RAKE))
	var fall := way.dot(normal)
	if fall > -.05:
		return Vector2.INF
	var spot := eye + way * ((PANE - eye).dot(normal) / fall) - PANE
	return Vector2(spot.x, -spot.dot(up)) * SCALE


func _on_glass(way: Vector3) -> Vector2:
	return through(way, see.eye)


func _draw() -> void:
	ink = PALE
	draw_set_transform(Vector2.ZERO)
	for face: Rect2 in [ENTRY, SCOPE_FACE, SITUATION, FAULTS, COUNTERS]:
		draw_rect(face, Color("040705"))
	_height()
	_drum(FUEL_FLOW, "%5d" % (roundi(see.systems.flow / 100) * 100), 74, DARK)
	_drum(TOTAL, "%05d" % (roundi(see.systems.fuel / 100) * 100), 58, DARK)
	_alpha()
	_climb()
	_scope_print()
	if not panel.powered:
		return
	_combiner()
	_entry()
	_scope()
	_situation()
	_counters()
	_faults()


# --- Head-up display -------------------------------------------------------------------

func _combiner() -> void:
	draw_set_transform(FRAME.get_center())
	var nose := _on_glass(Vector3.FORWARD)
	var path := _on_glass(see.path)
	if path == Vector2.INF:
		path = nose
	path = path.clamp(Vector2(-150, -250), Vector2(150, 240))
	_bars()
	_pen.flush(self, LASER, 1, 2.4)
	_marker(path)
	# The gun cross.
	for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		_pen.line(nose + way * 5, nose + way * 16)
	if see.gear:
		_approach(path)
	_scales()
	_left_block()
	_right_block()
	_compass_scale()
	_bank_scale()
	_waypoint()
	_pen.flush(self, LASER, 1, 2.8)
	_break_away()


# As in viper_faces.gd, with points that show at this size.
func _symbols(x: float, y: float, value: String, px: float, align := .5) -> void:
	super(x, y, value, px, align)
	var from := x - Look.Stroke.width(value, px) * align
	for i in value.length():
		if value[i] == ".":
			_pen.arc(Vector2(from + (i * Look.Stroke.ADVANCE + 2) * px / 6, y + px * .43), px * .05, 0, TAU, 6)


# A line on the glass, cut where the glass ends.
func _segment(a: Vector2, b: Vector2) -> void:
	var from := 0.0
	var to := 1.0
	var way := b - a
	for axis in 2:
		var low: float = CLEAR.position[axis] - a[axis]
		var high: float = CLEAR.end[axis] - a[axis]
		if absf(way[axis]) < .001:
			if low > 0 or high < 0:
				return
			continue
		var near := low / way[axis]
		var far := high / way[axis]
		from = maxf(from, minf(near, far))
		to = minf(to, maxf(near, far))
	if from < to:
		_pen.line(a + way * from, a + way * to)


# The horizon and the pitch bars, each at its true angle and turned with the world. They
# follow the flight path sideways.
func _bars() -> void:
	var course := see.heading + atan2(see.path.x, -see.path.z)
	var level := Vector3(sin(course), 0, -cos(course))
	var home := see.frame.transposed()
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var down := Vector2(-tilt.y, tilt.x)
	var nearest := roundi(rad_to_deg(asin(clampf(-see.frame.z.y, -1, 1))) / 5)
	var angles := []
	for i in range(maxi(-17, nearest - 3), mini(17, nearest + 3) + 1):
		angles.append(i * 5.0)
	if see.gear:
		angles.append(-2.5) # The glide slope.
	for angle: float in angles:
		var at := _on_glass(home * (level * cos(deg_to_rad(angle)) + Vector3.UP * sin(deg_to_rad(angle))))
		if at == Vector2.INF or not CLEAR.has_point(at):
			continue
		for s in [-1, 1]:
			var side: Vector2 = tilt * s
			if angle == 0:
				_segment(at + side * 42, at + side * 340)
				continue
			if angle < 0:
				for dash in 4:
					_segment(at + side * (38 + dash * 17), at + side * (48 + dash * 17))
			else:
				_segment(at + side * 38, at + side * 99)
			if angle == -2.5:
				continue
			_segment(at + side * 38, at + side * 38 + down * signf(angle) * 11)
			var spot: Vector2 = at + side * 114
			if CLEAR.has_point(spot):
				_symbols(spot.x, spot.y, str(absi(int(angle))), 14)


# A bracket beside the flight path: fly the marker into its middle.
func _approach(path: Vector2) -> void:
	const TALL := 66.0
	var off := clampf(-(see.systems.alpha - 13) * 33, -90, 90)
	var middle := path + Vector2(-44, off)
	_pen.path([middle + Vector2(12, -TALL), middle + Vector2(0, -TALL), middle + Vector2(0, TALL), middle + Vector2(12, TALL)])
	_pen.line(middle, middle + Vector2(8, 0))


func _scales() -> void:
	for s in [-1, 1]:
		var reading := panel.speed_kt if s < 0 else panel.altitude_ft
		var small := 10 if s < 0 else 100
		var middle := roundi(float(reading) / small)
		for i in range(middle - 9, middle + 10):
			var y := (float(reading) / small - i) * 9.6
			if absf(y) > TAPE_HALF or i < 0:
				continue
			_pen.line(Vector2(s * TAPE, TAPE_AT + y), Vector2(s * (TAPE + (13 if i % 5 == 0 else 7)), TAPE_AT + y))
			if i % 5 == 0 and absf(y) > 21:
				if s < 0:
					_symbols(-TAPE - 19, TAPE_AT + y, "%02d" % i, 14, 1)
				else:
					_thousands(Vector2(TAPE + 19, TAPE_AT + y), "%02d" % (i / 10), str(i % 10), 14)
		var near: float = s * (TAPE + 5)
		var far: float = s * (TAPE + (68 if s < 0 else 92))
		_pen.path([Vector2(near, TAPE_AT), Vector2(near + s * 10, TAPE_AT - 13), Vector2(far, TAPE_AT - 13),
			Vector2(far, TAPE_AT + 13), Vector2(near + s * 10, TAPE_AT + 13)], true)
		_pen.line(Vector2(s * (TAPE - 13), TAPE_AT), Vector2(s * (TAPE - 1), TAPE_AT))
	_symbols(-TAPE - 18, TAPE_AT, str(panel.speed_kt), 16, 1)
	_thousands(Vector2(TAPE + 19, TAPE_AT), str(panel.altitude_ft / 1000), "%03d" % (panel.altitude_ft % 1000), 15)
	_symbols(-TAPE + 10, TAPE_AT - 13, "C", 12, 0)


# A number with a comma.
func _thousands(at: Vector2, many: String, rest: String, px: float) -> void:
	var step := px * Look.Stroke.ADVANCE / 6
	_symbols(at.x, at.y, many, px, 0)
	var x := at.x + many.length() * step - px * .1
	_pen.line(Vector2(x + px * .1, at.y + px * .36), Vector2(x - px * .08, at.y + px * .72))
	_symbols(x + px * .28, at.y, rest, px, 0)


func _left_block() -> void:
	var jet := see.systems
	_peak = maxf(_peak, jet.load)
	_symbols(-150, TAPE_AT - TAPE_HALF - 19, "%.1f" % jet.load, 16, 1)
	if see.nav.armed:
		_symbols(-150, 178, "ARM", 16, 1)
	_symbols(-150, 203, "%.2f" % jet.mach, 16, 1)
	_symbols(-190, 228, "%.1f" % _peak, 16, 1)
	var left := -1
	for item in see.weapons:
		if item.selected:
			left = item.count
	_symbols(-228, 253, see.weapon if see.weapon else "NAV", 16, 0)
	if see.weapon and left >= 0:
		_symbols(-228, 278, str(left), 16, 0)


func _right_block() -> void:
	const X := 146.0
	var feet := panel.clearance_ft
	if feet < 50000:
		_symbols(X, 178, "R", 16, 0)
		_thousands(Vector2(X + 24, 178), str(feet / 1000), "%03d" % (feet % 1000), 16)
		_pen.box(Rect2(X + 18, 165, 78, 26))
	_symbols(X, 203, "AL  500", 16, 0)
	if see.target:
		_symbols(X, 228, "F %s" % Look.range_text(see.target.distance), 16, 0)
		_symbols(X, 253, "%+d" % see.closure(see.target), 16, 0)
	elif not see.nav.route.is_empty():
		var lines := Rose.steering(see, see.nav.route[0])
		_symbols(X, 228, "B " + lines[0].get_slice("/", 1), 16, 0)
		_symbols(X, 253, "0" + lines[1], 16, 0)
		_symbols(X, 278, "%s>%02d" % [lines[0].get_slice("/", 0), _steerpoint()], 16, 0)


# Which of the points of the route comes next.
func _steerpoint() -> int:
	return maxi(1, 5 - see.nav.route.size())


func _compass_scale() -> void:
	const Y := 176.0
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 5) - 2
	for i in 6:
		var mark := (first + i) * 5
		var x := (mark - hdg) * 8.4
		if absf(x) > 92:
			continue
		_pen.line(Vector2(x, Y), Vector2(x, Y - (12 if mark % 10 == 0 else 7)))
		if mark % 10 == 0 and absf(x) > 44:
			_symbols(x, Y + 17, "%02d" % (posmod(mark, 360) / 10), 15)
	_pen.line(Vector2(0, Y - 28), Vector2(0, Y - 15))
	_pen.box(Rect2(-29, Y + 5, 58, 25))
	_symbols(0, Y + 17.5, "%03d" % posmod(roundi(hdg), 360), 17)


func _bank_scale() -> void:
	const MIDDLE := Vector2(0, 168)
	const FAR := 116.0
	for angle: float in [-45, -30, -20, -10, 0, 10, 20, 30, 45]:
		var way := Vector2.DOWN.rotated(deg_to_rad(angle))
		_pen.line(MIDDLE + way * FAR, MIDDLE + way * (FAR + (17 if absf(angle) in [0.0, 30.0, 45.0] else 10)))
	var way := Vector2.DOWN.rotated(clampf(panel.bank, -.9, .9))
	var tip := MIDDLE + way * (FAR - 3)
	_pen.path([tip, tip - way * 13 + way.orthogonal() * 7, tip - way * 13 - way.orthogonal() * 7], true)


# A diamond stands on the next waypoint, and a cue points at it from the flight path.
func _waypoint() -> void:
	if see.nav.route.is_empty():
		return
	var line := see.nav.route[0] - Vector2(see.position.x, see.position.z)
	var spot := _on_glass((see.frame.transposed() * Vector3(line.x, -see.position.y, line.y)).normalized())
	if spot != Vector2.INF and CLEAR.grow(-24).has_point(spot):
		_pen.path([spot + Vector2(0, -11), spot + Vector2(11, 0), spot + Vector2(0, 11), spot + Vector2(-11, 0)], true)


# --- Data entry display ----------------------------------------------------------------

# Five rows of 24 letters.
func _write(row: int, column: float, words: String) -> void:
	_pen.text(Vector2(14 + column * 18.6, 27 + row * 30), words, 17)


func _entry() -> void:
	draw_set_transform(ENTRY.position)
	var nav := panel.avionics
	_write(0, 0, "UHF  305.00  STPT")
	_write(0, 21, "%2d" % _steerpoint())
	for s in [-1, 1]:
		var at := Vector2(14 + 19 * 18.6, 18 + s * 3)
		_pen.path([at + Vector2(-6, 0), at + Vector2(0, s * 7), at + Vector2(6, 0)], true)
	if nav.guidance:
		_write(1, 0, nav.guidance.left(16))
		if not nav.route.is_empty():
			var away := Look.range_text(nav.route[0].distance_to(Vector2(see.position.x, see.position.z)))
			_write(1, 24 - away.length(), away)
	var seconds := int(see.hour * 3600)
	_write(2, 0, "VHF  127.00")
	_write(2, 15, "%2d:%02d:%02d" % [seconds / 3600, seconds / 60 % 60, seconds % 60])
	if see.target:
		_write(3, 0, "TGT  " + see.target.label.left(10))
		var away := Look.range_text(see.target.distance)
		_write(3, 24 - away.length(), away)
	else:
		_write(3, 0, "FUEL  %d" % (roundi(see.systems.fuel / 10) * 10))
		_write(3, 20, " ARM" if nav.armed else "SAFE")
	_write(4, 0, "M  4    1337")
	_write(4, 18, "T   1X")
	_pen.flush(self, ENTRY_INK, 1, 4.2)


# --- Threat warning scope --------------------------------------------------------------

# The rings are printed on the glass; only the threats need power.
func _scope_print() -> void:
	draw_set_transform(SCOPE_FACE.get_center())
	draw_circle(Vector2.ZERO, 156, Color("11180f"))
	var line := Color("8d9a86")
	for r in [46.0, 98.0]:
		_pen.arc(Vector2.ZERO, r, 0, TAU, 56)
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36)
		_pen.line(way * 150, way * (134 if i % 3 == 0 else 142))
	for way: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
		_pen.line(way * 46, way * 150)
	_pen.flush(self, line, 1, 2.2)


func _scope() -> void:
	draw_set_transform(SCOPE_FACE.get_center())
	const R := 150.0
	for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		_pen.line(way * 5, way * 15)
	_pen.flush(self, Color(LED, .8), 1, 3)
	for contact in see.contacts:
		var at := threat(contact) * R
		if contact.kind == Picture.MISSILE:
			if fposmod(see.now, .3) < .2:
				draw_circle(at, 22, Color(LED, .25))
				_symbols(at.x, at.y, "M", 24)
				_pen.arc(at, 24, 0, TAU, 28)
				_pen.flush(self, LED, 1, 5)
		elif contact.kind == Picture.HOSTILE and contact.speed > 0:
			_symbols(at.x, at.y + 4, CODES.get(contact.label.get_slice(" ", 0), "U"), 25)
			_pen.path([at + Vector2(-14, -14), at + Vector2(0, -26), at + Vector2(14, -14)])
			if contact.hunting:
				_pen.path([at + Vector2(0, -42), at + Vector2(40, 0), at + Vector2(0, 40), at + Vector2(-40, 0)], true)
			_pen.flush(self, LED, 1, 3.8)


# --- Horizontal situation --------------------------------------------------------------

func _situation() -> void:
	draw_set_transform(SITUATION.get_center() + Vector2(0, 10))
	const R := 132.0
	var white := Color("eef2ee")
	for i in 72:
		var way := Vector2.UP.rotated(deg_to_rad(i * 5) - see.heading)
		_line(way * R, way * (R - (17 if i % 2 == 0 else 10)), white, 3 if i % 2 == 0 else 2)
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12 - see.heading)
		draw_set_transform(SITUATION.get_center() + Vector2(0, 10) + way * (R - 33), way.angle() + PI / 2)
		_text(0, 0, "NESW"[i / 3] if i % 3 == 0 else str(i * 3), 25, white)
	draw_set_transform(SITUATION.get_center() + Vector2(0, 10))
	for i in 7:
		var way := Vector2.UP.rotated((i + 1) * PI / 4)
		draw_colored_polygon([way * (R + 3), way * (R + 13) + way.orthogonal() * 5, way * (R + 13) - way.orthogonal() * 5], white)
	draw_colored_polygon([Vector2(0, -R + 5), Vector2(-7, -R - 12), Vector2(7, -R - 12)], Look.CYAN)
	var blue := Color("38c8ff")
	var nav := see.nav
	if not nav.route.is_empty():
		var line := nav.route[0] - Vector2(see.position.x, see.position.z)
		var way := Vector2.UP.rotated(atan2(line.x, -line.y) - see.heading)
		_line(way * -84, way * 84, blue, 4)
		draw_colored_polygon([way * 96, way * 76 + way.orthogonal() * 9, way * 76 - way.orthogonal() * 9], blue)
		_text(-124, -140, "%05.1f" % clampf(line.length() / 1000, 0, 999), 25, white)
		_text(-140, -119, "KM", 14, white)
		_text(130, -140, "%03d" % posmod(roundi(rad_to_deg(atan2(line.x, -line.y))), 360), 25, white)
		_text(136, -119, "CRS", 14, white)
	_line(Vector2(0, -17), Vector2(0, 17), white, 4)
	_line(Vector2(-15, -3), Vector2(15, -3), white, 4)
	_line(Vector2(-7, 14), Vector2(7, 14), white, 3)
	_text(-132, 130, "NAV" if nav.route else "TCN", 16, LED)


# --- Gauges ----------------------------------------------------------------------------

# Drums of the altimeter: ten thousands, thousands, and hundreds that roll.
func _height() -> void:
	draw_set_transform(HEIGHT.position)
	draw_rect(Rect2(Vector2.ZERO, HEIGHT.size), Color("050606"))
	var feet := maxi(panel.altitude_ft, 0)
	var middle := HEIGHT.size.y * .5
	for i in 2:
		var cell := Rect2(i * 84 + 6, 8, 74, 91)
		draw_rect(cell, Color("0c0e0f"))
		draw_rect(cell, PALE, false, 3)
		var digit := feet / 10000 if i == 0 else feet / 1000 % 10
		if i == 0 and digit == 0:
			for stripe in 5:
				_line(cell.position + Vector2(maxf(0, stripe * 26 - 20), minf(91, 20 + stripe * 26)), cell.position + Vector2(minf(74, 20 + stripe * 26), maxf(0, stripe * 26 - 20)), Color(PALE, .8), 6)
		else:
			_text(cell.get_center().x, middle, str(digit), 92, PALE)
	var cell := Rect2(178, 8, 214, 91)
	draw_rect(cell, Color("0c0e0f"))
	draw_rect(cell, PALE, false, 3)
	var hundreds := feet % 1000 / 100
	_text(216, middle, str(hundreds), 92, PALE)
	_text(320, middle, "00", 92, PALE)


# A strip that rolls behind a fixed line. Its upper end is `top` when it is not a number.
func _strip(face: Rect2, value: float, small: float, major: int, gap: float) -> void:
	draw_set_transform(face.position)
	draw_rect(Rect2(Vector2.ZERO, face.size), DARK)
	var middle := face.size.y * .5
	var first := roundi(value / small) - 9
	for i in 19:
		var step := first + i
		var y := middle - (step * small - value) / small * gap
		if y < -12 or y > face.size.y + 12:
			continue
		var big := posmod(step, major) == 0
		_line(Vector2(0 if big else 14, y), Vector2(28, y), PALE, 4 if big else 2.4)
		if big:
			var words := _short(absf(step * small))
			_text(58, y, words.substr(1) if words.begins_with("0.") else words, 32, PALE)


func _alpha() -> void:
	var alpha := see.systems.alpha if panel.powered else 0.0
	_strip(ALPHA_TAPE, alpha, 1, 5, 27)
	var middle := ALPHA_TAPE.size.y * .5
	for band in [[11, 15, Color("3f9a4d")], [15, 19, Color("d0a020")], [19, 32, Color("a82c20")]]:
		var low := minf(ALPHA_TAPE.size.y, middle - (band[0] - alpha) * 27)
		var high := maxf(0, middle - (band[1] - alpha) * 27)
		if high < low:
			draw_rect(Rect2(30, high, 12, low - high), band[2])
	_index(PALE)


func _climb() -> void:
	var rate := clampf(panel.climb * .19685, -6, 6) if panel.powered else 0.0
	_strip(CLIMB_TAPE, rate, .1, 5, 17)
	# The half for climbs is pale.
	var zero := clampf(CLIMB_TAPE.size.y * .5 + rate / .1 * 17, 0, CLIMB_TAPE.size.y)
	draw_rect(Rect2(82, 0, 8, zero), Color("9fb4b8"))
	_index(GOLD)


func _index(tone: Color) -> void:
	var middle := ALPHA_TAPE.size.y * .5
	_line(Vector2(0, middle), Vector2(90, middle), tone, 3)
	draw_colored_polygon([Vector2(0, middle - 11), Vector2(17, middle), Vector2(0, middle + 11)], tone)
	draw_colored_polygon([Vector2(90, middle - 11), Vector2(73, middle), Vector2(90, middle + 11)], tone)


# --- Consoles --------------------------------------------------------------------------

func _counters() -> void:
	draw_set_transform(COUNTERS.position)
	var stock := ["  0", "  0", "%3d" % see.chaff if see.chaff >= 0 else " 60", "%3d" % see.flares if see.flares >= 0 else " 60"]
	for i in 4:
		_symbols(74 + i * 137, 30, stock[i], 34)
	_pen.flush(self, LED, 1, 6)


## What the pilot's fault list shows.
func faults() -> Array[String]:
	var found: Array[String] = []
	for item in [["ENG FIRE", "ENG  FIRE"], ["ENGINE", "ENG  A/I  FAIL"], ["HYD OIL", "HYD  PRESS  LOW"], ["FLCS", "FLCS  DUAL  FAIL"], ["FUEL LOW", "FUEL  RESERVE"]]:
		if see.systems.lit(item[0]):
			found.append(item[1])
	return found


func _faults() -> void:
	draw_set_transform(FAULTS.position)
	var found := faults()
	if found.is_empty():
		_symbols(268, 40, "FLCS   ENG   AV", 25)
	for i in mini(found.size(), 3):
		_symbols(28, 34 + i * 46, found[i], 25, 0)
	_pen.flush(self, LED, 1, 5)
