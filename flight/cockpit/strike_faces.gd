extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the F-15E's wide combiner, the six lines of the up-front
## controller, the engine monitor, the fuel counters, the caution lights and the altimeter drums.
const Systems := preload("res://flight/cockpit/strike_systems.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const PANE := Rect2(0, 0, 900, 612)
## The glass slopes so much that symbols on it would look squashed. They stand on an upright
## plane behind its middle, in metres from the pilot's design eye.
const SPOT := Vector3(0, -.0326, -.6722)
const RAKE := 0.0
const LINES := Rect2(0, 616, 600, 43) # The first of six, one below the other.
const LINE_STEP := 56
const ENGINE := Rect2(904, 0, 460, 412)
const WARNINGS := Rect2(904, 416, 256, 604)
const COUNTERS := Rect2(1168, 420, 290, 116)
const HEIGHT := Rect2(1168, 544, 240, 60)
const BARO := Rect2(1168, 612, 170, 58)
const CAPTIONS := ["PROGRAM", "MINIMUM", "CHAFF", "FLARE", "EMER BST\nON", "BST SYS\nMAL", "NUCLEAR", "FUEL\nLOW", "L GEN", "R GEN",
	"ENGINE", "FLT\nCONTR", "HYD", "AV BIT", "DSP FLO\nLO", "OXYGEN", "SPARE", "SPARE", "SPARE", "SPARE"]
const PALE := Color("f1f4ee")
const COPPER := Color("ff7a58") # The lines whose window is red.
const RED_LINES := [1, 2, 3]
const PIXELS := 10.0 # Of the heading scale, for each degree.
const FEW := 5 # Flares or chaff that are left when their light comes on.
const LIMIT := 9.0 # Load that the jet allows, in g.

var testing := false # Every light on.
## Where the symbols of the combiner stand, in pixels from its middle.
var words_end := -186.0 # Right edge of the weapon's block.
var gauge := 212.0 # Scale of the climb or of the range.
var steer := Vector3(196, 150, 18) # Block of the target or the steerpoint: left edge, top and letter height.
var bow := Vector2(40, 176) # Hub and radius of the bank scale.
var quiet := Color("5b6362") # Captions of the caution lights at rest.
var rim := Vector2(330, 190) # Beyond this the steerpoint is off the glass.
var board := WARNINGS # The caution lights.


## As project() of glass_faces.gd, for this glass.
static func through(way: Vector3, eye := Vector3.ZERO) -> Vector2:
	var up := Vector3(0, cos(RAKE), sin(RAKE))
	var normal := Vector3(0, -sin(RAKE), cos(RAKE))
	var fall := way.dot(normal)
	if fall > -.05:
		return Vector2.INF
	var spot := eye + way * ((SPOT - eye).dot(normal) / fall) - SPOT
	return Vector2(spot.x, -spot.dot(up)) * SCALE


func _on_glass(way: Vector3) -> Vector2:
	return through(way, see.eye)


func _draw() -> void:
	ink = Color("b8ebd9") if panel.night else Color("eaeadf")
	draw_set_transform(Vector2.ZERO)
	for i in 6:
		draw_rect(line_of(i), Color("1a0b0c") if i in RED_LINES else Color("0b0c0d"))
	draw_rect(ENGINE, Color("07090a"))
	_drum(HEIGHT, "%05d" % (panel.altitude_ft / 10 * 10), 50)
	_drum(BARO, "2992", 42)
	_fuel()
	_cautions(panel.powered)
	if not panel.powered:
		return
	_combiner()
	_upfront()
	_engines()


static func line_of(i: int) -> Rect2:
	return Rect2(LINES.position + Vector2(0, i * LINE_STEP), LINES.size)


# --- Head-up display -------------------------------------------------------------------

func _combiner() -> void:
	var jet: Systems = see.systems
	draw_set_transform(PANE.get_center())
	var nose := _on_glass(Vector3.FORWARD)
	var path := _on_glass(see.path)
	if path == Vector2.INF:
		path = nose
	path = path.clamp(Vector2(-250, -190), Vector2(250, 200))
	_ladder(Vector2(170, 190))
	_marker(path)
	_pen.flush(self, GREEN, 1, 2.9)
	_pen.path([nose + Vector2(-40, 0), nose + Vector2(-16, 0), nose + Vector2(-8, 12), nose, nose + Vector2(8, 12), nose + Vector2(16, 0), nose + Vector2(40, 0)])
	_headings()
	# Boxed speed and height, each with the letter of its source beside it.
	for item in [[-262.0, 84.0, str(panel.speed_kt), "C"], [190.0, 100.0, str(panel.altitude_ft), "B"]]:
		_pen.box(Rect2(item[0], -138, item[1], 36))
		_symbols(item[0] + item[1] - 9, -120, item[2], 23, 1)
		_symbols(item[0] - 10, -120, item[3], 21, 1)
	_alpha_sign(Vector2(-262, -80))
	_symbols(-186, -80, "%.1f" % jet.units(), 19, 1)
	if panel.clearance_ft < 5000:
		_symbols(288, -80, "R %d" % panel.clearance_ft, 19, 1)
	if see.gear:
		_symbols(-186, -52, "VV %d" % (roundi(panel.climb * 19.685) * 10), 17, 1)
	_symbols(-186, 118, "M %.2f" % jet.mach, 19, 1)
	_symbols(-186, 146, "%.1f %.1fG" % [jet.load, LIMIT], 19, 1)
	_weapon()
	_steering()
	if see.target and see.nav.armed and see.reach > 0:
		_ranges()
	else:
		_climb_scale()
	_pen.flush(self, GREEN, 1, 3)
	_bank()
	_break_away()


# Twenty-six degrees of heading: numbers above the line, the caret and the course below.
func _headings() -> void:
	const Y := -208.0
	const HALF := 130.0
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 2) - 6
	for i in 14:
		var mark := (first + i) * 2
		var x := (mark - hdg) * PIXELS
		if absf(x) > HALF:
			continue
		_pen.line(Vector2(x, Y), Vector2(x, Y - (11 if mark % 10 == 0 else 6)))
		if mark % 10 == 0:
			_symbols(x, Y - 26, "%02d" % (posmod(mark, 360) / 10), 19)
	_pen.line(Vector2(-HALF, Y), Vector2(HALF, Y))
	_pen.path([Vector2(-8, Y + 16), Vector2(0, Y + 5), Vector2(8, Y + 16)])
	if panel.avionics.route.is_empty():
		return
	var line := panel.avionics.route[0] - Vector2(see.position.x, see.position.z)
	var off := rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI))
	var at := clampf(off * PIXELS, -HALF, HALF)
	for x in [-2, 0, 2]:
		_pen.line(Vector2(at + x, Y + 2), Vector2(at + x, Y + 20))
	# Four corners stand around the steerpoint itself.
	var spot := _on_glass((see.frame.transposed() * Vector3(line.x, -see.position.y, line.y)).normalized())
	if spot != Vector2.INF and absf(spot.x) < rim.x and absf(spot.y) < rim.y:
		for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			_pen.path([spot + corner * 24 - Vector2(corner.x * 12, 0), spot + corner * 24, spot + corner * 24 - Vector2(0, corner.y * 12)])


