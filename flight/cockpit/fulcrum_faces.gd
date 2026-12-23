extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the MiG-29: the head-up display, the attitude director, the
## course indicator, the tape instruments, the threat lights and the two columns of
## annunciators. Metric, with the words of the jet.
const Sight := preload("res://flight/cockpit/fulcrum_sight.gd")
const Systems := preload("res://flight/cockpit/fulcrum_systems.gd")
const FRAME := Rect2(0, 0, 520, 520)
const LIFT := 40.0 # Pixels from the middle of the frame down to the point GLASS.
const ATTITUDE := Rect2(524, 0, 430, 430)
const COURSE := Rect2(958, 0, 510, 500)
const FUEL := Rect2(1472, 0, 148, 525)
const TELLTALES := Rect2(1624, 0, 272, 1123)
const MODES := Rect2(1900, 0, 136, 281)
const THREAT := Rect2(0, 524, 350, 360)
const OXYGEN := Rect2(354, 524, 282, 198)
const PRESSURE := Rect2(640, 524, 294, 198)
const RAMPS := Rect2(938, 524, 228, 204)
const GEAR := Rect2(1170, 530, 270, 230)
const CARTS := Rect2(1444, 530, 84, 108)
const FLAG := Rect2(1534, 530, 64, 80)
const BARO := Rect2(1444, 644, 120, 51)
const RADIO := Rect2(1170, 764, 200, 60)
const PALE := Color("e8ebe6")
const BACK := Color("14181a")
const CASE := Color("2c3234")
const YELLOW := Color("f2b51e")
const FLARES := 60 # Cartridges of a full dispenser.
const LIT := {"R": Color("ff3a26"), "Y": Color("ffb01c"), "G": Color("4dea6c")}
## Lights from top to bottom, left and right: their words, their colour and what lights them.
const CAPTIONS := [
	[["ПОЖАР|КСА", "R", "APU FIRE"], ["ПОЖАР|ЛЕВ ДВ", "R", "FIRE L"], ["ОБОРОТЫ|ЛЕВ", "R", "L RPM"], ["МАСЛО|ЛЕВ", "R", "L OIL"],
		["МАСЛО|КСА", "R", "GEARBOX"], ["ДВЕ|ГИДРО", "R", "HYDRAULIC"], ["ВЗВЕДЕНО", "Y", "ARMED"], ["ЗАПУСК|ЛЕВ", "G", "L START"],
		["ФОРСАЖ|ЛЕВ", "G", "L WET"], ["ТРИММЕР|РП", "G", "TRIM"], ["ТРИММЕР|ЭЛЕРОН", "G", "TRIM"], ["МАРКЕР", "G", "MARKER"]],
	[["ПОЖАР|ПРАВ ДВ", "R", "FIRE R"], ["ОБОРОТЫ|ПРАВ", "R", "R RPM"], ["МАСЛО|ПРАВ", "R", "R OIL"], ["ОСТАЛОСЬ|550 КГ", "R", "FUEL LOW"],
		["ОТКАЗ|СОС", "R", "FCS"], ["ДЕМПФЕР|ОТКЛ", "Y", "DAMPER"], ["ЗАПУСК|ПРАВ", "G", "R START"], ["ФОРСАЖ|ПРАВ", "G", "R WET"],
		["ТРИММЕР|СТАБИЛИЗ", "G", "TRIM"], ["АРУ ВЗЛЕТ|ПОСАДКА", "G", "SLOW"], ["НС АВАР|ВКЛ", "Y", "PUMP"], ["", "G", ""]]]

var testing := false # Every light on.


func _draw() -> void:
	ink = Color("b8ebd9") if panel.night else PALE
	var power := panel.powered
	_counters(power)
	_attitude(power)
	_course(power)
	_fuel(power)
	_oxygen()
	_pressures(power)
	_wedges(power)
	_landing_gear(power)
	_threat_lights(power)
	_telltales(power)
	if power:
		draw_set_transform(FRAME.get_center() + Vector2(0, LIFT))
		Sight.draw(_pen, see, _nose(), _on_glass)
		_pen.flush(self, GREEN, 1, 2.8)


