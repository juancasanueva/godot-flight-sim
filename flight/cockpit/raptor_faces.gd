extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the F-22's head-up display in its arch, the six lines of the keypad,
## the two small displays beside it and the window of the spare radio.
const RaptorSystems := preload("res://flight/cockpit/raptor_systems.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const Signs := preload("res://flight/cockpit/raptor_pages/signs.gd")
const SHEET := Vector2i(1536, 1024)
const ARCH := Rect2(0, 0, 512, 512)
const CREW := Rect2(516, 0, 500, 360) # At the left: radios, steering, and what is wrong.
const BACKUP := Rect2(1020, 0, 500, 360) # At the right: horizon, speed, height and fuel.
const LINES := Rect2(0, 516, 480, 71) # The first of six, in two columns.
const RADIO := Rect2(968, 516, 440, 140)
## Middle of the glass in metres from the pilot's design eye, and how far its top leans toward the
## pilot: raptor_front.py has the same.
const PLATE := Vector3(0, .001, -.606)
const TIP := PI / 15
const RING := 41.0 # Radius of the dots around the speed and the height.
const TAPE := -186.0 # Height of the heading scale,
const TAPE_HALF := 88.0 # half its length,
const PIXELS := 7.0 # and pixels for each degree.
const WEAPONS := {"AIM-120": "AMRAAM", "AIM-9X": "AIM-9X", "AGM-65": "AGM-65", "GUN": "GUN"}
const MODES := {"AIM-120": "BVR MODE", "AIM-9X": "WVR MODE", "AGM-65": "A/G MODE", "GUN": "GUN MODE"}
const LETTERS := Color("5dff72")
const GLOSS := Color("05070b")
const LEVELS := [Color("ff4a38"), Color("ffe04d"), Color("5dff72")] # Warning, caution, advisory.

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


static func line_of(i: int) -> Rect2:
	return Rect2(LINES.position + Vector2(i / 3 * (LINES.size.x + 4), i % 3 * (LINES.size.y + 4)), LINES.size)


func _draw() -> void:
	draw_set_transform(Vector2.ZERO)
	for i in 6:
		draw_rect(line_of(i), Color("070a08"))
	for face: Rect2 in [CREW, BACKUP, RADIO]:
		draw_rect(face, GLOSS)
	if not panel.powered:
		return
	_combiner()
	_upfront()
	_crew()
	_backup()
	_radio()


# --- Head-up display -------------------------------------------------------------------

func _combiner() -> void:
	var jet: RaptorSystems = see.systems
	draw_set_transform(ARCH.get_center())
	var nose := _on_glass(Vector3.FORWARD)
	var path := _on_glass(see.path)
	if path == Vector2.INF:
		path = nose
	path = path.clamp(Vector2(-108, -130), Vector2(108, 180))
	_ladder(Vector2(106, 158), 70)
	_marker(path)
	if see.gear:
		# The jet is on speed when the bracket stands level with the marker.
		var off := clampf(((jet.on_speed.x + jet.on_speed.y) * .5 - jet.alpha) * 9, -46, 46)
		_pen.path([path + Vector2(-32, off - 20), path + Vector2(-40, off - 20), path + Vector2(-40, off + 20), path + Vector2(-32, off + 20)])
	_pen.flush(self, GREEN, 1, 2.9)
	_pen.path([nose + Vector2(-36, 0), nose + Vector2(-13, 0), nose + Vector2(-6, 9), nose, nose + Vector2(6, 9), nose + Vector2(13, 0), nose + Vector2(36, 0)])
	_heading_scale()
	_ring(Vector2(-168, -34), fposmod(panel.speed_kt, 100) / 100.0)
	_symbols(-168, -34, str(panel.speed_kt), 21)
	_ring(Vector2(168, -34), fposmod(panel.altitude_ft, 1000) / 1000.0)
	_height(Vector2(168, -34))
	_left(jet)
	_right()
	_reach()
	_pen.flush(self, GREEN, 1, 2.9)
	_banks()
	if see.shoot and fposmod(see.now, .45) < .3:
		_symbols(0, 116, "SHOOT", 25)
		_pen.flush(self, GREEN, 1, 3.6)
	_break_away()


# Ten dots, with a pointer that goes round once for each hundred, or for each thousand.
func _ring(hub: Vector2, share: float) -> void:
	for i in 10:
		var dot := hub + Vector2.UP.rotated(i * TAU / 10) * RING
		_pen.line(dot - Vector2(1.6, 0), dot + Vector2(1.6, 0))
	var way := Vector2.UP.rotated(share * TAU)
	_pen.line(hub + way * (RING - 11), hub + way * (RING + 5))


# Thousands of feet stand larger than the rest.
func _height(hub: Vector2) -> void:
	var words := str(panel.altitude_ft)
	var small := words.right(3)
	var large := words.left(-3)
	var wide := Signs.Stroke.width(small, 16)
	var whole := wide + (Signs.Stroke.width(large, 21) + 6 if large else 0.0)
	_pen.text(hub + Vector2(whole * .5 - wide, 9), small, 16)
	_pen.text(hub + Vector2(-whole * .5, 10), large, 21)


func _heading_scale() -> void:
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 5) - 3
	_pen.line(Vector2(-TAPE_HALF, TAPE), Vector2(-29, TAPE))
	_pen.line(Vector2(29, TAPE), Vector2(TAPE_HALF, TAPE))
	for i in 8:
		var mark := (first + i) * 5
		var x := (mark - hdg) * PIXELS
		if absf(x) > TAPE_HALF:
			continue
		_pen.line(Vector2(x, TAPE), Vector2(x, TAPE + (11 if mark % 10 == 0 else 6)))
		if mark % 10 == 0 and absf(x) > 46:
			_symbols(x, TAPE - 12, "%03d" % posmod(mark, 360), 13)
	_pen.box(Rect2(-29, TAPE - 25, 58, 28))
	_symbols(0, TAPE - 11, "%03d" % posmod(roundi(hdg), 360), 19)
	_pen.path([Vector2(-7, TAPE + 22), Vector2(0, TAPE + 13), Vector2(7, TAPE + 22)])
	if panel.avionics.route.is_empty():
		return
	var line := panel.avionics.route[0] - Vector2(see.position.x, see.position.z)
	var off := rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI))
	var at := clampf(off * PIXELS, -TAPE_HALF, TAPE_HALF)
	_pen.path([Vector2(at - 6, TAPE + 30), Vector2(at, TAPE + 15), Vector2(at + 6, TAPE + 30)], true)
	# A diamond stands on the steerpoint itself.
	var spot := _on_glass((see.frame.transposed() * Vector3(line.x, -see.position.y, line.y)).normalized())
	if spot != Vector2.INF and absf(spot.x) < 126 and absf(spot.y) < 176:
		_pen.path([spot + Vector2(0, -13), spot + Vector2(10, 0), spot + Vector2(0, 13), spot + Vector2(-10, 0)], true)