# Vertical speed in tens of feet per minute, as in 1200 up or down.
func _climb_scale() -> void:
	var x := gauge
	const MID := 40.0
	const UNIT := .42
	_pen.line(Vector2(x, MID - 200 * UNIT), Vector2(x, MID + 200 * UNIT))
	for mark in [200, 100, 0, -100, -200]:
		var y: float = MID - mark * UNIT
		_pen.line(Vector2(x, y), Vector2(x + 9, y))
		_symbols(x + 17, y, str(mark), 15, 0)
	var rate := panel.climb * 19.685
	var at := MID - clampf(rate, -215, 215) * UNIT
	_pen.path([Vector2(x - 13, at - 8), Vector2(x - 2, at), Vector2(x - 13, at + 8)])
	if absf(rate) > 215:
		_symbols(x - 18, at, str(roundi(rate)), 15, 1)


# The reach of the radar, with the target and the best and longest shots beside it.
func _ranges() -> void:
	var x := gauge
	const TOP := -30.0
	const FOOT := 128.0
	var reach := see.nav.km * 1000.0
	var place := func(metres: float) -> float: return FOOT - minf(metres / reach, 1) * (FOOT - TOP)
	_symbols(x, TOP - 18, str(see.nav.km), 19)
	_pen.path([Vector2(x + 10, TOP), Vector2(x, TOP), Vector2(x, FOOT), Vector2(x + 10, FOOT)])
	for i in range(1, 4):
		var y := lerpf(FOOT, TOP, i / 4.0)
		_pen.line(Vector2(x, y), Vector2(x + 10, y))
	var longest: float = place.call(see.reach)
	_pen.path([Vector2(x, longest - 9), Vector2(x + 9, longest + 7), Vector2(x - 9, longest + 7)], true)
	_pen.arc(Vector2(x, place.call(see.reach * .62)), 8, 0, TAU, 18)
	var at: float = place.call(see.target.distance)
	_pen.path([Vector2(x - 13, at - 8), Vector2(x - 2, at), Vector2(x - 13, at + 8)])
	_symbols(x - 18, at, str(see.closure(see.target)), 17, 1)


