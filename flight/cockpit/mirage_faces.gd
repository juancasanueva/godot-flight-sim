extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the Mirage 2000's head-up display (VTH), the green words of the
## armament panel, its counters and fuel tapes, and the captions at the right knee.
const Systems := preload("res://flight/cockpit/mirage_systems.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const SIGHT := Rect2(0, 0, 430, 536)
const PANNES := Rect2(434, 0, 732, 408)
const TAPES := [Rect2(1170, 0, 23, 350), Rect2(1200, 0, 23, 350)]
const PPA := Rect2(1236, 0, 155, 224)
const PCA := [Rect2(434, 412, 895, 79), Rect2(434, 495, 895, 79)]
const TRAIN := Rect2(0, 540, 372, 288)
const PCN := Rect2(434, 578, 708, 156)
const FREQ := Rect2(1146, 578, 264, 160)
const GOUVERNES := Rect2(434, 738, 552, 48)
const RADIO := Rect2(434, 790, 348, 66)
const ILS := Rect2(786, 790, 180, 66)
const TACAN := Rect2(970, 790, 144, 66)
const CONTENTS := Rect2(0, 860, 480, 51)
const HEIGHT := Rect2(484, 860, 240, 67)
const BARO := Rect2(728, 860, 96, 37)
const DISTANCE := Rect2(828, 860, 216, 69)
const RPM := Rect2(1048, 860, 115, 59)
const BURN := Rect2(1167, 860, 192, 77)
const SHEET := Vector2i(1414, 940)
## Middle of the head-up display's glass in metres from the pilot's design eye, and how far its top
## leans toward the pilot: mirage_front.py has the same.
const PLATE := Vector3(0, -.0659, -.537)
const TIP := atan(38.0 / 206.0)
const TOP := -174.0 # Pixels from the middle of the glass up to the figures.
const LIGHT := Color("8dffb0") # Of the symbols,
const DIGITS := Color("3dff5a") # and of the green words on the panel.
const BACK := Color("070a09")
const RED_GLASS := Color("ff4a30")
const AMBER_GLASS := Color("ffb52e")
const BLUE_GLASS := Color("4fb4ff")
## Columns of the captions; the last one stands half a row lower.
const CAPTIONS := [
	["BATT", "HUILE", "B.P", "HYD.1", "P.CAB", "ANEMO", "PA", "∝"],
	["TR", "T7", "BP.G", "HYD.2", "TEMP", "CC", "MAN", "GAIN"],
	["ALT.1", "CALC", "BP.D", "HYD.S", "REG.O2", "DSV", "DOM", "RPM"],
	["ALT.2", "SOURIS", "TRANSF", "EP", "5mn.O2", "CONDIT", "BECS", "DECOL"],
	["PELLE", "NIVEAU", "BINGO", "O2HA", "CONF", "U.S.EL", "PARK."]]
const MODES := ["TOP", "POL", "APP", "RD", "OBL"] # Keys S1 to S5 of the armament panel.
## Words of its keys P1 to P4: cannons, Magic, MICA, and the first letters of what falls on the ground.
const STORES := {"GUN": "CAN", "AIM9X": "MAG", "AIM120": "MIC"}

var testing := false # Every light on.


func _on_glass(way: Vector3) -> Vector2:
	var up := Vector3(0, cos(TIP), sin(TIP))
	var normal := Vector3(0, -sin(TIP), cos(TIP))
	var fall := way.dot(normal)
	if fall > -.05:
		return Vector2.INF
	var spot := see.eye + way * ((PLATE - see.eye).dot(normal) / fall) - PLATE
	return Vector2(spot.x, -spot.dot(up)) * SCALE


## The mode whose key is lit: the approach with the wheels down, the route while there is one.
func mode() -> String:
	if see.gear and not (see.systems as Systems).carried:
		return "APP"
	return "POL" if see.nav.route.is_empty() else "RD"


static func word(item: Dictionary) -> String:
	return STORES.get(item.code, item.code.left(3))


## What the jet still carries, a word for each key; an empty one for what is gone.
func stores() -> Array:
	return see.weapons.map(func(item: Dictionary) -> String: return word(item) if item.carried and item.count != 0 else "")


## The weapon the pilot has chosen.
func chosen() -> String:
	for item in see.weapons:
		if item.selected and item.carried:
			return word(item)
	return ""


## Missiles or bombs left of it, two digits: dashes when they never run out.
func left() -> String:
	for item in see.weapons:
		if item.selected and item.carried and item.code != "GUN":
			return "%02d" % mini(item.count, 99) if item.count >= 0 else "--"
	return "00"


## The nearest runway stands in for the TACAN station.
func station() -> Vector2:
	return Rose.nearest(see)


func _draw() -> void:
	ink = Color("e6e8df")
	draw_set_transform(Vector2.ZERO)
	for face: Rect2 in TAPES + PCA + [PANNES, PPA, TRAIN, PCN, FREQ, GOUVERNES, RADIO, ILS, TACAN, BURN]:
		draw_rect(face, BACK)
	var power := panel.powered
	_counters(power)
	_captions(power)
	_configuration(power)
	_surfaces(power)
	if power:
		_fuel()
		_words()
		_combiner()


# --- Head-up display -------------------------------------------------------------------

func _combiner() -> void:
	var jet: Systems = see.systems
	draw_set_transform(SIGHT.get_center())
	var path := _on_glass(see.path)
	if path == Vector2.INF:
		path = _on_glass(Vector3.FORWARD)
	path = path.clamp(Vector2(-120, TOP + 62), Vector2(120, 150))
	_bars()
	# Where the jet is going, between two arrows that rise above it as the jet gains speed.
	_pen.arc(path, 9, 0, TAU, 24)
	for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT]:
		_pen.line(path + way * 9, path + way * 22)
	_pen.line(path + Vector2(0, -9), path + Vector2(0, 2))
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var gain := -clampf(rad_to_deg(asin(clampf(jet.pace / 9.81, -.9, .9))) * 23, -70, 70)
	for s in [-1, 1]:
		var tip_: Vector2 = path + tilt * s * 62 + tilt.orthogonal() * -gain
		_pen.path([tip_ + tilt.rotated(.55) * s * 12, tip_, tip_ + tilt.rotated(-.55) * s * 12])
	if see.gear and not jet.carried:
		# On speed the marker stands between both brackets.
		var off := clampf((jet.alpha - (jet.on_speed.x + jet.on_speed.y) * .5) * 11, -60, 60)
		for s in [-1, 1]:
			_pen.path([path + Vector2(s * 32, off - 20), path + Vector2(s * 41, off - 20), path + Vector2(s * 41, off + 20), path + Vector2(s * 32, off + 20)])
	_pen.flush(self, LIGHT, 1, 2.7)
	_tape_of_headings()
	# Everything stands between the arms that hold the glass.
	_symbols(-148, TOP + 4, str(panel.speed_kt), 16, 0)
	_symbols(-140, TOP + 26, "%.2f" % jet.mach, 12, 0)
	var high := maxi(0, panel.altitude_ft)
	_symbols(122, TOP + 4, str(high / 100), 16, 1)
	_symbols(126, TOP + 6, "%02d" % (high % 100 / 10 * 10), 12, 0)
	if panel.clearance_ft < 5000:
		_symbols(146, TOP + 28, "H %d" % maxi(0, panel.clearance_ft), 12, 1)
	_symbols(-148, 104, "%.1fG" % jet.load, 13, 0)
	_alpha_sign(Vector2(-140, 126))
	_symbols(-126, 126, "%d" % roundi(jet.alpha), 13, 0)
	if chosen():
		_symbols(-148, 148, chosen() if chosen() == "CAN" or left() == "--" else "%s %s" % [chosen(), left()], 13, 0)
		if see.target:
			_symbols(146, 148, "%.1fN" % (see.target.distance / 1852), 13, 1)
	if not see.nav.route.is_empty():
		var away := Vector2(see.position.x, see.position.z).distance_to(see.nav.route[0]) / 1852
		_symbols(146, 104, see.nav.guidance.get_slice(" ", 0), 13, 1)
		_symbols(146, 126, "%.1fN" % away, 13, 1)
	_pen.flush(self, LIGHT, 1, 2.5)
	if panel.sink_warning: # The great arrow that says: pull.
		for s in [-1, 1]:
			_pen.line(Vector2(0, -96), Vector2(s * 60, -36))
			_pen.path([Vector2(s * 24, -72), Vector2(s * 24, 40)])
		_pen.flush(self, LIGHT, 1, 5)