func _pair(x: float, end: float, y: float, title: String, value: String) -> void:
	_symbols(x, y, title, 15, 0)
	_symbols(end, y, value, 15, 1)


func _left(jet: RaptorSystems) -> void:
	var ground := see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384
	_pair(-226, -138, 34, "GS", str(roundi(ground)))
	_pair(-226, -138, 55, "M", "%.2f" % jet.mach)
	_pair(-226, -138, 84, "G", "%.1f" % jet.load)
	_pair(-226, -138, 105, "", "%.1f" % jet.alpha)
	_alpha_sign(Vector2(-219, 105))
	if see.weapon:
		var count := ""
		for item in see.weapons:
			if item.selected and item.count >= 0:
				count = " %d" % item.count
		_symbols(-224, 134, WEAPONS.get(see.weapon, see.weapon) + count, 13, 0) # The ladder needs the room beside it.
		if not see.nav.armed:
			_pen.line(Vector2(-228, 146), Vector2(-130, 122))
	else:
		_symbols(-226, 136, "NAV", 16, 0)


func _right() -> void:
	_pair(138, 226, 34, "VV", str(roundi(panel.climb * 19.685) * 10))
	if panel.clearance_ft < 5000:
		_pair(138, 226, 55, "R", str(panel.clearance_ft))
	var seconds := see.impact()
	if see.target:
		_pair(138, 226, 84, "R", Signs.range_text(see.target.distance))
		_pair(138, 226, 105, "VC", str(see.closure(see.target)))
		_symbols(226, 136, "TTI %02d" % ceili(seconds) if seconds >= 0 else see.target.label.get_slice(" ", 0), 16, 1)
	elif see.nav.guidance and not see.nav.route.is_empty():
		var lines := Rose.steering(see, see.nav.route[0])
		_symbols(226, 84, "1 " + lines[0], 15, 1)
		_pair(138, 226, 105, "TTG", lines[1])


