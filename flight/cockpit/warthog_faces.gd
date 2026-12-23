extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the A-10's combiner, caution panel, control display and the
## counters and clocks between the modelled dials.
const Systems := preload("res://flight/cockpit/warthog_systems.gd")
const SHEET := Vector2i(2048, 1024)
const COURSE := Rect2(512, 0, 360, 360)
const SCOPE_FACE := Rect2(872, 0, 320, 320)
const CAUTIONS := Rect2(1200, 0, 640, 612)
const CONTROL := Rect2(1200, 620, 460, 374)
const SIGNALS := Rect2(512, 620, 640, 150) # Countermeasures display on the console.
const JAMMER := Rect2(512, 780, 217, 50)
const MISSILES := Rect2(512, 836, 217, 50)
const DECOYS := Rect2(512, 892, 245, 50)
const RADIO := Rect2(740, 780, 183, 50)
const CLOCK := Rect2(0, 620, 256, 256)
const HEIGHT := Rect2(740, 836, 256, 60)
const BARO := Rect2(1000, 780, 120, 47)
const TOTAL := Rect2(1000, 836, 164, 50)
const MILES := Rect2(780, 904, 124, 56)
const TRACK := Rect2(912, 904, 124, 56)
const KNOTS := Rect2(1044, 904, 144, 52)
const WHISKEY := Rect2(1664, 620, 368, 230) # Standby compass.

## Middle of the glass in metres from the pilot's design eye, and how far its top leans
## toward the pilot: warthog_front.py gives its corners.
const PANE := Vector3(0, -.020, -.737)
const RAKE := atan(30.0 / 168.0)
const PALE := Color("e4e6df")
const DRUM := Color("15181a")
const LCD := Color("cfe6c8")
const EDGE := 186.0 # How far from the middle of the glass its words end, pixels,
const FOOT := 168.0 # and those near its foot, where it is narrower.

const CAPTIONS := [
	"ENG START\nCYCLE", "L-HYD\nPRESS", "R-HYD\nPRESS", "GUN\nUNSAFE",
	"ANTI-SKID", "L-HYD\nRES", "R-HYD\nRES", "OXY\nLOW",
	"ELEV\nDISENG", "", "SEAT NOT\nARMED", "BLEED\nAIR LEAK",
	"AIL\nDISENG", "L-AIL\nTAB", "R-AIL\nTAB", "SERVICE\nAIR HOT",
	"PITCH\nSAS", "L-ENG\nHOT", "R-ENG\nHOT", "WINDSHIELD\nHOT",
	"YAW\nSAS", "L-ENG\nOIL PRESS", "R-ENG\nOIL PRESS", "CICU",
	"GCAS", "L-MAIN\nPUMP", "R-MAIN\nPUMP", "",
	"LASTE", "L-WING\nPUMP", "R-WING\nPUMP", "HARS",
	"IFF\nMODE-4", "L-MAIN\nFUEL LOW", "R-MAIN\nFUEL LOW", "L-R TKS\nUNEQUAL",
	"EAC", "L-FUEL\nPRESS", "R-FUEL\nPRESS", "NAV",
	"STALL\nSYS", "L-CONV", "R-CONV", "CADC",
	"APU\nGEN", "L-GEN", "R-GEN", "INST\nINV"]
const BRIGHT := Color("7dff6a") # The green of the small displays.

var notes := {} # Captions that the aircraft lights by itself.
var testing := false # Every light on.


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
	var power := panel.powered
	_course()
	_whiskey()
	_scope_print()
	for face: Rect2 in [CONTROL, SIGNALS, JAMMER, MISSILES, DECOYS, RADIO, CLOCK]:
		draw_set_transform(Vector2.ZERO)
		draw_rect(face, Color("060b08"))
	_counters()
	_cautions(power)
	if not power:
		return
	_combiner()
	_scope()
	_signals()
	_control()
	_clock_face()


# --- Head-up display -------------------------------------------------------------------

