extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the Gripen's head-up display, the window of the keypad below it, the
## systems page and the radio at the left knee, and the caption panel at the right one.
const Systems := preload("res://flight/cockpit/gripen_systems.gd")
const Signs := preload("res://flight/cockpit/gripen_pages/signs.gd")
const Marks := Signs.Marks
const SHEET := Vector2i(1700, 1010)
const ARCH := Rect2(0, 0, 720, 470)
const SYSTEMS := Rect2(724, 0, 648, 492) # Six pixels a millimetre, as in the windows below.
const KEYPAD := Rect2(1376, 0, 306, 360)
const CAPTIONS := Rect2(0, 474, 672, 528)
const RADIO := Rect2(676, 496, 480, 162)
## Middle of the glass in metres from the pilot's design eye, and how far its top leans toward the
## pilot: gripen_front.py has the same.
const PLATE := Vector3(0, 0, -.640)
const TIP := PI * 14 / 180
const POLES := 1000.0 # Below this height above the ground, in feet, two poles stand on the horizon.
const GLOSS := Color("04060a")
const LCD := Color("2fd07f")
const PALE := Color("e8eefc")
const LEVELS := [Color("ff3a26"), Color("ff9226"), Color("ffe04d")] # Warning, caution, advisory.
## The caption panel, row by row: the fault behind each caption, or "" for one that never burns.
const PLACES := [["FIRE", "FIRE"], ["ENGINE", "ENGINE"], ["OIL PRESS", "OIL"], ["DFCS", "DFCS"],
	["HYDR 1", "HYDR 1"], ["HYDR 2", "HYDR 2"], ["FLT CTRL", "FLT CTRL"], ["AIR DATA", ""],
	["FUEL LOW", "FUEL LOW"], ["BINGO", "BINGO"], ["TANK", ""], ["GEN", "GEN"],
	["ECS", "ECS"], ["CABIN", ""], ["OXYGEN", ""], ["CANOPY", ""],
	["PULL UP", "SINK"], ["LOW HT", "ALT LOW"], ["NAV", ""], ["LINK", ""],
	["BRAKES", ""], ["NOSE WHL", ""], ["STORES", ""], ["AIRFRAME", "SKIN"],
	["APU", ""], ["ICE", ""], ["SEAT", ""], ["TRANSP", ""]]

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
	for face: Rect2 in [SYSTEMS, KEYPAD, RADIO]:
		draw_rect(face, GLOSS)
	_captions()
	if not panel.powered:
		return
	_combiner()
	_systems()
	_keypad()
	_radio()


# --- Head-up display -------------------------------------------------------------------

func _combiner() -> void:
	var jet: Systems = see.systems
	draw_set_transform(ARCH.get_center())
	var nose := _on_glass(Vector3.FORWARD)
	var path := _on_glass(see.path)
	if path == Vector2.INF:
		path = nose
	path = path.clamp(Vector2(-140, -130), Vector2(140, 190))
	_horizon()
	_slopes()
	_marker(path)
	if see.gear:
		# The jet is on speed when the bracket stands level with the marker.
		var off := clampf(((jet.on_speed.x + jet.on_speed.y) * .5 - jet.alpha) * 11, -60, 60)
		_pen.path([path + Vector2(-36, off - 20), path + Vector2(-44, off - 20), path + Vector2(-44, off + 20), path + Vector2(-36, off + 20)])
	_pen.flush(self, GREEN, 1, 2.8)
	_heading_scale()
	_left(jet)
	_heights()
	_stores()
	_pen.flush(self, GREEN, 1, 2.7)
	if see.shoot and fposmod(see.now, .45) < .3:
		_symbols(0, 96, "SHOOT", 26)
		_pen.flush(self, GREEN, 1, 3.6)
	_break_away()


# Two short wings and a fin.
func _marker(at: Vector2) -> void:
	for side: int in [-1, 1]:
		_pen.line(at + Vector2(side * 8, 0), at + Vector2(side * 26, 0))
	_pen.path([at + Vector2(-4, 10), at + Vector2(0, 5), at + Vector2(4, 10), at + Vector2(4, 16), at + Vector2(-4, 16)], true)


# Point of the horizon that lies ahead of the jet's track, or beside it, `rise` degrees above it.
func _far(aside: float, rise: float) -> Vector2:
	var course := see.heading + atan2(see.path.x, -see.path.z) + deg_to_rad(aside)
	return _on_glass(see.frame.transposed() * Vector3(sin(course) * cos(deg_to_rad(rise)), sin(deg_to_rad(rise)), -cos(course) * cos(deg_to_rad(rise))))


func _seen(at: Vector2) -> bool:
	return at != Vector2.INF and absf(at.x) < 300 and absf(at.y) < 196