func _weapon() -> void:
	var nav := panel.avionics
	var words := "NAV"
	if see.weapon:
		var left := -1
		for item in see.weapons:
			if item.selected:
				left = item.count
		var codes := {"AIM-120": "A%sC MS", "AIM-9X": "S%sX HS", "AGM-65": "G%sD MV", "GUN": "%s GDS"}
		words = codes.get(see.weapon, see.weapon + " %s") % (str(left) if left >= 0 else ("500" if see.weapon == "GUN" else "4"))
	_symbols(words_end, 90, words, 19, 1)
	if see.weapon and not nav.armed:
		_pen.line(Vector2(words_end - 86, 102), Vector2(words_end + 4, 78))
	if see.weapon == "GUN" and nav.armed:
		_pen.line(Vector2(-13, -160), Vector2(13, -160))
		_pen.line(Vector2(0, -173), Vector2(0, -147))
	var seconds := see.impact()
	if seconds >= 0:
		_symbols(words_end, 174, "TTI %02d" % ceili(seconds), 17, 1)


# Lower right: the target, or where the jet is going.
func _steering() -> void:
	var step := steer.z + 8
	if see.target:
		var height := see.target.place.y * .00328084
		_symbols(steer.x, steer.y, "%d-%d  %s" % [int(height), int(height * 10) % 10, aspect(see)], steer.z, 0)
		_symbols(steer.x, steer.y + step, "R %s" % Look.range_text(see.target.distance), steer.z, 0)
		return
	if see.nav.guidance and not see.nav.route.is_empty():
		var lines := Rose.steering(see, see.nav.route[0])
		_symbols(steer.x, steer.y, "NAV " + see.nav.guidance.get_slice(" ", 0), steer.z, 0)
		_symbols(steer.x, steer.y + step, "N %s" % lines[0].get_slice("/", 1), steer.z, 0)
		_symbols(steer.x, steer.y + 2 * step, lines[1], steer.z, 0)


## How the target shows itself: H head on, T from behind, else tens of degrees off its tail.
static func aspect(view: Picture) -> String:
	var line := view.target.place - view.position
	var off := rad_to_deg(wrapf(view.target.course - atan2(line.x, -line.z), -PI, PI))
	if absf(off) > 165:
		return "H"
	if absf(off) < 15:
		return "T"
	return "%d%s" % [roundi(absf(off) / 10), "R" if off < 0 else "L"]


# Bank scale at the foot of the glass.
func _bank() -> void:
	var hub := Vector2(0, bow.x)
	for at in [-45, -30, -20, -10, 0, 10, 20, 30, 45]:
		var way := Vector2.DOWN.rotated(deg_to_rad(at))
		_pen.line(hub + way * bow.y, hub + way * (bow.y + (14 if at % 15 == 0 else 8)))
	var low := Vector2.DOWN.rotated(clampf(panel.bank, -.82, .82))
	_pen.path([hub + low * (bow.y - 3), hub + low * (bow.y - 16) + low.orthogonal() * 7, hub + low * (bow.y - 16) - low.orthogonal() * 7], true)
	_pen.flush(self, GREEN, 1, 2.6)


# --- Up-front controller ---------------------------------------------------------------

