extends "res://flight/cockpit/strike_faces.gd"
## One transparent texture for the F-15EX's narrow combiner, the line above its keypad, the
## engine and standby displays, and the caution lights.
const FRAME := Rect2(0, 0, 612, 612)
const LINE := Rect2(0, 616, 600, 50) # Above the keypad.
const STANDBY := Rect2(620, 0, 280, 280)
const MONITOR := Rect2(1168, 0, 320, 908) # Engines, hydraulics and fuel.
const CAUTIONS := Rect2(904, 372, 256, 460)
const OFF := Color("ff9d1c")
const FULL := Color("22dd36")
const SKY := Color("0a35c8")
const EARTH := Color("4a4433")


func _init() -> void:
	words_end = -140
	gauge = 178
	steer = Vector3(104, 146, 15)
	bow = Vector2(84, 116)
	rim = Vector2(235, 190)
	quiet = Color("2f3435")
	board = CAUTIONS


# The narrow glass stands where glass_faces.gd has it.
func _on_glass(way: Vector3) -> Vector2:
	return project(way, see.eye)


func _draw() -> void:
	ink = Color("b8ebd9") if panel.night else Color("eaeadf")
	draw_set_transform(Vector2.ZERO)
	draw_rect(LINE, Color("090b0a"))
	for face: Rect2 in [STANDBY, MONITOR]:
		draw_rect(face, Color("05070a"))
	_cautions(panel.powered)
	_standby() # It has a battery of its own.
	if not panel.powered:
		return
	_combiner()
	_keypad()
	_monitor()


# --- Head-up display -------------------------------------------------------------------

func _combiner() -> void:
	var jet: Systems = see.systems
	draw_set_transform(FRAME.get_center())
	var nose := _on_glass(Vector3.FORWARD)
	var path := _on_glass(see.path)
	if path == Vector2.INF:
		path = nose
	path = path.clamp(Vector2(-170, -170), Vector2(170, 180))
	_ladder(Vector2(110, 172), 84)
	_marker(path)
	_pen.flush(self, GREEN, 1, 2.9)
	_pen.path([nose + Vector2(-40, 0), nose + Vector2(-16, 0), nose + Vector2(-8, 12), nose, nose + Vector2(8, 12), nose + Vector2(16, 0), nose + Vector2(40, 0)])
	_headings()
	for item in [[-234.0, 82.0, str(panel.speed_kt)], [138.0, 96.0, str(panel.altitude_ft)]]:
		_pen.box(Rect2(item[0], -138, item[1], 36))
		_symbols(item[0] + item[1] - 9, -120, item[2], 23, 1)
	_alpha_sign(Vector2(-224, -78))
	_symbols(-154, -78, "%.1f" % jet.units(), 18, 1)
	if panel.clearance_ft < 5000:
		_symbols(232, -78, "R %d" % panel.clearance_ft, 18, 1)
	if see.gear:
		_symbols(-154, -50, "VV %d" % (roundi(panel.climb * 19.685) * 10), 15, 1)
	_symbols(words_end, 118, "M %.2f" % jet.mach, 18, 1)
	_symbols(words_end, 146, "%.1fG" % jet.load, 18, 1)
	_weapon()
	_steering()
	if see.target and see.nav.armed and see.reach > 0:
		_ranges()
	else:
		_climb_scale()
	_pen.flush(self, GREEN, 1, 3)
	_bank()
	_break_away()


# --- Keypad ----------------------------------------------------------------------------

## The line above the keys: where the jet is going, or its radios.
func entry() -> Array:
	var nav := panel.avionics
	if nav.guidance and not nav.route.is_empty():
		var lines := Rose.steering(see, nav.route[0])
		return ["STR " + nav.guidance.get_slice(" ", 0), lines[0] + "  " + lines[1]]
	return ["R1 118.50", "HDG %03d'" % panel.heading]


func _keypad() -> void:
	draw_set_transform(LINE.position)
	var words := entry()
	_symbols(18, LINE.size.y * .5, words[0], 29, 0)
	_symbols(LINE.size.x - 18, LINE.size.y * .5, words[1], 29, 1)
	_pen.flush(self, Color("7dff8a"), 1, 4.4)