# Long lines at both sides, dots between them, and near the ground two poles whose tops stand at
# the height the jet should have.
func _horizon() -> void:
	var at := _far(0, 0)
	if at == Vector2.INF or absf(at.y) > 190:
		return
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	for side: int in [-1, 1]:
		_pen.line(at + tilt * side * 84, at + tilt * side * 142)
		if side < 0 or absf(at.y) > 22 or absf(panel.bank) > .1: # The height stands at the right.
			_pen.line(at + tilt * side * 180, at + tilt * side * 268)
	for i in range(-2, 3):
		var dot := at + tilt * i * 21
		_pen.line(dot - tilt * 1.5, dot + tilt * 1.5)
	var missing := clampf(1 - panel.clearance_ft / POLES, 0, 1)
	if missing > .02:
		for side: int in [-1, 1]:
			var foot := at + tilt * side * 84
			_pen.line(foot, foot + tilt.orthogonal() * 96 * missing)


# Lines every ten degrees. Their peaks point to the horizon.
func _slopes() -> void:
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	for i in range(-8, 9):
		if i == 0:
			continue
		var at := _far(0, i * 10)
		if not _seen(at):
			continue
		var home := tilt.orthogonal() * (1 if i < 0 else -1) # Toward the horizon.
		for side: int in [-1, 1]:
			var way := tilt * side
			var from := 14.0 if i < 0 else 44.0
			_pen.line(at + way * from, at + way * 58)
			_pen.path([at + way * 58, at + way * 65 + home * 13, at + way * 72])
			_pen.line(at + way * 72, at + way * 118)
		if i < 0:
			_pen.path([at - tilt * 14, at - tilt * 7 + home * 13, at, at + tilt * 7 + home * 13, at + tilt * 14])
		var spot := at + tilt * 92 - home * 14
		_symbols(spot.x, spot.y, str(i * 10), 13)


func _heading_scale() -> void:
	const Y := -158.0
	const PIXELS := 5.2 # For each degree.
	var hdg := rad_to_deg(see.heading)
	var first := roundi(hdg / 5) - 3
	for i in 7:
		var mark := (first + i) * 5
		var x := (mark - hdg) * PIXELS
		if absf(x) > 70:
			continue
		if mark % 10 == 0:
			_symbols(x, Y - 18, str(posmod(mark, 360) / 10), 16)
			_pen.line(Vector2(x, Y - 4), Vector2(x, Y + 4))
		else:
			_pen.line(Vector2(x - 1.5, Y + 3), Vector2(x + 1.5, Y + 3))
	_pen.path([Vector2(-6, Y + 18), Vector2(0, Y + 9), Vector2(6, Y + 18)])
	if panel.avionics.route.is_empty():
		return
	var line := panel.avionics.route[0] - Vector2(see.position.x, see.position.z)
	var off := rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI))
	var at := clampf(off * PIXELS, -76, 76)
	_pen.line(Vector2(at, Y + 9), Vector2(at, Y + 24))
	# A ring stands on the point itself.
	var spot := _on_glass((see.frame.transposed() * Vector3(line.x, -see.position.y, line.y)).normalized())
	if _seen(spot):
		_pen.arc(spot, 11, 0, TAU, 20)


func _left(jet: Systems) -> void:
	_alpha_sign(Vector2(-216, -84))
	_symbols(-150, -84, "%d" % roundi(jet.alpha), 16, 1)
	_symbols(-223, -60, "G", 15, 0)
	_symbols(-150, -60, "%.1f" % jet.load, 16, 1)
	_symbols(-150, 34, str(panel.speed_kt), 24, 1)
	_symbols(-150, 64, "M %.2f" % jet.mach, 14, 1)
	if see.gear:
		_symbols(-150, 88, "GEAR", 14, 1)


# The scale moves past the hand; its figures are feet.
func _heights() -> void:
	const X := 176.0
	const STEP := 250
	const FAR := 46.0
	var height := panel.altitude_ft
	for i in range(-3, 4):
		var value := (roundi(float(height) / STEP) + i) * STEP
		var y := (float(height) - value) / STEP * FAR
		if absf(y) > 92 or value < 0:
			continue
		if absf(y) > 13: # The height itself stands here.
			_pen.line(Vector2(X, y), Vector2(X + (12 if value % 500 == 0 else 7), y))
		if value % 500 == 0 and absf(y) > 17:
			_symbols(X + 18, y, str(value), 14, 0)
	_pen.path([Vector2(X - 14, -7), Vector2(X - 3, 0), Vector2(X - 14, 7)])
	_symbols(X + 18, 0, str(height), 19, 0)
	if panel.clearance_ft < 5000:
		_symbols(X + 2, 116, "R %d" % panel.clearance_ft, 15, 0)