# Three numbers over the nose; the double arrow keeps to the course that leads to the next point.
func _tape_of_headings() -> void:
	const DEGREE_ := 4.7
	var here := rad_to_deg(see.heading)
	var first := roundi(here / 5)
	for i in range(first - 3, first + 4):
		var x := (i * 5 - here) * DEGREE_
		if absf(x) > 76:
			continue
		if i % 2 == 0:
			_pen.line(Vector2(x, TOP + 6), Vector2(x, TOP + 17))
			_symbols(x, TOP - 8, "%02d" % posmod(i / 2, 36), 13)
		else:
			_pen.line(Vector2(x - 1, TOP + 16), Vector2(x + 1, TOP + 16))
	var goal := 0.0
	if not see.nav.route.is_empty():
		var line := see.nav.route[0] - Vector2(see.position.x, see.position.z)
		goal = clampf(rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI)) * DEGREE_, -76, 76)
	for s in [-1, 1]:
		_pen.path([Vector2(goal + s * 4 - 4, TOP + 34), Vector2(goal + s * 4, TOP + 23), Vector2(goal + s * 4 + 4, TOP + 34)], true)


# Bars every five degrees at their true angles; those below the horizon are dashed. The horizon runs
# from one side of the glass to the other.
func _bars() -> void:
	var course := see.heading + atan2(see.path.x, -see.path.z)
	var level := Vector3(sin(course), 0, -cos(course))
	var home := see.frame.transposed()
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var down := -tilt.orthogonal()
	var nearest := roundi(rad_to_deg(asin(clampf((see.frame * see.path).y, -1, 1))) / 5)
	for i in range(maxi(-17, nearest - 4), mini(17, nearest + 4) + 1):
		var angle := deg_to_rad(i * 5)
		var at := _on_glass(home * (level * cos(angle) + Vector3.UP * sin(angle)))
		if at == Vector2.INF or at.y > 236 or at.y < TOP + 44 or absf(at.x) > 130:
			continue
		for s in [-1, 1]:
			if i == 0:
				_pen.line(at + tilt * s * 22, at + tilt * s * 164)
				continue
			if i > 0:
				_pen.line(at + tilt * s * 29, at + tilt * s * 82)
			else:
				for dash in 3:
					_pen.line(at + tilt * s * (29 + dash * 20), at + tilt * s * (42 + dash * 20))
			_pen.line(at + tilt * s * 82, at + tilt * s * 82 + down * signi(i) * 9)
			if i % 2 == 0:
				var spot: Vector2 = at + tilt * s * 98
				_symbols(spot.x, spot.y, "%d" % absi(i * 5), 13)
	_pen.flush(self, LIGHT, 1, 2.2)