func _combiner() -> void:
	draw_set_transform(COMBINER.get_center())
	var middle := _on_glass(Vector3.FORWARD)
	# Gun cross on the line of the barrels.
	_pen.line(middle + Vector2(-13, 0), middle + Vector2(13, 0))
	_pen.line(middle + Vector2(0, -13), middle + Vector2(0, 13))
	_pen.flush(self, GREEN, 1, 2.2)
	var path := _on_glass(see.path)
	if path == Vector2.INF:
		path = middle
	path = path.clamp(Vector2(-140, -180), Vector2(140, 150))
	_ladder(Vector2(130, 190), 62)
	_marker(path)
	_pen.flush(self, GREEN, 1, 2.7)
	_symbols(-EDGE, -92, str(panel.speed_kt), 23, 0)
	_symbols(EDGE, -92, str(panel.altitude_ft), 23, 1)
	_symbols(EDGE, -120, "%dR" % panel.clearance_ft, 16, 1)
	_symbols(-EDGE, -186, "%.1f" % see.systems.load, 19, 0)
	_symbols(-EDGE, -120, "M%.2f" % see.systems.mach, 16, 0)
	var y := 86.0
	for words: String in [see.weapon if see.weapon else "NAV",
			"%d" % see.weapons[0].count if see.weapon == "GUN" and see.weapons[0].count >= 0 else "D%d/F%d" % [maxi(see.chaff, 0), maxi(see.flares, 0)] if see.flares >= 0 else "D5/B1",
			"ARM" if panel.avionics.armed else "SAFE"]:
		_symbols(-FOOT, y, words, 15, 0)
		y += 26
	_steering()
	_heading_tape()
	_pen.flush(self, GREEN, 1, 3)
	_break_away()


# The next steerpoint: a square over it, and its name, distance and time.
func _steering() -> void:
	var nav := panel.avionics
	if nav.route.is_empty() or not nav.guidance:
		_symbols(FOOT, 86, "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 15, 1)
		return
	var next := nav.route[0]
	var way := Vector3(next.x, 0, next.y) - see.position
	var away := Vector2(way.x, way.z).length()
	var at := _on_glass((see.frame.transposed() * way).normalized())
	if at != Vector2.INF and absf(at.x) < 180 and absf(at.y) < 195:
		_pen.box(Rect2(at - Vector2(7, 7), Vector2(14, 14)))
		_pen.line(at + Vector2(0, -7), at + Vector2(0, -24))
	_symbols(FOOT, 86, nav.guidance.get_slice(" ", 0), 15, 1)
	_symbols(FOOT, 112, Look.range_text(away) + " KM", 15, 1)
	var seconds := roundi(away / maxf(see.speed, 30))
	_symbols(FOOT, 138, "%02d:%02d" % [seconds / 60, seconds % 60], 15, 1)


func _heading_tape() -> void:
	const Y := 176.0
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 5) - 3
	for i in 8:
		var mark := (first + i) * 5
		var x := (mark - hdg) * 9.0
		if absf(x) > 135:
			continue
		_pen.line(Vector2(x, Y), Vector2(x, Y + (12 if mark % 10 == 0 else 7)))
		if mark % 10 == 0:
			_symbols(x, Y + 23, "%02d" % (posmod(mark, 360) / 10), 16)
	_pen.path([Vector2(-8, Y - 13), Vector2(0, Y - 3), Vector2(8, Y - 13)])
	if not panel.avionics.route.is_empty():
		var line := panel.avionics.route[0] - Vector2(see.position.x, see.position.z)
		var off := rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI))
		var x := clampf(off * 9, -135, 135)
		_pen.line(Vector2(x, Y - 2), Vector2(x, Y - 17))


# --- Instruments -----------------------------------------------------------------------