# The symbols go along with the head, though not off the glass.
func _nose() -> Vector2:
	var at := _on_glass(Vector3.FORWARD)
	return Vector2.ZERO if at == Vector2.INF else at.clamp(Vector2(-45, -40), Vector2(45, 40))


# --- Counters --------------------------------------------------------------------------

func _counters(power: bool) -> void:
	_drum(FLAG, "1" if see.speed * 3.6 >= 1000 else " ", 60, BACK, ink)
	_drum(BARO, "760", 38, BACK, ink)
	_drum(CARTS, "%02d" % clampi(see.flares if see.flares >= 0 else FLARES, 0, 99), 52, BACK, ink)
	draw_set_transform(RADIO.position)
	draw_rect(Rect2(Vector2.ZERO, RADIO.size), Color("0a0505"))
	if power:
		_symbols(100, 30, "124.000", 34)
		_pen.flush(self, Color("ff5a3c"), 1, 4.4)


# --- Attitude director -----------------------------------------------------------------

func _attitude(power: bool) -> void:
	const WIDE := 90.0
	const TALL := 136.0
	const UNIT := 5.4 # Pixels per degree of the tape.
	draw_set_transform(ATTITUDE.get_center())
	draw_circle(Vector2.ZERO, 215, CASE)
	draw_circle(Vector2.ZERO, 150, CASE.lightened(.12))
	var pitch := rad_to_deg(panel.pitch) if power else 14.0
	var window := Rect2(-WIDE, -TALL, WIDE * 2, TALL * 2)
	draw_rect(window, Color("5d6566"))
	var level := clampf(pitch * UNIT, -TALL, TALL)
	draw_rect(Rect2(-WIDE, -TALL, WIDE * 2, level + TALL), Color("c3cac8"))
	var y := level + 6
	while y < TALL: # Hatched below the horizon.
		draw_line(Vector2(-WIDE, y), Vector2(WIDE, y), Color("3d4547"), 2)
		y += 6
	draw_line(Vector2(-WIDE, level), Vector2(WIDE, level), Color("0e1214"), 4)
	for i in range(-18, 19):
		var at := (pitch - i * 5) * UNIT
		if i == 0 or absf(at) > TALL - 14:
			continue
		var tone := Color("16191b") if i > 0 else Color.WHITE
		var half := 24.0 if i % 2 else 56.0
		if i % 2 == 0:
			_text(0, at, str(absi(i * 5)), 34, tone)
			for s in [-1, 1]:
				draw_line(Vector2(s * 30, at), Vector2(s * half, at), tone, 4, true)
		else:
			draw_line(Vector2(-half, at), Vector2(half, at), tone, 3, true)
	for s in [-1, 1]:
		draw_rect(Rect2(s * (WIDE + 5) - 5, -TALL, 10, TALL * 2), Color("171b1d"))
	draw_circle(Vector2.ZERO, 182, CASE, false, 64, true) # The ring over the corners of the window.
	for s in [-1, 1]:
		for mark in [0, 7.5, 15, 22.5, 30, 45, 60]:
			var way := Vector2(s, 0).rotated(deg_to_rad(mark) * s)
			var major := is_equal_approx(fposmod(mark, 15), 0)
			_line(way * 156, way * (182 if major else 170), ink, 6 if major else 4)
			if mark in [15.0, 30.0, 45.0]:
				_text(way.x * 199, way.y * 199, str(roundi(mark)), 27, ink)
	# The bars show where to steer, the rings how far the path is.
	var off := Sight.steer(see) if power else Vector2.INF
	if off != Vector2.INF:
		var bars := Vector2(clampf(off.x * 5, -80, 80), clampf(-off.y * 9, -110, 110))
		draw_line(Vector2(bars.x, -118), Vector2(bars.x, 118), YELLOW, 7, true)
		draw_line(Vector2(-84, bars.y), Vector2(84, bars.y), YELLOW, 7, true)
	var tilt := -panel.bank if power else .5
	var across := Vector2.RIGHT.rotated(tilt)
	var up := Vector2.UP.rotated(tilt)
	for shade in [[Vector2(3, 4), Color(0, 0, 0, .45)], [Vector2.ZERO, Color.WHITE]]:
		for s in [-1, 1]:
			draw_polyline([shade[0] + across * s * 16, shade[0] + across * s * 48, shade[0] + across * s * 58 + up * 12,
				shade[0] + across * s * 68, shade[0] + across * s * 146], shade[1], 8, true)
		draw_line(shade[0] + up * 16, shade[0] + up * 40, shade[1], 8, true)
		draw_arc(shade[0], 14, 0, TAU, 28, shade[1], 7, true)
	_deviation(Vector2(0, -184), Vector2.RIGHT, clampf(off.x / 5, -1, 1) if off != Vector2.INF else 0.0)
	_deviation(Vector2(-190, -56), Vector2.DOWN, clampf(-off.y / 6, -1, 1) if off != Vector2.INF else 0.0)
	if not power:
		_flag(Vector2(-112, -112), -.7, "Т", RED)
	if off == Vector2.INF or not see.gear:
		_flag(Vector2(112, -112), .7, "К", RED)