# --- Counters and tapes ----------------------------------------------------------------

func _counters(power: bool) -> void:
	var jet: Systems = see.systems
	var high := clampi(panel.altitude_ft, 0, 99999)
	_drum(HEIGHT, "%03d00" % (high / 100), 52)
	_drum(BARO, "1013", 28)
	var kilos := roundi(jet.fuel / 10) * 10
	for i in 2: # What the gauges say, and what the flow meter has left of the start.
		_drum(Rect2(CONTENTS.position + Vector2(i * 250, 0), Vector2(230, 51)), "%04d" % kilos, 38)
	_drum(RPM, "%03d" % clampi(roundi(jet.rpm), 0, 110), 42)
	var home := station()
	var away := Vector2(see.position.x, see.position.z).distance_to(home) / 185.2 if home != Vector2.INF and power else 0.0
	_drum(DISTANCE, "%04d" % mini(9999, roundi(away)), 50) # Tenths of a mile on the last drum.


# White columns in both tubes, 48 pixels for each hundred kilograms.
func _fuel() -> void:
	draw_set_transform(Vector2.ZERO)
	var tall := (see.systems as Systems).side() * .48
	for tube: Rect2 in TAPES:
		draw_rect(Rect2(tube.position.x + 3, tube.position.y + 343 - tall, tube.size.x - 6, tall + 7), Color("e4e9dc"))


# --- Green words -----------------------------------------------------------------------

func _words() -> void:
	draw_set_transform(PCA[0].position)
	var wide: float = PCA[0].size.x / 5
	for i in 5:
		_pen.text(Vector2((i + .5) * wide, 60), MODES[i], 42, .5)
	_pen.flush(self, DIGITS, 1, 5.4)
	draw_set_transform(PCA[1].position)
	var words := ["888", "888", "888", "888", "888"] if testing else stores()
	for i in words.size():
		_pen.text(Vector2((i + .5) * wide, 60), words[i], 42, .5)
	_pen.flush(self, DIGITS, 1, 5.4)
	draw_set_transform(FREQ.position)
	_pen.text(Vector2(132, 66), "129.00", 40, .5)
	_pen.text(Vector2(132, 134), "251.00", 40, .5)
	_pen.flush(self, DIGITS, 1, 5.4)
	draw_set_transform(BURN.position)
	_pen.text(Vector2(96, 62), "888" if testing else "%03d" % clampi(roundi(see.systems.flow / 60), 0, 999), 46, .5)
	_pen.flush(self, DIGITS, 1, 5.6)
	draw_set_transform(PPA.position)
	for row in [[92, left()], [192, "00"]]: # How many are left, and the interval between two bombs.
		_pen.text(Vector2(78, row[0]), "88" if testing else row[1], 62, .5)
	_pen.flush(self, DIGITS, 1, 8)
	draw_set_transform(RADIO.position)
	_pen.text(Vector2(174, 48), "FF P 001", 34, .5)
	_pen.flush(self, DIGITS, 1, 4.6)
	for item in [[ILS, "109.30"], [TACAN, "29 X"]]:
		draw_set_transform(item[0].position)
		_pen.text(Vector2(item[0].size.x * .5, 47), item[1], 30, .5)
		_pen.flush(self, Color("9fb6ff"), 1, 4.4)
	# The navigation unit: where the jet is, in kilometres from the middle of the chart, and the point it flies to.
	draw_set_transform(PCN.position)
	var goals := see.nav.route.size()
	_pen.text(Vector2(28, 66), "%s %05.1f" % ["N" if see.position.z < 0 else "S", absf(see.position.z) * .001], 40)
	_pen.text(Vector2(680, 66), "%s %05.1f" % ["E" if see.position.x >= 0 else "O", absf(see.position.x) * .001], 40, 1)
	_pen.text(Vector2(28, 134), see.nav.guidance.get_slice(" ", 0) if see.nav.guidance else "00", 40)
	_pen.text(Vector2(354, 134), "%02d" % goals, 40, .5)
	_pen.flush(self, DIGITS, 1, 5)