# --- Engine, hydraulics and fuel -------------------------------------------------------

func _monitor() -> void:
	draw_set_transform(MONITOR.position)
	var jet: Systems = see.systems
	_text(38, 30, "R1", 25, PALE)
	_text(282, 30, "R2", 25, PALE)
	_text(52, 58, "118.50", 22, PALE)
	_text(278, 58, "OFF", 22, PALE)
	_line(Vector2(10, 82), Vector2(310, 82), PALE, 3)
	var rows := [["RPM %", jet.core, 1, 112.0, 103.0], ["TEMP C", jet.egt, 10, 164.0, 1000.0], ["FF PPH", jet.supply, 100, 216.0, INF], ["OIL PSI", jet.pressure, 1, 396.0, INF]]
	for row in rows:
		_text(160, row[3], row[0], 23, PALE)
		for side in 2:
			var at := Vector2(56 if side == 0 else 264, row[3])
			var value: float = row[1][side]
			if jet.core[side] < 12 and row[0] != "TEMP C":
				_badge(Rect2(at - Vector2(36, 18), Vector2(72, 36)), "OFF", 27)
				continue
			var bad: bool = value > row[4] or row[0] == "OIL PSI" and jet.lit("LR"[side] + " OIL PRESS")
			_text(at.x, at.y, str(roundi(value / row[2]) * int(row[2])), 32, RED if bad else Color.WHITE)
	_text(160, 278, "NOZ", 22, PALE)
	_text(160, 304, "POS", 22, PALE)
	_text(160, 330, "%", 22, PALE)
	for side in 2:
		# A needle on a quarter circle, from shut at the top to open at the side.
		var hub := Vector2(22 if side == 0 else 210, 262)
		draw_arc(hub, 84, 0, PI / 2, 30, PALE, 3, true)
		for i in 11:
			var way := Vector2.RIGHT.rotated(i * PI / 20)
			_line(hub + way * 84, hub + way * (70 if i % 5 == 0 else 76), PALE, 2.6)
		for mark in 3:
			var way := Vector2.RIGHT.rotated(mark * PI / 4)
			_text((hub + way * 98).x, (hub + way * 98).y, ["0", "50", "100"][mark], 15, PALE)
		var hand := Vector2.RIGHT.rotated(clampf(jet.nozzles[side] / 100, 0, 1) * PI / 2)
		_line(hub + hand * 14, hub + hand * 68, Color.WHITE, 5)
	_line(Vector2(10, 424), Vector2(310, 424), PALE, 3)
	var circuits := [["PC1", jet.hydraulic[0]], ["UTIL", jet.utility], ["PC2", jet.hydraulic[1]]]
	for i in 3:
		var x := 56 + i * 104
		var psi: float = circuits[i][1]
		var bad := psi < 2000
		var cap := Rect2(x - 36, 434, 72, 58)
		if bad:
			draw_rect(cap, OFF)
		_text(x, 450, circuits[i][0], 22, BLACK if bad else PALE)
		_text(x, 476, str(roundi(psi / 100)), 24, BLACK if bad else Color.WHITE)
		for part in [[0.0, .3, OFF], [.3, .82, FULL], [.82, 1.0, RED]]:
			draw_rect(Rect2(x - 9, 636 - 132 * part[1], 18, 132 * (part[1] - part[0])), part[2])
		var y := 636 - 132 * clampf(psi / 3800, 0, 1)
		draw_colored_polygon([Vector2(x + 11, y), Vector2(x + 31, y - 10), Vector2(x + 31, y + 10)], Color.WHITE)
	_line(Vector2(10, 648), Vector2(310, 648), PALE, 3)
	var tone := GOLD if jet.lit("BINGO") else Color.WHITE
	_text(58, 670, "TOTAL", 23, PALE)
	_text(160, 670, "LBS", 21, PALE)
	_text(262, 670, "INT", 23, PALE)
	_text(66, 700, str(roundi(jet.fuel / 100) * 100), 31, tone)
	_text(256, 700, str(roundi(jet.internal() / 100) * 100), 31, tone)
	# Wings, fuselage and the tanks along it fill from below.
	var inside := jet.internal() / Systems.INTERNAL
	_tank([Vector2(16, 806), Vector2(98, 732), Vector2(98, 818), Vector2(16, 818)], inside)
	_tank([Vector2(112, 730), Vector2(208, 730), Vector2(204, 818), Vector2(116, 818)], jet.conformal() / Systems.CONFORMAL * .4 + inside * .6)
	_tank([Vector2(222, 732), Vector2(304, 806), Vector2(304, 818), Vector2(222, 818)], inside)
	_text(160, 858, "BINGO %d" % jet.bingo, 26, PALE)