# A row of dots and the ring that slides along it.
func _deviation(at: Vector2, way: Vector2, share: float) -> void:
	for i in [-3, -2, -1, 1, 2, 3]:
		draw_circle(at + way * i * 19, 3.6, ink, true, -1, true)
	draw_line(at - way.orthogonal() * 9, at + way.orthogonal() * 9, ink, 3)
	draw_arc(at + way * share * 57, 10, 0, TAU, 24, Color.WHITE, 5, true)


func _flag(at: Vector2, turn: float, word: String, color: Color) -> void:
	var across := Vector2.RIGHT.rotated(turn)
	var down := Vector2.DOWN.rotated(turn)
	draw_colored_polygon([at - across * 24 - down * 17, at + across * 24 - down * 17, at + across * 24 + down * 17, at - across * 24 + down * 17], color)
	_text(at.x, at.y, word, 24, Color("2a0c08"))


# --- Course indicator ------------------------------------------------------------------

func _course(power: bool) -> void:
	const RIM := 172.0
	draw_set_transform(COURSE.position)
	draw_rect(Rect2(Vector2.ZERO, COURSE.size), BACK)
	var middle := COURSE.position + Vector2(255, 262)
	draw_set_transform(middle)
	for i in 12: # Fixed marks around the card.
		var way := Vector2.UP.rotated(i * TAU / 12)
		_line(way * (RIM + 6), way * (RIM + 20), Color("9fe07a"), 4)
		if i in [2, 4, 8, 10]:
			_text(way.x * (RIM + 40), way.y * (RIM + 40), str(i * 3), 24, Color("9fe07a"))
	draw_circle(Vector2.ZERO, RIM, Color("23282a"))
	var turn := see.heading if power else 1.1
	for i in 72:
		var way := Vector2.UP.rotated(i * TAU / 72 - turn)
		_line(way * RIM, way * (RIM - (22 if i % 2 == 0 else 13)), ink, 4 if i % 2 == 0 else 3)
		if i % 6 == 0:
			var hub := middle + way * (RIM - 42)
			draw_set_transform(hub, way.angle() + PI / 2)
			_text(0, 0, "СВЮЗ"[i / 18] if i % 18 == 0 else str(i / 2), 36 if i % 18 == 0 else 29, YELLOW if i == 0 else ink)
	draw_set_transform(middle)
	draw_circle(Vector2.ZERO, 98, Color("0c0f10"))
	draw_arc(Vector2.ZERO, 98, 0, TAU, 48, Color("3c4446"), 3, true)
	var goal := Sight.Page.goal(see)
	var way_ := Sight.Page.way_to(see, goal) if goal != Vector2.INF else Vector2.ZERO
	var set_ := deg_to_rad(way_.x) if goal != Vector2.INF else 0.0
	if not see.nav.route.is_empty() and see.nav.route.size() > 1:
		var leg := see.nav.route[1] - see.nav.route[0]
		set_ = atan2(leg.x, -leg.y) if leg.length() > 1 else set_ # Course of the leg after the waypoint.
	# The yellow needle points at the station, the hollow bars show the course that is set.
	var bearing := Vector2.UP.rotated(deg_to_rad(way_.x) - turn)
	if goal != Vector2.INF:
		_line(bearing * 100, bearing * 152, YELLOW, 10)
		draw_colored_polygon([bearing * 170, bearing * 142 + bearing.orthogonal() * 14, bearing * 142 - bearing.orthogonal() * 14], YELLOW)
		_line(bearing * -100, bearing * -150, YELLOW, 10)
	var course := Vector2.UP.rotated(set_ - turn)
	for s in [-1, 1]:
		_line(course * 100 + course.orthogonal() * 11 * s, course * 148 + course.orthogonal() * 11 * s, Color.WHITE, 5)
		_line(course * -100 + course.orthogonal() * 11 * s, course * -140 + course.orthogonal() * 11 * s, Color.WHITE, 5)
	_line(course * 148 + course.orthogonal() * 18, course * 166, Color.WHITE, 5)
	_line(course * 148 - course.orthogonal() * 18, course * 166, Color.WHITE, 5)
	# Bars over the little jet in the middle: course and glide slope.
	var off := Sight.steer(see) if power else Vector2.INF
	for s in [-2, -1, 1, 2]:
		draw_circle(Vector2(s * 30, 0), 3, ink)
		draw_circle(Vector2(0, s * 30), 3, ink)
	var bars := Vector2(clampf(off.x * 8, -62, 62), clampf(-off.y * 8, -62, 62)) if off != Vector2.INF else Vector2.ZERO
	draw_line(Vector2(bars.x, -76), Vector2(bars.x, 76), Color.WHITE, 5, true)
	draw_line(Vector2(-76, bars.y), Vector2(76, bars.y), Color.WHITE, 5, true)
	draw_arc(Vector2.ZERO, 11, 0, TAU, 24, ink, 4, true)
	draw_colored_polygon([Vector2(-11, -RIM - 26), Vector2(11, -RIM - 26), Vector2(0, -RIM - 2)], Color.WHITE)
	var ready := off != Vector2.INF and see.gear
	for s in [-1, 1]:
		var at := Vector2(s * 226, -10)
		if ready:
			draw_rect(Rect2(at - Vector2(10, 44), Vector2(20, 88)), Color("0c0f10"))
		else:
			draw_colored_polygon([at + Vector2(0, -56), at + Vector2(17, 0), at + Vector2(0, 56), at + Vector2(-17, 0)], Color("ff8a1c"))
			_text(at.x, at.y, "К" if s < 0 else "Г", 26, Color("2a1404"))
	_drum(Rect2(COURSE.position + Vector2(24, 24), Vector2(96, 42)), "%03d" % clampi(roundi(way_.y / 1000), 0, 999), 36, Color("050607"), ink)
	_drum(Rect2(COURSE.position + Vector2(390, 24), Vector2(96, 42)), "%03d" % posmod(roundi(rad_to_deg(set_)), 360), 36, Color("050607"), ink)
	draw_set_transform(COURSE.position)
	_text(72, 84, "КМ", 24, ink)
	_text(438, 84, "ЗПУ", 24, ink)


