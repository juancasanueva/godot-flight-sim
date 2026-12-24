extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the F-4E's gunsight, its fuel gauge, counters, flags and the
## warning lights at the right knee.
const Systems := preload("res://flight/cockpit/kurnass_systems.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const SIGHT := Rect2(0, 0, 462, 388)
const FUEL := Rect2(466, 0, 336, 336)
const CAUTIONS := Rect2(850, 0, 540, 630)
const GEAR := Rect2(0, 392, 430, 130)
const SURFACES := Rect2(0, 526, 260, 120)
const TURN := Rect2(0, 650, 274, 98)
const HEIGHT := Rect2(466, 340, 200, 100)
const TAS := Rect2(466, 444, 200, 64)
const MILS := Rect2(466, 512, 164, 70)
const ROUNDS := Rect2(466, 586, 150, 60)
const BARO := Rect2(670, 340, 120, 50)
const MILES := Rect2(670, 394, 174, 68)
const COURSE := Rect2(670, 466, 134, 68)
const RELEASE := Rect2(0, 752, 324, 180)
const UHF := Rect2(330, 752, 448, 70)
const TACAN := Rect2(330, 826, 280, 91)
const NAV := Rect2(614, 826, 210, 70)
const REACH := Rect2(850, 680, 490, 67)
const SHEET := Vector2i(1392, 936)
## Where the glass of the gunsight stands and how far its top leans toward the pilot.
const PLATE := Vector3(0, -.0306, -.6362)
const TIP := atan(83.2 / 126.7)
const MIL := .64 * SCALE * .001 # Pixels on the glass.
const GLOW := Color("ff5a26") # Of the sight.
const GUN_REACH := 1500.0 # Metres at the end of the range bar.
const BOMB_ANGLE := 35 # Mils below the nose for a weapon against the ground.

## The lights at the right knee: rows of each column from the top, "" for no light and "-" for a
## spare one.
const CAPTIONS := [
	["-", "-", "ALT ENCODER OUT", "IFF", "CANOPY UNLOCKED", "AUTOPILOT PITCH TRIM", "LEFT EXT FUEL", "FUEL LEVEL LOW",
		"L ANTI ICE ON", "L AUX AIR DOOR", "WINDSHIELD TEMP HIGH", "SLATS IN", "INERTIAL NAV SYS OUT", "OXYGEN LOW"],
	["-", "-", "-", "DC BUS", "HOOK DOWN", "AUTOPILOT DISENGAGE", "CTR EXT FUEL", "CHK FUEL FILTERS",
		"R ANTI ICE ON", "R AUX AIR DOOR", "DUCT TEMP HIGH", "PITCH AUG OFF", "TANK 7 FULL", ""],
	["", "", "", "-", "-", "-", "RIGHT EXT FUEL", "RADAR ON COOL OFF",
		"STATIC CORR OFF", "SPEEDBRAKE OUT", "CHECK HYD GAUGES", "CABIN TURB OVERSPEED", "", ""],
	["", "", "", "", "", "", "-", "FIRE SYS", "-", "-", "-", "-", "", ""]]
const ALARMING := ["IFF", "CANOPY UNLOCKED", "HOOK DOWN", "FUEL LEVEL LOW"]
const CALM := ["LEFT EXT FUEL", "CTR EXT FUEL", "RIGHT EXT FUEL", "TANK 7 FULL"]
const LED := Color("ff3d2e")
const PAPER := Color("dcdcd2")
const BACK := Color("0a0c0d")
const RANGES := [5, 10, 20, 40]

var testing := false # Every light on.
var lead := Vector3.FORWARD # Where the sight puts its dot, in the aircraft frame.


## Position of the sight's knob: OFF, CAGE, A/G or A/A.
static func mode(now: Picture) -> String:
	if not now.panel.powered:
		return "OFF"
	if not now.nav.armed or now.weapon == "":
		return "CAGE"
	return "A/G" if now.weapon.begins_with("AGM") else "A/A"


## Angle of the dot below the nose, in mils.
static func depression(now: Picture) -> int:
	return BOMB_ANGLE if mode(now) == "A/G" else 0


func _on_glass(way: Vector3) -> Vector2:
	var up := Vector3(0, cos(TIP), sin(TIP))
	var normal := Vector3(0, -sin(TIP), cos(TIP))
	var fall := way.dot(normal)
	if fall > -.05:
		return Vector2.INF
	var spot := see.eye + way * ((PLATE - see.eye).dot(normal) / fall) - PLATE
	return Vector2(spot.x, -spot.dot(up)) * SCALE


func _draw() -> void:
	ink = Color("b8ebd9") if panel.night else Color("dfe0d6")
	draw_set_transform(Vector2.ZERO)
	for face: Rect2 in [FUEL, CAUTIONS, GEAR, SURFACES, TURN, TAS, MILS, ROUNDS, RELEASE, UHF, TACAN, NAV, REACH]:
		draw_rect(face, BACK)
	var power := panel.powered
	_counters()
	_fuel(power)
	_configuration(power)
	_turning()
	_cautions(power)
	_scales(power)
	if power:
		_sets()
		_reticle()


# --- Gunsight --------------------------------------------------------------------------------

func _reticle() -> void:
	draw_set_transform(SIGHT.get_center())
	var at := _on_glass(lead)
	if at == Vector2.INF:
		return
	var room := SIGHT.size * .5 - Vector2(60, 52)
	at = at.clamp(-room, room)
	_pen.line(at + Vector2(-1.4, 0), at + Vector2(1.4, 0))
	_pen.line(at + Vector2(0, -1.4), at + Vector2(0, 1.4))
	_pen.flush(self, GLOW, 1, 4.4)
	# A ring of eight pieces, and the whole one whose tabs show how the jet is banked.
	for i in 8:
		_pen.arc(at, 25 * MIL, (i + .16) * TAU / 8, (i + .84) * TAU / 8, 6)
	_pen.arc(at, 45 * MIL, 0, TAU, 72)
	for turn in [-PI / 2, PI / 2, PI]:
		var way := Vector2.UP.rotated(panel.bank + turn)
		_pen.line(at + way * 45 * MIL, at + way * 53 * MIL)
	_pen.flush(self, GLOW, 1, 2.5)
	if not see.target or not see.nav.armed:
		return
	# The range bar shortens toward the top as the target comes nearer.
	var most := GUN_REACH if see.weapon == "GUN" else maxf(see.reach, GUN_REACH)
	var share := clampf(see.target.distance / most, 0, 1) * TAU * .82
	_pen.arc(at, 40.5 * MIL, -PI / 2, -PI / 2 + share, maxi(3, roundi(share * 10)))
	var end := Vector2.UP.rotated(share)
	_pen.line(at + end * 35 * MIL, at + end * 45 * MIL)
	_pen.flush(self, GLOW, 1, 4.6)


# --- Gauges and counters ---------------------------------------------------------------------

func _counters() -> void:
	var high := clampi(panel.altitude_ft, 0, 99999)
	_drum(HEIGHT, "%02d%d" % [high / 1000, high / 100 % 10], 74)
	_drum(BARO, "2992", 36)
	_drum(TAS, "%04d" % clampi(roundi(see.speed * 1.94384), 0, 1999), 50)
	_drum(MILS, "%03d" % depression(see), 54)
	var rounds: int = see.weapons[0].count if not see.weapons.is_empty() else 0
	_drum(ROUNDS, "%03d" % clampi(rounds, 0, 999), 48)
	var home := station()
	var line := Vector2.ZERO if home == Vector2.INF else home - Vector2(see.position.x, see.position.z)
	_drum(MILES, "%04d" % mini(9999, roundi(line.length() / 1852)), 50)
	_drum(COURSE, "%03d" % Look.degrees(atan2(line.x, -line.y)), 50)


## The nearest runway stands in for the TACAN station.
func station() -> Vector2:
	return Rose.nearest(see)


# The pounds in the fuselage as a pale band along the scale, all of them on the drums.
func _fuel(power: bool) -> void:
	var jet: Systems = see.systems
	draw_set_transform(FUEL.get_center())
	draw_circle(Vector2.ZERO, 167, Color("101214"))
	var turn := func(pounds: float) -> float: return -PI / 2 + clampf(pounds / 10000, 0, 1) * PI
	if power:
		draw_arc(Vector2.ZERO, 128, -PI, turn.call(jet.body()) - PI / 2, 40, Color("8f98a0"), 20, true)
	for i in 51:
		var way := Vector2.UP.rotated(turn.call(i * 200))
		_line(way * 156, way * (138 if i % 5 == 0 else 145), ink, 3.4 if i % 5 == 0 else 2)
		if i % 10 == 0:
			_text(way.x * 100, way.y * 100, str(i / 5), 27, ink)
	_text(0, -58, "LBS X 1000", 17, ink)
	_text(0, -34, "FUEL", 25, ink)
	_text(0, -12, "LBS X 10", 17, ink)
	_text(0, 88, "LBS TOTAL", 21, ink)
	_text(0, 112, "INTERNAL", 21, ink)
	var tens := roundi(jet.fuel / 10)
	_drum(Rect2(FUEL.get_center() + Vector2(-74, 12), Vector2(148, 48)), "%04d" % tens, 40)


# Three wheels at the top of the left knee, slats and flaps below them.
func _configuration(power: bool) -> void:
	var jet: Systems = see.systems
	draw_set_transform(GEAR.get_center())
	for x: int in [-145, 0, 145]:
		_flag(Vector2(x, 0), jet.wheels, "UP", "", power)
	draw_set_transform(SURFACES.get_center())
	_flag(Vector2(-67, 0), jet.slats, "IN", "OUT", power)
	_flag(Vector2(68, 0), jet.flaps / jet.FLAPS, "UP", "DN", power)


# A little drum: a word at each end, a wheel when the second one has none, stripes between them.
func _flag(at: Vector2, travel: float, first: String, last: String, power: bool) -> void:
	draw_circle(at, 58, Color("141618"))
	if not power or (travel > 0 and travel < 1):
		for i in range(-3, 4):
			var x := at.x + i * 24
			draw_colored_polygon([Vector2(x - 18, at.y + 40), Vector2(x - 6, at.y + 40), Vector2(x + 18, at.y - 40), Vector2(x + 6, at.y - 40)], Color("c8b13a") if i % 2 else PAPER)
	elif travel <= 0:
		_text(at.x, at.y, first, 40, PAPER)
	elif last:
		_text(at.x, at.y, last, 34, PAPER)
	else:
		draw_circle(at + Vector2(0, 12), 24, PAPER)
		draw_circle(at + Vector2(0, 12), 10, Color("141618"))
		_line(at + Vector2(0, -44), at, PAPER, 9)


# The rate of turn above, and the ball that rolls with the sideways load.
func _turning() -> void:
	draw_set_transform(TURN.position)
	draw_rect(Rect2(20, 58, 234, 32), Color("9a9670"))
	var roll := clampf(-see.slip * 160, -96, 96)
	draw_circle(Vector2(137 + roll, 74), 14, Color("0c0d0e"), true, -1, true)
	for x in [118, 156]:
		_line(Vector2(x, 58), Vector2(x, 90), Color("0c0d0e"), 3)
	for i in [-1, 0, 1]:
		draw_rect(Rect2(137 + i * 74 - (20 if i else 10), 30, 40 if i else 20, 18), PAPER)
	var rate := rad_to_deg(9.81 * tan(clampf(panel.bank, -1.3, 1.3)) / maxf(see.speed, 60))
	draw_rect(Rect2(137 + clampf(rate / 3, -1.4, 1.4) * 74 - 9, 6, 18, 24), PAPER)


# --- Lights ----------------------------------------------------------------------------------

## True when a light of the panel at the right knee is lit.
func alight(caption: String) -> bool:
	if not panel.powered or caption.length() < 2:
		return false
	if testing:
		return true
	var jet: Systems = see.systems
	match caption:
		"HOOK DOWN": return jet.hook
		"CANOPY UNLOCKED": return jet.parked and jet.core[1] < 40
		"SPEEDBRAKE OUT": return jet.brake
	return jet.lit(caption)


func _cautions(power: bool) -> void:
	draw_set_transform(CAUTIONS.position)
	var cell := CAUTIONS.size / Vector2(4, 14)
	for column in 4:
		for row in 14:
			var words: String = CAPTIONS[column][row]
			if words.is_empty():
				continue
			var box := Rect2(Vector2(column, row) * cell, cell).grow(-3)
			var tone := Color("ff5a42") if words in ALARMING else (Color("5df07a") if words in CALM else Color("ffb736"))
			if words == "-":
				words = "SPARE"
			var on := power and (alight(words) or (testing and words == "SPARE"))
			draw_rect(box, tone.darkened(.72) if on else Color("0f1112"))
			var shade := tone if on else tone.darkened(.72)
			var lines := _halves(words)
			for i in lines.size():
				_text(box.get_center().x, box.get_center().y + (i - (lines.size() - 1) * .5) * 17, lines[i], 16, shade)


# A caption in one or two lines of about the same length.
static func _halves(words: String) -> PackedStringArray:
	var parts := words.split(" ")
	if words.length() < 9 or parts.size() < 2:
		return [words]
	var best := 1
	for i in range(1, parts.size()):
		var uneven := absi(" ".join(parts.slice(0, i)).length() * 2 - words.length())
		if uneven < absi(" ".join(parts.slice(0, best)).length() * 2 - words.length()):
			best = i
	return [" ".join(parts.slice(0, best)), " ".join(parts.slice(best))]


# The range of the radar lights up beside the scope.
func _scales(power: bool) -> void:
	draw_set_transform(REACH.position)
	var wide := REACH.size.x / RANGES.size()
	for i in RANGES.size():
		var on: bool = power and (testing or (see.nav.radar and see.nav.km == RANGES[i]))
		_text((i + .5) * wide, REACH.size.y * .5, str(RANGES[i]), 52, Color("5dff7a") if on else Color("1b241d"))


# Range of the release over the clock, and what the radios are tuned to.
func _sets() -> void:
	draw_set_transform(RELEASE.position)
	var feet := 700
	if see.target and mode(see) == "A/G":
		feet = clampi(roundi(see.target.distance / 30.48), 0, 999)
	_pen.text(Vector2(162, 134), "888" if testing else "%03d" % feet, 92, .5)
	_pen.flush(self, LED, 1, 9)
	for item in [[UHF, "251.000"], [TACAN, "029 X"], [NAV, "109.5"]]:
		draw_set_transform(item[0].position)
		_text(item[0].size.x * .5, item[0].size.y * .5, item[1], roundi(item[0].size.y * .78), ink)