## Six lines of two fields. With a route to fly the first four give steering data.
func upfront() -> Array:
	var nav := panel.avionics
	var rows := []
	if nav.guidance and not nav.route.is_empty():
		var lines := Rose.steering(see, nav.route[0])
		var ground := roundi(see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384)
		rows = [[lines[0], "STR " + nav.guidance.get_slice(" ", 0)], ["ETE " + lines[1], "R %d'" % mini(panel.clearance_ft, 9990)],
			["T %d" % panel.speed_kt, "%02d:%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60, int(see.hour * 3600) % 60]],
			["G %d" % ground, "FL %d" % (panel.altitude_ft / 100)]]
	else:
		rows = [["LAW 250'", "STR 1A"], ["TCN 112X", "A/P OFF"], ["IFF 1200", "AAI/EID"],
			["TF " + ("ON" if panel.clearance_ft < 1500 and not see.gear else "OFF"), "N-F NORM"]]
	return rows + [["*U261000", "U133000*"], [" G", "GV "]]


func _upfront() -> void:
	var rows := upfront()
	for i in rows.size():
		draw_set_transform(line_of(i).position)
		_symbols(10, LINES.size.y * .5, rows[i][0], 27, 0)
		_symbols(LINES.size.x - 10, LINES.size.y * .5, rows[i][1], 27, 1)
		_pen.flush(self, COPPER if i in RED_LINES else PALE, 1, 3.4)


# --- Engine monitor and fuel -----------------------------------------------------------

func _engines() -> void:
	draw_set_transform(ENGINE.position)
	var jet: Systems = see.systems
	var tone := Color("ffe08a") if panel.night else PALE
	_symbols(230, 38, "ENGINE", 23)
	_symbols(82, 38, "L", 23)
	_symbols(378, 38, "R", 23)
	var rows := [["RPM %", jet.core, 1, 92.0, 99.0], ["TEMP C", jet.egt, 10, 144.0, 1075.0], ["FF PPH", jet.supply, 100, 196.0, INF], ["OIL PSI", jet.pressure, 5, 372.0, INF]]
	for row in rows:
		_symbols(230, row[3], row[0], 19)
	_symbols(230, 296, "NOZ POS", 19)
	_pen.flush(self, tone, 1, 2.8)
	for side in 2:
		for row in rows:
			var value: float = row[1][side]
			var bad: bool = value > row[4] or row[0] == "OIL PSI" and jet.lit("LR"[side] + " OIL PRESS")
			_symbols(130 if side == 0 else 426, row[3], str(roundi(value / row[2]) * int(row[2])), 28, 1)
			_pen.flush(self, RED if bad else tone, 1, 3.6)
		# The nozzle is a needle on a short arc.
		var hub := Vector2(72 if side == 0 else 352, 318)
		draw_arc(hub, 60, -PI / 2, 0, 24, Color(tone, .8), 3, true)
		for mark in 3:
			var way := Vector2.UP.rotated(mark * PI / 4)
			_pen.line(hub + way * 60, hub + way * 70)
			_symbols((hub + way * 84).x, (hub + way * 84).y, ["0", "50", "100"][mark], 11)
		var hand := Vector2.UP.rotated(clampf(jet.nozzles[side] / 100, 0, 1) * PI / 2)
		_pen.line(hub, hub + hand * 56)
		_pen.flush(self, tone, 1, 3)


# Three counters: total, and what each engine's own tank holds.
func _fuel() -> void:
	var jet: Systems = see.systems
	var feed := jet.feed()
	var tone := GOLD if panel.powered and jet.lit("BINGO") else PALE
	draw_set_transform(COUNTERS.position)
	draw_rect(Rect2(Vector2.ZERO, COUNTERS.size), Color("0a0b0c"))
	_text(145, 58, "TOTAL LBS", 17, PALE)
	_text(65, 108, "LEFT", 14, PALE)
	_text(225, 108, "RIGHT", 14, PALE)
	_drum(Rect2(COUNTERS.position + Vector2(62, 6), Vector2(166, 40)), "%05d" % (roundi(jet.fuel / 100) * 100), 32, Color("131517"), tone)
	for side in 2:
		_drum(Rect2(COUNTERS.position + Vector2(8 + side * 160, 68), Vector2(114, 32)), "%04d" % (roundi(feed[side] / 10) * 10), 26, Color("131517"), tone)


# --- Caution lights --------------------------------------------------------------------

## True when a caption of the panel is lit.
func alight(caption: String) -> bool:
	if not panel.powered:
		return false
	if testing:
		return true
	match caption:
		"FLARE": return see.flares >= 0 and see.flares < FEW
		"CHAFF": return see.chaff >= 0 and see.chaff < FEW
	return see.systems.lit(caption)


func _cautions(power: bool) -> void:
	draw_set_transform(board.position)
	draw_rect(Rect2(Vector2.ZERO, board.size), Color("0a0c0d"))
	var cell := board.size / Vector2(2, 10)
	for i in CAPTIONS.size():
		var box := Rect2(Vector2(i % 2, i / 2) * cell, cell).grow(-3)
		var on := power and alight(CAPTIONS[i].replace("\n", " "))
		var bright := Color("67ff8c") if i == 0 else Color("ffc13a")
		draw_rect(box, Color(bright, .28) if on else Color("15191a"))
		draw_rect(box, Color("2a2f31"), false, 2)
		var words: PackedStringArray = CAPTIONS[i].split("\n")
		for row in words.size():
			_text(box.get_center().x, box.get_center().y + (row - (words.size() - 1) * .5) * 18, words[row],
				24 if words.size() == 1 else 19, bright if on else quiet)