# --- Fuel ------------------------------------------------------------------------------

func _fuel(power: bool) -> void:
	const X := 62.0
	const LOW := 492.0
	const HIGH := 118.0 # Pixels up to 4 tonnes.
	var jet: Systems = see.systems
	var place := func(tonnes: float) -> float: return remap(tonnes, 0, 4, LOW, HIGH)
	draw_set_transform(FUEL.position)
	draw_rect(Rect2(Vector2.ZERO, FUEL.size), CASE)
	draw_line(Vector2(4, 80), Vector2(144, 80), Color.WHITE, 5)
	draw_rect(Rect2(X - 10, HIGH, 20, LOW - HIGH), Color("77766f"))
	draw_rect(Rect2(X + 50, HIGH, 16, 150), Color("77766f")) # The second tape, for drop tanks.
	var held := jet.fuel * .001 if power else 0.0
	draw_rect(Rect2(X - 10, place.call(held), 20, LOW - place.call(held)), Color.WHITE)
	for i in 41:
		var y: float = place.call(i * .1)
		_line(Vector2(X + 12, y), Vector2(X + (26 if i % 5 == 0 else 20), y), ink, 5 if i % 5 == 0 else 3)
	for i in 5:
		_text(X + 38, place.call(i), str(i), 32, ink)
	for i in 11:
		var y := HIGH + i * 15
		_line(Vector2(X + 67, y), Vector2(X + (80 if i % 5 == 0 else 74), y), ink, 3)
	# Marks where the light of a tank comes on.
	for share in [.84, .64, .40]:
		var y: float = place.call(share * jet.HELD * .001)
		draw_colored_polygon([Vector2(X - 14, y), Vector2(X - 36, y - 13), Vector2(X - 36, y + 13)], Color("e7c46a"))
	var last: float = place.call(jet.LAST * .001)
	draw_line(Vector2(4, last), Vector2(144, last), Color("e4334a"), 5)
	_drum(Rect2(FUEL.position + Vector2(10, 18), Vector2(84, 42)), "%03d" % (roundi(jet.range_km() / 10) if power else 0), 36, Color("050607"), ink)
	draw_set_transform(FUEL.position)
	_text(104, 40, "0", 36, ink)
	_text(130, 42, "КМ", 19, ink)