# How far the missile reaches, with the target on the same scale.
func _reach() -> void:
	if not see.target or not see.nav.armed or see.reach <= 0:
		return
	const X := 116.0
	const FOOT := 118.0
	const TALL := 170.0
	var far := see.reach * 1.35
	var place := func(metres: float) -> float: return FOOT - clampf(metres / far, 0, 1) * TALL
	var longest: float = place.call(see.reach)
	var sure: float = place.call(see.reach * .62)
	_pen.line(Vector2(X, FOOT), Vector2(X, longest))
	_pen.line(Vector2(X, longest), Vector2(X + 10, longest))
	_pen.line(Vector2(X, FOOT), Vector2(X + 10, FOOT))
	_pen.box(Rect2(X, sure, 9, FOOT - sure))
	var at: float = place.call(see.target.distance)
	_pen.path([Vector2(X - 13, at - 8), Vector2(X - 2, at), Vector2(X - 13, at + 8)])


# Bank scale at the foot of the glass.
func _banks() -> void:
	const HUB := Vector2(0, 30)
	const FAR := 158.0
	for at in [-45, -30, -20, -10, 0, 10, 20, 30, 45]:
		var way := Vector2.DOWN.rotated(deg_to_rad(at))
		_pen.line(HUB + way * FAR, HUB + way * (FAR + (12 if at % 15 == 0 else 7)))
	var low := Vector2.DOWN.rotated(clampf(panel.bank, -.82, .82))
	_pen.path([HUB + low * (FAR - 3), HUB + low * (FAR - 17) + low.orthogonal() * 7, HUB + low * (FAR - 17) - low.orthogonal() * 7], true)
	_pen.flush(self, GREEN, 1, 2.6)


# --- Keypad ----------------------------------------------------------------------------

## The line for what the pilot types, and the five options beside it.
func upfront() -> Array[String]:
	var nav := panel.avionics
	var lines: Array[String] = ["118.500", "NAV MODE", "HDG %03d'" % panel.heading, "TCN 112X", "ILS OFF", "IFF 1200"]
	if nav.guidance and not nav.route.is_empty():
		var way := Rose.steering(see, nav.route[0])
		lines[3] = "STPT " + nav.guidance.get_slice(" ", 0)
		lines[4] = way[0]
		lines[5] = "ETE " + way[1]
	if see.weapon and nav.armed:
		lines[1] = MODES.get(see.weapon, "A/G MODE")
		if see.target:
			lines[2] = "TGT " + see.target.label.get_slice(" ", 0)
			lines[3] = "RNG " + Signs.range_text(see.target.distance)
			lines[4] = "VC %d" % see.closure(see.target)
			lines[5] = "ALT %.1f" % (see.target.place.y * .00328084)
	elif panel.deck_status == "APPROACH" or see.gear:
		lines[1] = "LAND MODE"
		lines[4] = "ILS 110.30"
	return lines


func _upfront() -> void:
	var lines := upfront()
	for i in lines.size():
		var face := line_of(i)
		draw_set_transform(face.position)
		_symbols(26, face.size.y * .5, ("" if i < 2 else "> ") + lines[i], 38, 0)
		_pen.flush(self, LETTERS, 1, 5)


# --- Small displays beside the keypad ---------------------------------------------------

func _crew() -> void:
	draw_set_transform(CREW.position)
	var jet: RaptorSystems = see.systems
	var nav := panel.avionics
	var trouble := jet.messages()
	# The housings of the warning lights hide the upper edge from most heads.
	if not testing:
		var steered: bool = nav.guidance != "" and not nav.route.is_empty()
		var left := ["COM 118.5", "A/P OFF", "HDG %03d'" % panel.heading, "TCN 112X", "STPT " + (Rose.steering(see, nav.route[0])[0] if steered else "---")]
		var right := ["IFF 1200", "DL " + ("ON" if nav.radar else "OFF"), "%02d:%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60, int(see.hour * 3600) % 60],
			"ILS " + ("ON" if see.gear else "OFF"), "FL %03d" % (panel.altitude_ft / 100)]
		for i in 5:
			if i < 4 or trouble.size() < 6: # The sixth message needs the end of the steering line.
				_symbols(20, 92 + i * 43, left[i], 23, 0)
			if trouble.is_empty() and (i < 4 or not steered):
				_symbols(480, 92 + i * 43, right[i], 23, 1)
		_pen.flush(self, LETTERS, 1, 3.6)
	else:
		trouble = RaptorSystems.WORDS.values()
	# Messages take the right half; the test of the lamps shows the first twelve kinds.
	for i in mini(trouble.size(), 12 if testing else 6):
		var level: int = trouble[i][1]
		_symbols(20 + i / 6 * 240 if testing else 262, 92 + i % 6 * 36, trouble[i][0], 22, 0)
		_pen.flush(self, LEVELS[level], 1, 4.2 if level == 0 else 3.6)
	for i in 3:
		var at := Vector2(250 + (i - 1) * 90, 334)
		_symbols(at.x, at.y, ["COM", "NAV", "ICAW"][i], 18)
		if i == (1 if trouble.is_empty() else 2):
			_pen.box(Rect2(at - Vector2(37, 16), Vector2(74, 32)))
	_pen.flush(self, LETTERS, 1, 3)