func _stores() -> void:
	var words := "NAV"
	if see.weapon:
		for item in see.weapons:
			if item.selected:
				words = Signs.short_name(item.code) + (" %d" % item.count if item.count >= 0 else "")
	_symbols(-222, 126, words, 16, 0)
	if see.weapon and not see.nav.armed:
		_pen.line(Vector2(-226, 126), Vector2(-218 + Signs.Stroke.width(words, 16), 126))
	if not see.target:
		var way := Signs.steering(see)
		if way[0]:
			_symbols(-222, 150, "%s %s" % [way[0], way[1]], 15, 0)
		return
	var seconds := see.impact()
	_symbols(-222, 150, "R %s" % Signs.range_text(see.target.distance), 15, 0)
	_symbols(-222, 172, "TTI %02d" % ceili(seconds) if seconds >= 0 else "VC %d" % see.closure(see.target), 15, 0)
	if not see.nav.armed or see.reach <= 0:
		return
	# How far the missile goes, with the target on the same scale.
	const X := 268.0
	const FOOT := 92.0
	const TALL := 170.0
	var far := see.reach * 1.35
	var place := func(metres: float) -> float: return FOOT - clampf(metres / far, 0, 1) * TALL
	var longest: float = place.call(see.reach)
	_pen.line(Vector2(X, FOOT), Vector2(X, longest))
	for y: float in [FOOT, place.call(see.reach * .62), longest]:
		_pen.line(Vector2(X - 9, y), Vector2(X, y))
	var at: float = place.call(see.target.distance)
	_pen.path([Vector2(X + 13, at - 7), Vector2(X + 2, at), Vector2(X + 13, at + 7)])


# --- Windows -------------------------------------------------------------------------------

func _systems() -> void:
	draw_set_transform(SYSTEMS.position)
	draw_rect(Rect2(Vector2.ZERO, SYSTEMS.size), Color("0a1d63"))
	var jet: Systems = see.systems
	var here := see.position - Vector3(see.nav.bounds.get_center().x, 0, see.nav.bounds.get_center().y)
	_symbols(324, 46, "GROUND" if panel.clearance_ft < 30 else "FLIGHT", 32)
	var rows := [["INS ALIGN TIME.", "180S"], ["POS ACCURACY", "-1.0"], ["INS ALIGNMENT", "OK" if panel.powered else "--"], ["A/C POS.", "%s %06.2f KM" % ["N" if here.z < 0 else "S", absf(here.z) / 1000]],
		["", "%s %06.2f KM" % ["E" if here.x > 0 else "W", absf(here.x) / 1000]], ["AIRFRAME", "%d%%" % roundi(jet.condition * 100)]]
	for i in rows.size():
		_symbols(34, 126 + i * 58, rows[i][0], 26, 0)
		_symbols(614, 126 + i * 58, rows[i][1], 26, 1)
	_symbols(614, 466, "PCS.", 22, 1)
	_pen.flush(self, PALE, 1, 4)


# A grid of dark violet cells with the radios and the data link.
func _keypad() -> void:
	draw_set_transform(KEYPAD.position)
	draw_rect(Rect2(Vector2.ZERO, KEYPAD.size), Color("2c2a96"))
	for i in 5:
		_line(Vector2((i + .5) * 61, 0), Vector2((i + .5) * 61, KEYPAD.size.y), Color("17164f"), 3)
	for i in 7:
		_line(Vector2(0, (i + .5) * 55), Vector2(KEYPAD.size.x, (i + .5) * 55), Color("17164f"), 3)
	var way := Signs.steering(see)
	var rows := [["COM1", "118.20"], ["COM2", "243.00"], ["IFF", "3A 1200"], ["LINK", "ON" if see.nav.radar else "OFF"], ["WP", way[0] if way[0] else "--"], ["ALT", str(panel.altitude_ft)]]
	for i in rows.size():
		_symbols(16, 32 + i * 58, rows[i][0], 23, 0)
		_symbols(292, 32 + i * 58, rows[i][1], 23, 1)
	_pen.flush(self, Color("c9ccff"), 1, 3.8)


func _radio() -> void:
	draw_set_transform(RADIO.position)
	draw_rect(Rect2(Vector2.ZERO, RADIO.size), LCD)
	for i in 2:
		Marks.print_dark(self, Vector2(26, 66 + i * 62), ["COM1  118.200", "COM2  243.000"][i], 36)


# Seven rows of four captions. Without a fault they stay dark, and the test of the lamps shows all.
func _captions() -> void:
	draw_set_transform(CAPTIONS.position)
	draw_rect(Rect2(Vector2.ZERO, CAPTIONS.size), GLOSS)
	var jet: Systems = see.systems
	const CELL := Vector2(168, 528 / 7.0)
	for i in PLACES.size():
		var box := Rect2(Vector2(i % 4, i / 4) * CELL, CELL).grow(-5)
		var fault: String = PLACES[i][1]
		var level: int = Systems.WORDS[fault][1] if fault else Systems.CAUTION
		var lit := panel.powered and (testing or fault != "" and jet.lit(fault))
		if lit and level == Systems.WARNING and not testing and fposmod(see.now, .5) > .34:
			lit = false
		draw_rect(box, LEVELS[level] if lit else Color("15181b"))
		var words: String = PLACES[i][0]
		var tall := minf(22, 22 * (box.size.x - 14) / Signs.Stroke.width(words, 22))
		if lit:
			Marks.print_dark(self, box.get_center() + Vector2(0, tall * .5), words, tall, .5)
		else:
			_symbols(box.get_center().x, box.get_center().y, words, tall)
			_pen.flush(self, Color("3a4046"), 1, 3.2)