# --- Tapes along the bottom ------------------------------------------------------------

# A pointer that reads a scale to its left (-1) or right (1).
func _wedge(at: Vector2, side: int, color := Color.WHITE) -> void:
	draw_colored_polygon([at, at + Vector2(-side * 20, -10), at + Vector2(-side * 20, 10)], color)


func _oxygen() -> void:
	var jet: Systems = see.systems
	draw_set_transform(OXYGEN.position)
	draw_rect(Rect2(Vector2.ZERO, OXYGEN.size), CASE)
	# Altitude in the cabin, 0 to 14 km.
	var high := func(km: float) -> float: return 182 - km * 11.8
	draw_rect(Rect2(46, high.call(5), 12, high.call(0) - high.call(5)), Color("1f9a78"))
	draw_rect(Rect2(46, high.call(11), 12, high.call(5) - high.call(11)), Color("e6c42c"))
	draw_rect(Rect2(46, high.call(14), 12, high.call(11) - high.call(14)), Color("d8405a"))
	for i in 15:
		_line(Vector2(36, high.call(i)), Vector2(44, high.call(i)), ink, 3 if i % 5 else 5)
	for i in [0, 5, 10]:
		_text(20, high.call(i), str(i), 24, ink)
	_wedge(Vector2(60, high.call(jet.cabin(maxf(see.position.y, 0)))), -1)
	# Oxygen: how much is left, and the feed that blinks with each breath.
	draw_rect(Rect2(92, 12, 44, 140), Color("38b8dc"))
	draw_rect(Rect2(92, 152, 44, 30), Color("d8405a"))
	for i in [1, 2, 3, 4]:
		var y: float = 182 - i * 36.0
		_line(Vector2(92, y), Vector2(100, y), Color.WHITE, 3)
		_text(116, y, str(i * 25), 20, Color.WHITE)
	_wedge(Vector2(138, 182 - 36 * 3.8), -1)
	draw_rect(Rect2(172, 12, 40, 170), Color("38b8dc"))
	if fposmod(see.now, 3.4) < 1.5:
		draw_rect(Rect2(166, 22, 34, 20), Color.WHITE)
	# Pressure of the cabin above that outside.
	var over := func(p: float) -> float: return 158 - p * 300.0
	draw_rect(Rect2(230, over.call(-.02), 12, 24), Color("e6c42c"))
	draw_rect(Rect2(230, over.call(.38), 12, over.call(0) - over.call(.38)), Color.WHITE)
	draw_rect(Rect2(230, 12, 12, over.call(.38) - 12), Color("d8405a"))
	for i in 5:
		_line(Vector2(244, over.call(i * .1)), Vector2(251, over.call(i * .1)), ink, 4)
		_text(266, over.call(i * .1), "." + str(i) if i else "0", 20, ink)
	var outside := clampf(see.position.y / 1000 - 2, 0, 12)
	_wedge(Vector2(229, over.call(minf(outside * .045, .31))), 1, Color("e4f03a"))