func _course() -> void:
	const R := 180.0 # Pixels from the middle to the edge of the window.
	var centre := COURSE.get_center()
	draw_set_transform(centre)
	draw_circle(Vector2.ZERO, R, Color("26282a"))
	draw_circle(Vector2.ZERO, R * .87, Color("1b1d1f"))
	for i in 72:
		var v := Vector2.UP.rotated(deg_to_rad(i * 5) - see.heading)
		_line(v * R * .87, v * R * (.78 if i % 2 == 0 else .82), ink, 3 if i % 2 == 0 else 2)
		if i % 6 == 0:
			var word: String = "NESW"[i / 18] if i % 18 == 0 else str(i / 2)
			draw_set_transform(centre + v * R * .67, v.angle() + PI * .5)
			_text(0, 0, word, 27, ink)
			draw_set_transform(centre)
	for i in 8:
		var v := Vector2.UP.rotated(i * PI / 4)
		draw_colored_polygon([v * R * .89, v * R * .97 + v.orthogonal() * 5, v * R * .97 - v.orthogonal() * 5], ink)
	if not panel.avionics.route.is_empty():
		var line := panel.avionics.route[0] - Vector2(see.position.x, see.position.z)
		var way := Vector2.UP.rotated(atan2(line.x, -line.y) - see.heading)
		var side := way.orthogonal()
		# Course arrow with its deviation bar, and the bearing pointer outside.
		_line(way * -104, way * -52, ink, 5)
		_line(way * 52, way * 88, ink, 5)
		draw_colored_polygon([way * 106, way * 82 + side * 9, way * 82 - side * 9], ink)
		var drift := wrapf(atan2(line.x, -line.y) - atan2((see.frame * see.path).x, -(see.frame * see.path).z), -PI, PI)
		var shift := side * -clampf(drift * 110, -44, 44)
		_line(way * -47 + shift, way * 47 + shift, ink, 5)
		for i in [-2, -1, 1, 2]:
			draw_circle(side * i * 22, 3, Color(ink, .8), true, -1, true)
		draw_colored_polygon([way * 176, way * 158 + side * 9, way * 158 - side * 9], ink)
		_line(way * -158, way * -176, ink, 6)
	_line(Vector2(0, -22), Vector2(0, 26), ink, 4)
	_line(Vector2(-22, -2), Vector2(22, -2), ink, 4)
	_line(Vector2(-9, 22), Vector2(9, 22), ink, 4)
	draw_colored_polygon([Vector2(-8, -R), Vector2(8, -R), Vector2(0, -R * .87)], Color("e07a35"))


# Lines on the glass of the warning receiver.
func _scope_print() -> void:
	draw_set_transform(SCOPE_FACE.get_center())
	draw_circle(Vector2.ZERO, 160, Color("0d1519"))
	for r in [26.0, 78.0, 132.0]:
		_pen.arc(Vector2.ZERO, r, 0, TAU, 56)
	for way: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
		_pen.line(way * 26, way * 152)
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36)
		_pen.line(way * 152, way * (138 if i % 3 == 0 else 145))
	_pen.flush(self, Color("71858c"), 1, 2)


func _scope() -> void:
	draw_set_transform(SCOPE_FACE.get_center())
	const R := 150.0
	for i in 4:
		_pen.arc(Vector2.UP.rotated((i + .5) * PI / 2) * 9, 5, 0, TAU, 12)
	_pen.flush(self, BRIGHT, 1, 2.6)
	for contact in see.contacts:
		var at := threat(contact) * R
		if contact.kind == Picture.MISSILE:
			if fposmod(see.now, .3) < .2:
				_symbols(at.x, at.y, "M", 26)
				_pen.arc(at, 25, 0, TAU, 28)
				_pen.flush(self, BRIGHT, 1, 5)
		elif contact.kind == Picture.HOSTILE and contact.speed > 0:
			_symbols(at.x, at.y + 4, CODES.get(contact.label.get_slice(" ", 0), "U"), 27)
			_pen.path([at + Vector2(-15, -15), at + Vector2(0, -28), at + Vector2(15, -15)])
			if contact.hunting:
				_pen.path([at + Vector2(0, -44), at + Vector2(42, 0), at + Vector2(0, 42), at + Vector2(-42, 0)], true)
			_pen.flush(self, BRIGHT, 1, 3.8)


# A compass card that swims in its bowl: it leans with the bank.
func _whiskey() -> void:
	draw_set_transform(Vector2.ZERO)
	draw_rect(WHISKEY, Color("0c0f10"))
	draw_set_transform(WHISKEY.get_center(), clampf(-panel.bank, -.3, .3))
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 10) - 4
	for i in 10:
		var mark := (first + i) * 10
		var off := deg_to_rad(mark - hdg)
		var x := sin(off) * 250
		if absf(x) > 180:
			continue
		var tone := Color(ink, cos(off * 1.4))
		_line(Vector2(x, 26), Vector2(x, 62 if mark % 30 == 0 else 48), tone, 6)
		if mark % 30 == 0:
			var turn := posmod(mark, 360)
			_text(x, -22, "NESW"[turn / 90] if turn % 90 == 0 else str(turn / 10), 62, tone)
	draw_set_transform(WHISKEY.get_center())
	_line(Vector2(0, -90), Vector2(0, 90), Color("ff8a4c"), 4)