func _backup() -> void:
	const SKY := Color("22c6dc")
	const FACE := Rect2(16, 16, 340, 286)
	const PITCH := 6.0 # Pixels for each degree.
	draw_set_transform(BACKUP.position)
	var corners := PackedVector2Array([FACE.position, Vector2(FACE.end.x, FACE.position.y), FACE.end, Vector2(FACE.position.x, FACE.end.y)])
	var middle := FACE.get_center() + Vector2(0, 14)
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var down := Vector2.DOWN.rotated(panel.bank)
	var level := middle + down * rad_to_deg(panel.pitch) * PITCH
	for part in Geometry2D.intersect_polygons(corners, PackedVector2Array([level - tilt * 900, level + tilt * 900, level + tilt * 900 - down * 1600, level - tilt * 900 - down * 1600])):
		draw_colored_polygon(part, SKY)
	for run in Geometry2D.intersect_polyline_with_polygon(PackedVector2Array([level - tilt * 900, level + tilt * 900]), corners):
		draw_polyline(run, Color.WHITE, 4, true)
	for i in range(-18, 19):
		var at := level - down * i * 5 * PITCH
		if i == 0 or absf((at - middle).dot(down)) > 92:
			continue
		var half := 40 if i % 2 == 0 else 20
		_line(at - tilt * half, at + tilt * half, GLOSS if i > 0 else Color.WHITE, 3)
		if i % 2 == 0:
			for side in [-1, 1]:
				_text((at + tilt * side * 60).x, (at + tilt * side * 60).y, str(absi(i * 5)), 20, GLOSS if i > 0 else Color.WHITE)
	draw_rect(FACE, Color.WHITE, false, 3)
	draw_polyline([middle + Vector2(-62, 0), middle + Vector2(-24, 0), middle + Vector2(-12, 15), middle, middle + Vector2(12, 15), middle + Vector2(24, 0), middle + Vector2(62, 0)], Color("ffe04d"), 5, true)
	for item in [[Rect2(20, 141, 74, 36), str(panel.speed_kt)], [Rect2(256, 141, 96, 36), str(panel.altitude_ft)], [Rect2(146, 262, 80, 36), "%03d" % panel.heading]]:
		draw_rect(item[0], GLOSS)
		draw_rect(item[0], Color.WHITE, false, 2.5)
		_text(item[0].get_center().x, item[0].get_center().y, item[1], 27, Color.WHITE)
	# What is left in the tanks.
	var jet: RaptorSystems = see.systems
	var low := jet.lit("BINGO") or jet.lit("FUEL LOW")
	var rail := Rect2(398, 70, 34, 230)
	var tall := rail.size.y * clampf(jet.fuel / jet.INTERNAL, 0, 1)
	draw_rect(Rect2(rail.position.x, rail.end.y - tall, rail.size.x, tall), LEVELS[1] if low else SKY)
	_pen.box(rail)
	for i in 5:
		var y := lerpf(rail.end.y, rail.position.y, i / 4.0)
		_pen.line(Vector2(rail.end.x, y), Vector2(rail.end.x + 10, y))
		_symbols(rail.end.x + 15, y, str(roundi(i * 4.5)), 14, 0)
	_symbols(430, 42, str(roundi(jet.fuel / 100) * 100), 23)
	_symbols(16, 332, "29.92", 18, 0)
	_symbols(188, 332, "M %.2f" % jet.mach, 18)
	_symbols(356, 332, "%.1f G" % jet.load, 18, 1)
	_symbols(430, 332, "FUEL", 18)
	_pen.flush(self, LETTERS, 1, 3.4)


func _radio() -> void:
	draw_set_transform(RADIO.position)
	_symbols(RADIO.size.x * .5, RADIO.size.y * .5, "118.500", 62)
	_pen.flush(self, LETTERS, 1, 9)