func _pressures(power: bool) -> void:
	var jet: Systems = see.systems
	draw_set_transform(PRESSURE.position)
	draw_rect(Rect2(Vector2.ZERO, PRESSURE.size), CASE)
	var place := func(share: float) -> float: return 186 - share * 170.0
	var readings := [jet.bars(0) / 300.0, jet.bars(1) / 300.0, .62, .62]
	for i in 4:
		var x: float = [62, 116, 196, 250][i]
		for band in [[0.0, .3, Color("d32a40")], [.3, .46, Color("f0d02c")], [.46, .78, Color("86605a")], [.78, .84, Color("f0d02c")], [.84, 1.0, Color("d8405a")]]:
			draw_rect(Rect2(x - 7, place.call(band[1]), 14, place.call(band[0]) - place.call(band[1])), band[2])
		var side := 1 if i % 2 == 0 else -1
		_wedge(Vector2(x + side * 9, place.call(clampf(readings[i] if power or i > 1 else 0.0, 0, 1) * .72)), -side)
	for row in [["QД", .81], ["QМ", .6], ["РАК", .2]]:
		_text(24, place.call(row[1]), row[0], 20, ink)
	_text(166, place.call(.62), "Р", 20, ink)


func _wedges(power: bool) -> void:
	draw_set_transform(RAMPS.position)
	draw_rect(Rect2(Vector2.ZERO, RAMPS.size), CASE)
	var place := func(share: float) -> float: return 188 - share * 1.5
	for i in 12:
		var y: float = place.call(i * 10)
		_line(Vector2(70, y), Vector2(88, y), ink, 3)
		_line(Vector2(140, y), Vector2(158, y), ink, 3)
		if i % 2 == 0 and i < 11:
			_text(114, y, str(i * 10), 22, ink)
	_text(114, place.call(113), "ВП", 20, ink)
	var jet: Systems = see.systems
	var open := jet.wedge() if power else 0.0
	for x in [18, 176]:
		draw_rect(Rect2(x, 10, 34, 180), Color("111517"))
		draw_rect(Rect2(x, place.call(open), 34, 190 - place.call(open)), Color.WHITE)


# --- Landing gear, flaps and air brake -------------------------------------------------

func _landing_gear(power: bool) -> void:
	var jet: Systems = see.systems
	draw_set_transform(GEAR.position)
	draw_rect(Rect2(Vector2.ZERO, GEAR.size), Color("0d1012"))
	var outline := PackedVector2Array([Vector2(8, 98), Vector2(104, 78), Vector2(118, 38), Vector2(126, 26), Vector2(135, 23)])
	var other := PackedVector2Array()
	for i in range(outline.size() - 1, -1, -1):
		other.append(Vector2(270 - outline[i].x, outline[i].y))
	draw_polyline(outline + other, ink, 4, true)
	draw_polyline([Vector2(8, 112), Vector2(82, 112), Vector2(82, 130), Vector2(112, 130), Vector2(112, 118), Vector2(158, 118),
		Vector2(158, 130), Vector2(188, 130), Vector2(188, 112), Vector2(262, 112)], ink, 4, true)
	var dark := Color("3a4146")
	var green: Color = LIT.G
	var down := power and (jet.wheels >= 1 or testing)
	var moving := power and jet.wheels > 0 and jet.wheels < 1
	for at in [Vector2(135, 164), Vector2(98, 190), Vector2(172, 190)]:
		draw_circle(at, 13, green if down else dark, true, -1, true)
	# The red light in the middle burns while the wheels travel, or when they are forgotten.
	var forgotten := power and jet.wheels <= 0 and jet.flaps > 1
	draw_circle(Vector2(135, 70), 15, LIT.R if (moving or forgotten or testing and power) else dark, true, -1, true)
	for s in [-1, 1]:
		var x: float = 135.0 + s * 91
		draw_rect(Rect2(x - 32, 62, 64, 9), green if power and (jet.alpha > 9 or jet.flaps > 1 or testing) else dark) # Slats.
		draw_rect(Rect2(x - 32, 124, 64, 9), green if power and (jet.flaps > 1 or testing) else dark)
		draw_rect(Rect2(x - 32, 142, 64, 9), green if power and (jet.flaps >= jet.FLAPS or testing) else dark)
	draw_rect(Rect2(117, 136, 36, 9), LIT.Y if testing and power else dark) # Air brake.


