extends "res://flight/cockpit/viper_faces.gd"
## One transparent texture for the A-10's combiner, caution panel, control display and the
## counters and clocks between the modelled dials.
const Systems := preload("res://flight/cockpit/warthog_systems.gd")
const COMBINER := Rect2(0, 0, 512, 612)
const COURSE := Rect2(512, 0, 288, 288)
const SCOPE_FACE := Rect2(800, 0, 288, 288)
const CAUTIONS := Rect2(1088, 0, 448, 628)
const CONTROL := Rect2(800, 292, 280, 203)
const SIGNALS := Rect2(1088, 636, 440, 136) # Countermeasures display on the console.
const JAMMER := Rect2(512, 292, 180, 40)
const MISSILES := Rect2(512, 336, 180, 40)
const DECOYS := Rect2(512, 380, 194, 40)
const KEYPAD := Rect2(512, 424, 130, 50)
const RADIO := Rect2(650, 424, 130, 42)
const CLOCK := Rect2(512, 500, 256, 256)
const HEIGHT := Rect2(780, 500, 198, 72)
const BARO := Rect2(980, 500, 100, 42)
const TOTAL := Rect2(780, 580, 138, 48)
const FANS := [Rect2(780, 636, 96, 48), Rect2(884, 636, 96, 48)]
const MILES := Rect2(780, 692, 100, 44)
const TRACK := Rect2(888, 692, 100, 44)
const WHISKEY := Rect2(0, 620, 368, 224) # Standby compass.

## Where the glass stands, in metres from the pilot's design eye.
const GLASS := Vector3(0, -.004, -.750)
const LEAN := atan(56.0 / 232.0) # The top leans toward the pilot.
const SCALE := 2560.0 # Pixels per metre of glass.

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


func _draw() -> void:
	ink = Color("b8ebd9") if panel.night else Color("eaeadf")
	var power := panel.powered
	_course()
	_whiskey()
	for face: Rect2 in [SCOPE_FACE, CONTROL, SIGNALS, JAMMER, MISSILES, DECOYS, KEYPAD, RADIO, CLOCK]:
		draw_set_transform(Vector2.ZERO)
		draw_rect(face, Color("060b08"))
	_counters()
	_cautions(power)
	if not power:
		return
	_combiner()
	_threats(SCOPE_FACE)
	_signals()
	_control()
	_clock_face()


# --- Head-up display -------------------------------------------------------------------

## Pixel of the combiner, from its middle, that covers a direction of the aircraft frame
## for an eye at this place. The symbols therefore stay on the world when the head moves.
static func project(way: Vector3, eye := Vector3.ZERO) -> Vector2:
	var up := Vector3(0, cos(LEAN), sin(LEAN))
	var normal := Vector3(0, -sin(LEAN), cos(LEAN))
	var fall := way.dot(normal)
	if fall > -.05:
		return Vector2.INF
	var spot := eye + way * ((GLASS - eye).dot(normal) / fall) - GLASS
	return Vector2(spot.x, -spot.dot(up)) * SCALE


func _on_glass(way: Vector3) -> Vector2:
	return project(way, see.eye)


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
	path = path.clamp(Vector2(-175, -215), Vector2(175, 170))
	_ladder(path)
	_pen.arc(path, 9, 0, TAU, 24)
	for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP]:
		_pen.line(path + way * 9, path + way * (27 if way.y == 0 else 20))
	_pen.flush(self, GREEN, 1, 2.7)
	_symbols(-232, -62, str(panel.speed_kt), 26, 0)
	_symbols(232, -62, str(panel.altitude_ft), 26, 1)
	_symbols(232, -26, "%dR" % panel.clearance_ft, 17, 1)
	_symbols(-232, -240, "%.1f" % see.systems.load, 21, 0)
	_symbols(-232, -26, "M%.2f" % see.systems.mach, 17, 0)
	var y := 96.0
	for words: String in [see.weapon if see.weapon else "NAV",
			"%d" % see.weapons[0].count if see.weapon == "GUN" and see.weapons[0].count >= 0 else "D%d/F%d" % [maxi(see.chaff, 0), maxi(see.flares, 0)] if see.flares >= 0 else "D5/B1",
			"ARM" if panel.avionics.armed else "SAFE"]:
		_symbols(-232, y, words, 19, 0)
		y += 29
	_steering()
	_heading_tape()
	_pen.flush(self, GREEN, 1, 3)
	if panel.sink_warning:
		for s in [-1, 1]:
			_pen.line(Vector2(-110 * s, -110), Vector2(110 * s, 110))
		_pen.flush(self, GREEN, 1, 5)
		_symbols(0, -150, "PULL UP", 26)
		_pen.flush(self, GREEN, 1, 3.4)