func _badge(box: Rect2, words: String, px: int) -> void:
	draw_rect(box, OFF)
	_text(box.get_center().x, box.get_center().y, words, px, BLACK)


func _tank(shape: PackedVector2Array, share: float) -> void:
	var top := lerpf(818, 730, clampf(share, 0, 1))
	for part in Geometry2D.intersect_polygons(shape, PackedVector2Array([Vector2(0, top), Vector2(320, top), Vector2(320, 830), Vector2(0, 830)])):
		draw_colored_polygon(part, FULL)
	draw_polyline(shape + PackedVector2Array([shape[0]]), Color.WHITE, 3, true)


# --- Standby display -------------------------------------------------------------------

func _standby() -> void:
	draw_set_transform(STANDBY.position)
	const HALF := 140.0
	const DEGREE_ := 5.0
	var middle := Vector2(HALF, 128)
	var face := PackedVector2Array([Vector2.ZERO, Vector2(280, 0), Vector2(280, 280), Vector2(0, 280)])
	draw_rect(Rect2(0, 0, 280, 280), SKY)
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var down := Vector2.DOWN.rotated(panel.bank)
	var level := middle + down * rad_to_deg(panel.pitch) * DEGREE_
	var ground := PackedVector2Array([level - tilt * 900, level + tilt * 900, level + tilt * 900 + down * 1400, level - tilt * 900 + down * 1400])
	for part in Geometry2D.intersect_polygons(face, ground):
		draw_colored_polygon(part, EARTH)
	var skyline := Geometry2D.intersect_polyline_with_polygon(PackedVector2Array([level - tilt * 900, level + tilt * 900]), face)
	for run in skyline:
		draw_polyline(run, Color.WHITE, 3, true)
	for i in range(-18, 19):
		var at := level - down * i * 5 * DEGREE_
		if i == 0 or absf((at - middle).dot(down)) > 62:
			continue
		var half := 26 if i % 2 == 0 else 12
		_line(at - tilt * half, at + tilt * half, Color.WHITE, 2.5)
		if i % 2 == 0:
			_text((at + tilt * 42).x, (at + tilt * 42).y, str(absi(i * 5)), 15, Color.WHITE)
	# Bank scale below, and the fixed wings.
	for mark in [-60, -45, -30, -15, 0, 15, 30, 45, 60]:
		var way := Vector2.DOWN.rotated(deg_to_rad(mark))
		_line(middle + way * 92, middle + way * (106 if mark % 30 == 0 else 100), Color.WHITE, 2.6)
	var low := Vector2.DOWN.rotated(clampf(panel.bank, -1.2, 1.2))
	draw_colored_polygon([middle + low * 90, middle + low * 76 + low.orthogonal() * 7, middle + low * 76 - low.orthogonal() * 7], Color.WHITE)
	draw_polyline([middle + Vector2(-44, 0), middle + Vector2(-20, 0), middle + Vector2(-10, 13), middle, middle + Vector2(10, 13), middle + Vector2(20, 0), middle + Vector2(44, 0)], Color.WHITE, 4, true)
	for item in [[Rect2(4, 112, 62, 32), str(panel.speed_kt)], [Rect2(204, 112, 74, 32), str(panel.altitude_ft)], [Rect2(100, 246, 80, 30), "%03d" % panel.heading]]:
		draw_rect(item[0], Color("06080c"))
		draw_rect(item[0], Color.WHITE, false, 2)
		_text(item[0].get_center().x, item[0].get_center().y, item[1], 22, Color.WHITE)
	_text(44, 18, "M %.2f" % see.systems.mach, 18, Color.WHITE)
	_text(240, 18, "29.92", 18, Color.WHITE)