# --- Threat lights ---------------------------------------------------------------------

## Which light of the threat receiver shows a direction: 1 to 4 for 10, 30, 50 and 90
## degrees and 5 for the rear, negative at the left.
static func sector(bearing: float) -> int:
	var angle := absf(rad_to_deg(bearing))
	var i := 1
	for limit in [20, 40, 70, 110]:
		if angle > limit:
			i += 1
	return i if bearing >= 0 else -i


## Fighters whose radar sweeps over this jet, with the most dangerous one first.
func hunters() -> Array:
	var found := see.contacts.filter(func(contact) -> bool:
		if contact.kind != Picture.HOSTILE or contact.speed <= 0 or contact.distance > 40000:
			return false
		var home := wrapf(contact.course - see.heading - contact.bearing + PI, -PI, PI)
		return contact.hunting or absf(home) < 1.05)
	found.sort_custom(func(a, b) -> bool: return a.distance < b.distance if a.hunting == b.hunting else a.hunting)
	return found


func _threat_lights(power: bool) -> void:
	draw_set_transform(THREAT.position)
	draw_rect(Rect2(Vector2.ZERO, THREAT.size), Color("121516"))
	var found := hunters() if power else []
	var main := sector(found[0].bearing) if found else 0
	var others := found.slice(1).map(func(contact) -> int: return sector(contact.bearing))
	var locked := power and see.warning > 0
	var beat := see.warning < 2 or fposmod(see.now, .3) < .18
	var amber := func(on: bool) -> Color: return LIT.Y if on or testing and power else Color("5a4416")
	var hub := Vector2(175, 150)
	draw_circle(hub, 66, LIT.R if (locked and beat or testing and power) else Color("4a1712"), true, -1, true)
	# Strength of the signal: the ring fills from below as the fighter comes near.
	var strong := clampf(1 - found[0].distance / 20000, .05, 1) if found else 0.0
	for i in 14:
		for s in [-1, 1]:
			var from: float = PI / 2 + s * (.62 + i * .175)
			draw_arc(hub, 96, from, from + s * .12, 4, amber.call(found and float(i) / 14 < strong), 6, true)
	for item in [[1, 19, 142], [2, 48, 140], [3, 72, 146], [4, 92, 150], [5, 141, 142]]:
		for s in [-1, 1]:
			var way := Vector2.UP.rotated(deg_to_rad(item[1]) * s)
			var at: Vector2 = hub + way * item[2]
			var mark: int = item[0] * s
			var lit: bool = main == mark
			draw_circle(at, 17, amber.call(lit), true, -1, true)
			var dark := Color("241a08") if lit or testing else Color("c9a24a")
			if item[0] == 5:
				draw_colored_polygon([at + Vector2(s * 9, 0), at + Vector2(-s * 6, -8), at + Vector2(-s * 6, 8)], dark)
			else:
				_text(at.x, at.y, str([10, 30, 50, 90][item[0] - 1]), 20, dark)
			draw_circle(hub + way * (item[2] - 28), 8, LIT.G if power and (testing or mark in others or lit) else Color("15402a"), true, -1, true)
	# The little jet, with a light for threats above and one for those below.
	var jet := [Vector2(0, -76), Vector2(-9, -58), Vector2(-11, -24), Vector2(-46, 24), Vector2(-14, 26), Vector2(-26, 68), Vector2(0, 46)]
	var line := PackedVector2Array(jet)
	for i in range(jet.size() - 2, -1, -1):
		line.append(Vector2(-jet[i].x, jet[i].y))
	for i in line.size():
		line[i] += hub
	draw_polyline(line, ink, 4, true)
	var rise: float = found[0].place.y - see.position.y if found else 0.0
	for s in [-1, 1]:
		var lit: bool = found and (rise > -600 if s < 0 else rise < 600)
		var half := PackedVector2Array()
		for i in 13:
			half.append(hub + Vector2(0, s * 3) + Vector2.RIGHT.rotated(s * i * PI / 12) * 24)
		draw_colored_polygon(half, amber.call(lit))
		_text(hub.x, hub.y + s * 14, "В" if s < 0 else "Н", 20, Color("241a08"))
	# Kind of radar: a fighter lights the first one.
	for i in 6:
		var at := Vector2(50 + i * 50, 316)
		draw_rect(Rect2(at - Vector2(17, 8), Vector2(34, 16)), amber.call(i == 0 and found))
		_text(at.x, at.y + 24, "ПЗХНFС"[i], 21, Color("4fae74"))