# --- Lights ----------------------------------------------------------------------------

## True when a caption at the right knee is lit.
func alight(caption: String) -> bool:
	if not panel.powered:
		return false
	var jet: Systems = see.systems
	return testing or jet.lit(caption) or (caption == "CONF" and jet.wheels > 0 and jet.wheels < 1)


func _captions(power: bool) -> void:
	draw_set_transform(PANNES.position)
	var wide := PANNES.size.x / 5
	var tall := PANNES.size.y / 8
	for column in 5:
		for row in CAPTIONS[column].size():
			var words: String = CAPTIONS[column][row]
			var box := Rect2(column * wide, (row + (.5 if column == 4 else 0.0)) * tall, wide, tall).grow_individual(-7, -5, -7, -5)
			var tone := RED_GLASS if words in Systems.GRAVE else AMBER_GLASS
			_key(box, words, tone, power and alight(words), 25)


# A lamp with a word: dark on its own glow, or barely to be seen on dead glass.
func _key(box: Rect2, words: String, tone: Color, on: bool, px: int) -> void:
	draw_rect(box, tone if on else Color("15130f"))
	if on:
		draw_rect(box.grow(-4), tone.lightened(.25))
	var shade := Color("1a0d04") if on else tone.darkened(.62)
	if words != "∝":
		_text(box.get_center().x, box.get_center().y, words, px, shade)
		return
	for i in ALPHA_SIGN.size() - 1:
		_line(box.get_center() + ALPHA_SIGN[i] * 1.7, box.get_center() + ALPHA_SIGN[i + 1] * 1.7, shade, 4)


# The wheels as three green bars under the jet, the red lamp while they move, and what else is out.
func _configuration(power: bool) -> void:
	draw_set_transform(TRAIN.position)
	var jet: Systems = see.systems
	var moving := jet.wheels > 0 and jet.wheels < 1
	var slow := see.throttle < .2 and see.braking and panel.speed_kt > 175
	for i in 2:
		_key(Rect2(118 + i * 72, 12, 64, 42), "A.F", AMBER_GLASS, power and (testing or slow), 24)
	_key(Rect2(14, 62, 92, 46), "DIRAV", BLUE_GLASS, power and (testing or (jet.carried and not jet.braked and jet.rpm > jet.GENERATOR)), 24)
	_key(Rect2(14, 120, 92, 46), "CROSSE", AMBER_GLASS, power and testing, 21)
	_key(Rect2(266, 62, 92, 46), "FREIN", AMBER_GLASS, power and (testing or jet.braked), 24)
	_key(Rect2(266, 120, 92, 46), "SPAD", AMBER_GLASS, power and testing, 24)
	_key(Rect2(152, 66, 68, 34), "", RED_GLASS, power and (testing or moving), 20)
	draw_circle(Vector2(186, 146), 24, Color("1d2022"), true, -1, true)
	var down := power and (testing or jet.wheels >= 1)
	for x: int in [96, 186, 276]:
		var box := Rect2(x - 17, 186, 34, 84)
		draw_rect(box, Color("37e06a") if down else Color("0f1a13"))
		if down:
			draw_rect(box.grow(-6), Color("9dffb8"))


# Marks of the elevons and the rudder that slide along their strip with the stick.
func _surfaces(power: bool) -> void:
	draw_set_transform(GOUVERNES.position)
	draw_line(Vector2(0, 24), Vector2(552, 24), Color("565b58"), 2)
	var jet: Systems = see.systems
	var hands := jet.stick if power else Vector2.ZERO
	for item in [[92, -hands.y + hands.x], [276, hands.x * .4], [460, -hands.y - hands.x]]:
		var at := Vector2(item[0] + clampf(item[1], -1, 1) * 60, 24)
		draw_colored_polygon([at + Vector2(-11, -17), at + Vector2(11, -17), at + Vector2(0, 17)], ink)