# Every bar lies at its true angle above or below the world's horizon.
func _ladder(path: Vector2) -> void:
	var level := Vector3(sin(see.heading + atan2(see.path.x, -see.path.z)), 0, 0)
	level.z = -cos(see.heading + atan2(see.path.x, -see.path.z))
	var home := see.frame.transposed()
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var nearest := roundi(rad_to_deg(asin(clampf((see.frame * see.path).y, -1, 1))) / 5)
	for i in range(maxi(-17, nearest - 3), mini(17, nearest + 3) + 1):
		var angle := deg_to_rad(i * 5)
		var at := _on_glass(home * (level * cos(angle) + Vector3.UP * sin(angle)))
		if at == Vector2.INF or absf(at.y) > 262 or absf(at.x) > 190:
			continue
		var down := tilt.orthogonal() * -1
		for s in [-1, 1]:
			var end := 150 if i == 0 else 104
			if i < 0:
				for dash in 4:
					_pen.line(at + tilt * s * (36 + dash * 18), at + tilt * s * (47 + dash * 18))
			else:
				_pen.line(at + tilt * s * 36, at + tilt * s * end)
			if i:
				_pen.line(at + tilt * s * end, at + tilt * s * end + down * signi(i) * 10)
				var words := "%02d" % absi(i * 5)
				var spot: Vector2 = at + tilt * s * (end + 17)
				_symbols(spot.x, spot.y, words, 15)
	_pen.flush(self, GREEN, 1, 2.6)


# The next steerpoint: a square over it, and its name, distance and time.
func _steering() -> void:
	var nav := panel.avionics
	if nav.route.is_empty() or not nav.guidance:
		_symbols(232, 96, "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 19, 1)
		return
	var next := nav.route[0]
	var way := Vector3(next.x, 0, next.y) - see.position
	var away := Vector2(way.x, way.z).length()
	var at := _on_glass((see.frame.transposed() * way).normalized())
	if at != Vector2.INF and absf(at.x) < 215 and absf(at.y) < 240:
		_pen.box(Rect2(at - Vector2(7, 7), Vector2(14, 14)))
		_pen.line(at + Vector2(0, -7), at + Vector2(0, -24))
	_symbols(232, 96, nav.guidance.get_slice(" ", 0), 19, 1)
	_symbols(232, 125, Look.range_text(away) + " KM", 19, 1)
	var seconds := roundi(away / maxf(see.speed, 30))
	_symbols(232, 154, "%02d:%02d" % [seconds / 60, seconds % 60], 19, 1)


func _heading_tape() -> void:
	const Y := 206.0
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 5) - 3
	for i in 8:
		var mark := (first + i) * 5
		var x := (mark - hdg) * 9.0
		if absf(x) > 135:
			continue
		_pen.line(Vector2(x, Y), Vector2(x, Y + (12 if mark % 10 == 0 else 7)))
		if mark % 10 == 0:
			_symbols(x, Y + 24, "%02d" % (posmod(mark, 360) / 10), 18)
	_pen.path([Vector2(-8, Y - 13), Vector2(0, Y - 3), Vector2(8, Y - 13)])
	if not panel.avionics.route.is_empty():
		var line := panel.avionics.route[0] - Vector2(see.position.x, see.position.z)
		var off := rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI))
		var x := clampf(off * 9, -135, 135)
		_pen.line(Vector2(x, Y - 2), Vector2(x, Y - 17))


# --- Instruments -----------------------------------------------------------------------

func _course() -> void:
	var centre := COURSE.get_center()
	draw_set_transform(centre)
	draw_circle(Vector2.ZERO, 144, Color("0b0e10"))
	for i in 72:
		var v := Vector2.UP.rotated(deg_to_rad(i * 5) - see.heading)
		_line(v * 130, v * (112 if i % 2 == 0 else 121), ink, 3)
		if i % 6 == 0:
			var word: String = "NESW"[i / 18] if i % 18 == 0 else str(i / 2)
			draw_set_transform(centre + v * 95, v.angle() + PI * .5)
			_text(0, 0, word, 25, ink)
			draw_set_transform(centre)
	for i in 8:
		var v := Vector2.UP.rotated(i * PI / 4)
		_line(v * 134, v * 143, ink, 4)
	if not panel.avionics.route.is_empty():
		var line := panel.avionics.route[0] - Vector2(see.position.x, see.position.z)
		var way := Vector2.UP.rotated(atan2(line.x, -line.y) - see.heading)
		# Course arrow with its deviation bar, and the bearing pointer outside.
		_line(way * -78, way * -38, GOLD, 5)
		_line(way * 38, way * 74, GOLD, 5)
		draw_colored_polygon([way * 84, way * 62 + way.orthogonal() * 10, way * 62 - way.orthogonal() * 10], GOLD)
		var drift := wrapf(atan2(line.x, -line.y) - atan2((see.frame * see.path).x, -(see.frame * see.path).z), -PI, PI)
		var shift := way.orthogonal() * -clampf(drift * 90, -34, 34)
		_line(way * -34 + shift, way * 34 + shift, GOLD, 5)
		draw_colored_polygon([way * 143, way * 128 + way.orthogonal() * 8, way * 128 - way.orthogonal() * 8], Color("7fd0ff"))
	for i in [-2, -1, 1, 2]:
		draw_circle(Vector2(i * 17, 0), 3, ink, false, 1.5, true)
	_line(Vector2(0, -20), Vector2(0, 24), ink, 5)
	_line(Vector2(-20, -2), Vector2(20, -2), ink, 5)
	_line(Vector2(-8, 20), Vector2(8, 20), ink, 4)
	draw_colored_polygon([Vector2(-9, -143), Vector2(9, -143), Vector2(0, -124)], ink)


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