# --- Annunciators ----------------------------------------------------------------------

## Whether the light with this cause burns.
func burns(cause: String) -> bool:
	var jet: Systems = see.systems
	var near := panel.clearance_ft < 30 and see.gear
	match cause:
		"ARMED": return see.nav.armed
		"L START", "R START":
			var core: float = jet.core[0 if cause[0] == "L" else 1]
			return jet.apu > 5 and core > 2 and core < 66
		"L WET", "R WET":
			return see.throttle > jet.MILITARY + .01 and jet.core[0 if cause[0] == "L" else 1] > 80
		"TRIM": return near
		"SLOW": return see.gear
		"DAMPER": return jet.condition <= .45
		"PUMP": return jet.condition <= .4
		"MARKER":
			var goal := Sight.Page.goal(see)
			return see.gear and goal != Vector2.INF and absf(Sight.Page.way_to(see, goal).y - 4000) < 260
		"GEARBOX", "": return false
	return jet.lit(cause)


func _telltales(power: bool) -> void:
	for column in 2:
		for row in 12:
			var item: Array = CAPTIONS[column][row]
			_light(TELLTALES.position + Vector2(column * 136, row * TELLTALES.size.y / 12), Vector2(136, TELLTALES.size.y / 12),
				item[0], LIT[item[1]], power and (testing or burns(item[2])), item[1] == "R")
	var ready := see.nav.radar
	for row in 3:
		var words: String = ["РЕЖИМ|1", "РЛС|ГОТОВА", ""][row]
		_light(MODES.position + Vector2(0, row * MODES.size.y / 3), Vector2(136, MODES.size.y / 3), words, LIT.G,
			power and (testing or row == 0 and see.gear or row == 1 and ready), false)


func _light(at: Vector2, size_: Vector2, words: String, color: Color, on: bool, urgent: bool) -> void:
	draw_set_transform(at)
	if on and urgent and not testing and fposmod(see.now, .5) > .36:
		on = false
	draw_rect(Rect2(Vector2.ZERO, size_), Color("0c0e0f"))
	draw_rect(Rect2(6, 6, size_.x - 12, size_.y - 12), color if on else Color("4b454a").darkened(.5 if panel.night else 0.0))
	if on:
		draw_rect(Rect2(12, 12, size_.x - 24, size_.y - 24), color.lightened(.18))
	var lines := words.split("|")
	for i in lines.size():
		var px := 24
		while panel.face.get_string_size(lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > size_.x - 20:
			px -= 1
		_text(size_.x * .5, size_.y * .5 + (i - (lines.size() - 1) * .5) * 29, lines[i], px, Color("160806") if on else Color("1b181b"))