func _counters() -> void:
	# The altimeter's drums: ten thousands, thousands, and hundreds that roll.
	_drum(HEIGHT, "%05d" % (panel.altitude_ft / 10 * 10), 50, DRUM)
	_drum(BARO, "2992", 36, DRUM)
	_drum(TOTAL, "%05d" % (roundi(see.systems.fuel / 50) * 50), 42, DRUM)
	_drum(KNOTS, "%03d" % clampi(roundi(panel.speed_kt), 0, 999), 44, DRUM)
	var away := 0.0
	if not panel.avionics.route.is_empty():
		away = Vector2(see.position.x, see.position.z).distance_to(panel.avionics.route[0]) / 1852
	_drum(MILES, "%03d" % mini(999, roundi(away)), 44, DRUM)
	_drum(TRACK, "%03d" % panel.heading, 44, DRUM)
	_drum(RADIO, "251.000", 34, DRUM)


# --- Lights and small displays ---------------------------------------------------------

## True when a caption of the panel is lit.
func alight(caption: String) -> bool:
	if not panel.powered or caption.is_empty():
		return false
	return testing or notes.get(caption.replace("\n", " "), false) or see.systems.lit(caption.replace("\n", " "))


func _cautions(power: bool) -> void:
	draw_set_transform(CAUTIONS.position)
	draw_rect(Rect2(Vector2.ZERO, CAUTIONS.size), Color("34373a"))
	var cell := CAUTIONS.size / Vector2(4, 12)
	for i in CAPTIONS.size():
		var box := Rect2(Vector2(i % 4, i / 4) * cell, cell).grow(-3)
		var on := power and alight(CAPTIONS[i])
		draw_rect(box, Color("17191a"))
		draw_rect(box, Color("4a4e51"), false, 2)
		var tone := Color("ffc13a") if on else Color("6f7069")
		var lines: PackedStringArray = CAPTIONS[i].split("\n")
		for j in lines.size():
			_text(box.get_center().x, box.get_center().y + (j - (lines.size() - 1) * .5) * 20, lines[j], 20, tone)


func _signals() -> void:
	var middle := SIGNALS.size * .5
	draw_set_transform(SIGNALS.position)
	var chaff := see.chaff if see.chaff >= 0 else 240
	var flares := see.flares if see.flares >= 0 else 120
	_text(middle.x, 42, "%03d   %03d   000   A" % [chaff, flares], 52, BRIGHT)
	_text(middle.x, 106, "CHAF  FLAR  OTR1  PROG", 44, BRIGHT)
	var launch := see.warning > 1
	draw_set_transform(JAMMER.position)
	_text(108, 25, "XMIT AIR" if see.warning else "SBY AIR", 40, BRIGHT)
	draw_set_transform(MISSILES.position)
	if not launch or fposmod(see.now, .4) < .26:
		_text(108, 25, "LAUNCH" if launch else "ACTIVE", 40, Color("ff6a4a") if launch else BRIGHT)
	draw_set_transform(DECOYS.position)
	_text(122, 25, "A%dB%d" % [chaff, flares], 40, BRIGHT)


# Navigation page of the control display on the right console.
func _control() -> void:
	draw_set_transform(CONTROL.position)
	var nav := panel.avionics
	var rows := [["STEER INFO", ""], [nav.guidance if nav.guidance else "NO ROUTE", ""]]
	if not nav.route.is_empty():
		var line := nav.route[0] - Vector2(see.position.x, see.position.z)
		rows.append(["BRG %03d" % Look.degrees(atan2(line.x, -line.y)), Look.range_text(line.length()) + " KM"])
	else:
		rows.append(["HDG %03d" % panel.heading, ""])
	rows.append(["GS %d" % panel.speed_kt, "ALT %d" % panel.altitude_ft])
	rows.append(["FUEL %d" % (roundi(see.systems.fuel / 10) * 10), "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60]])
	rows.append(["EGI OK", "A-10C"])
	for i in rows.size():
		var y := 52 + i * 60
		draw_string(panel.face, Vector2(18, y), rows[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 38, BRIGHT)
		draw_string(panel.face, Vector2(200, y), rows[i][1], HORIZONTAL_ALIGNMENT_RIGHT, 242, 38, BRIGHT)


func _clock_face() -> void:
	draw_set_transform(CLOCK.get_center())
	var second := int(see.hour * 3600) % 60
	for i in 60:
		var v := Vector2.UP.rotated(i * TAU / 60)
		if i <= second:
			_line(v * 100, v * 118, LCD, 5)
		elif i % 5 == 0:
			_line(v * 106, v * 118, Color(LCD, .35), 3)
	_text(0, -18, "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 62, LCD)
	_text(0, 42, "%02d" % second, 48, LCD)