func _drum(face: Rect2, words: String, px: int, back := Color("101314"), tone := Color.TRANSPARENT) -> void:
	draw_set_transform(face.position)
	draw_rect(Rect2(Vector2.ZERO, face.size), back)
	var wide := face.size.x / words.length()
	for i in words.length():
		if i:
			_line(Vector2(i * wide, 0), Vector2(i * wide, face.size.y), Color(0, 0, 0, .7), 2)
		_text((i + .5) * wide, face.size.y * .5, words[i], px, tone if tone.a > 0 else ink)
	draw_rect(Rect2(0, 0, face.size.x, face.size.y * .16), Color(0, 0, 0, .45))
	draw_rect(Rect2(0, face.size.y * .84, face.size.x, face.size.y * .16), Color(0, 0, 0, .45))


func _counters() -> void:
	var jet: Systems = see.systems
	# The altimeter's drums: ten thousands, thousands, and hundreds that roll.
	_drum(HEIGHT, "%05d" % (panel.altitude_ft / 10 * 10), 50)
	_drum(BARO, "2992", 28)
	_drum(TOTAL, "%05d" % (roundi(jet.fuel / 50) * 50), 34)
	for i in 2:
		_drum(FANS[i], "%02d" % roundi(jet.fan[i]), 38)
	var away := 0.0
	if not panel.avionics.route.is_empty():
		away = Vector2(see.position.x, see.position.z).distance_to(panel.avionics.route[0]) / 1852
	_drum(MILES, "%03d" % mini(999, roundi(away)), 32)
	_drum(TRACK, "%03d" % panel.heading, 32)
	_drum(RADIO, "251.000", 26, Color("1a1012"))


# --- Lights and small displays ---------------------------------------------------------

## True when a caption of the panel is lit.
func alight(caption: String) -> bool:
	if not panel.powered or caption.is_empty():
		return false
	return testing or notes.get(caption.replace("\n", " "), false) or see.systems.lit(caption.replace("\n", " "))


func _cautions(power: bool) -> void:
	draw_set_transform(CAUTIONS.position)
	draw_rect(Rect2(Vector2.ZERO, CAUTIONS.size), Color("0a0c0d"))
	var cell := CAUTIONS.size / Vector2(4, 12)
	for i in CAPTIONS.size():
		var box := Rect2(Vector2(i % 4, i / 4) * cell, cell).grow(-3.5)
		var on := power and alight(CAPTIONS[i])
		draw_rect(box, Color("4a3208") if on else Color("15191a"))
		draw_rect(box, Color("2a2f31"), false, 2)
		var tone := Color("ffc13a") if on else Color("3f4646")
		var lines: PackedStringArray = CAPTIONS[i].split("\n")
		for j in lines.size():
			_text(box.get_center().x, box.get_center().y + (j - (lines.size() - 1) * .5) * 19, lines[j], 17, tone)


func _signals() -> void:
	draw_set_transform(SIGNALS.position)
	var chaff := see.chaff if see.chaff >= 0 else 240
	var flares := see.flares if see.flares >= 0 else 120
	_text(220, 44, "%03d   %03d   000   A" % [chaff, flares], 38, BRIGHT)
	_text(220, 96, "CHAF  FLAR  OTR1  PROG", 30, BRIGHT)
	var launch := see.warning > 1
	draw_set_transform(JAMMER.position)
	_text(90, 20, "XMIT AIR" if see.warning else "SBY AIR", 32, BRIGHT)
	draw_set_transform(MISSILES.position)
	if not launch or fposmod(see.now, .4) < .26:
		_text(90, 20, "LAUNCH" if launch else "ACTIVE", 32, Color("ff6a4a") if launch else BRIGHT)
	draw_set_transform(DECOYS.position)
	_text(97, 20, "A%d F%d" % [chaff, flares], 32, BRIGHT)
	draw_set_transform(KEYPAD.position)
	_text(65, 25, "%s  %d" % [("GUN" if see.weapon == "GUN" else "NPT"), panel.avionics.route.size()], 30, BRIGHT)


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
		var y := 22 + i * 32
		draw_string(panel.face, Vector2(10, y + 8), rows[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 23, BRIGHT)
		draw_string(panel.face, Vector2(120, y + 8), rows[i][1], HORIZONTAL_ALIGNMENT_RIGHT, 150, 23, BRIGHT)


func _clock_face() -> void:
	draw_set_transform(CLOCK.get_center())
	var second := int(see.hour * 3600) % 60
	for i in 60:
		var v := Vector2.UP.rotated(i * TAU / 60)
		if i <= second:
			_line(v * 100, v * 118, BRIGHT, 5)
		elif i % 5 == 0:
			_line(v * 106, v * 118, Color(BRIGHT, .35), 3)
	_text(0, -18, "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 62, BRIGHT)
	_text(0, 42, "%02d" % second, 48, BRIGHT)
