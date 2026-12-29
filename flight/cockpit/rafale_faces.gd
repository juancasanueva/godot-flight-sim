extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the Rafale's head-up display and its small windows: the touch panel, the
## automatic pilot, the standby horizon, the engines and the radio.
const RafaleSystems := preload("res://flight/cockpit/rafale_systems.gd")
const Signs := preload("res://flight/cockpit/rafale_pages/signs.gd")
const Wings := preload("res://flight/cockpit/rafale_pages/stores.gd")
const SHEET := Vector2i(2048, 876)
const ARCH := Rect2(0, 0, 784, 612)
## The windows have seven pixels a millimetre, the radio eight.
const TOUCH := Rect2(788, 0, 497, 434)
const PILOT := Rect2(1289, 0, 469, 427)
const STANDBY := Rect2(788, 438, 497, 434)
const ENGINE := Rect2(1289, 438, 490, 420)
const RADIO := Rect2(1762, 0, 272, 80)
## The glass leans toward the pilot at its top and passes 543 mm ahead of the design eye, at its height.
## The middle of its picture lies lower.
const TIP := PI / 15
const LOW := .0345
const PLATE := Vector3(0, -LOW * cos(TIP), -.543 - LOW * sin(TIP))
## Its six corners in that plane, millimetres to the right of the eye and down; rafale_front.py has the same.
const CORNERS := [Vector2(-80, -83), Vector2(80, -83), Vector2(151, -15), Vector2(148, 42), Vector2(112, 152), Vector2(-112, 152), Vector2(-148, 42), Vector2(-151, -15)]
const MARGIN := 5.0 # Millimetres that stay clear along the edges.
const DEGREE_ := 24.3 # Pixels for each degree near the nose.
const TAPE := 11.0 # The same on the heading scale.
const RING := Vector2(184, -174) # The dots around the height,
const RADIUS := 47.0
const LIT := Color("28d83c")
const BLACK_ := Color("04060a")
const WORDS_ := Color("eaf2e6")
const YELLOW := Color("f2e23a")
const DAY := Color("3fb6dc")
const DIRT := Color("d9a758")
const RED_ := Color("ff4430")
## The touch panel: two sets of nine keys.
const KEYS := [["UPD", "COM", "IFF", "A/A", "A/S", "EMC", "APP", "FPL", ">2"], ["HSI", "STO", "ENG", "FUEL", "HYDR", "SNSR", "MISC", "WDNS", ">1"]]
const ROWS := 345.0 # Height of the keys; the clock stands below them.
const AIR := ["GUN", "AIM9X", "AIM120"] # All other weapons are for the ground.

var lead := Vector3.FORWARD # Where the bullets go, in the aircraft frame.
var second := false # The touch panel shows its other keys.
var page := "" # What the right display shows, as the touch panel calls it.
static var _pane := _inner()


## The part of the glass that takes symbols, in pixels from the middle of ARCH.
static func _inner() -> PackedVector2Array:
	var skin := PackedVector2Array()
	for corner: Vector2 in CORNERS:
		skin.append((corner - Vector2(0, LOW * 1000)) * SCALE * .001)
	return Geometry2D.offset_polygon(skin, -MARGIN * SCALE * .001)[0]


static func on_pane(at: Vector2) -> bool:
	return Geometry2D.is_point_in_polygon(at, _pane)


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


## What the jet does: A/A or A/S with a weapon in the hand, APP on the way to land, or NAV.
static func mode(now: Picture) -> String:
	if now.nav.armed:
		for item in now.weapons:
			if item.selected:
				return "A/A" if item.code in AIR else "A/S"
	return "APP" if now.gear and not (now.systems as RafaleSystems).carried else "NAV"


func _draw() -> void:
	draw_set_transform(Vector2.ZERO)
	for face: Rect2 in [TOUCH, PILOT, STANDBY, ENGINE, RADIO]:
		draw_rect(face, BLACK_)
	if not panel.powered:
		return
	_combiner()
	_touch()
	_pilot()
	_standby()
	_engines()
	_radio()


# --- Head-up display -------------------------------------------------------------------------------

# A line that ends with the glass.
func _clipped(from: Vector2, to: Vector2) -> void:
	for run in Geometry2D.intersect_polyline_with_polygon(PackedVector2Array([from, to]), _pane):
		_pen.path(run)


func _combiner() -> void:
	var jet: RafaleSystems = see.systems
	draw_set_transform(ARCH.get_center())
	var nose := _on_glass(Vector3.FORWARD)
	var path := _on_glass(see.path)
	if path == Vector2.INF:
		path = nose
	path = path.clamp(Vector2(-200, -140), Vector2(200, 230))
	_horizon()
	_rungs()
	_pen.flush(self, GREEN, 1, 2.7)
	_marker_(path)
	_energy(path, jet)
	if see.gear and not jet.carried:
		_approach(nose, path, jet)
	else:
		_pen.line(nose + Vector2(-9, 0), nose + Vector2(9, 0))
		_pen.line(nose + Vector2(0, -9), nose + Vector2(0, 9))
	_pen.flush(self, GREEN, 1, 2.9)
	_headings()
	_speeds(jet)
	_height()
	_steering()
	_pen.flush(self, GREEN, 1, 2.8)
	_weapon()
	_target()
	_pen.flush(self, GREEN, 1, 2.9)
	if see.shoot and fposmod(see.now, .45) < .3:
		_symbols(0, 214, "SHOOT", 26)
		_pen.flush(self, GREEN, 1, 3.6)
	_break_away()


func _track() -> float:
	return see.heading + atan2(see.path.x, -see.path.z)


# The horizon runs from one side of the glass to the other, with a mark at every ten degrees of the compass.
func _horizon() -> void:
	var track := _track()
	var home := see.frame.transposed()
	var a := _on_glass(home * Vector3(sin(track - .06), 0, -cos(track - .06)))
	var b := _on_glass(home * Vector3(sin(track + .06), 0, -cos(track + .06)))
	if a == Vector2.INF or b == Vector2.INF or a.distance_to(b) < 1:
		return
	var way := (b - a).normalized()
	_clipped(a - way * 1400, b + way * 1400)
	var first := roundi(rad_to_deg(track) / 10)
	for i in range(first - 2, first + 3):
		var turn := deg_to_rad(i * 10.0)
		var at := _on_glass(home * Vector3(sin(turn), 0, -cos(turn)))
		if at != Vector2.INF and on_pane(at):
			_pen.line(at - way.orthogonal() * 8, at + way.orthogonal() * 8)


# Two short bars every five degrees at their true angle, solid above the horizon and dashed below it.
# Their inner ends point at the horizon.
func _rungs() -> void:
	var track := _track()
	var home := see.frame.transposed()
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var down := tilt.orthogonal() * -1
	var nearest := roundi(rad_to_deg(asin(clampf((see.frame * see.path).y, -1, 1))) / 5)
	for i in range(maxi(-17, nearest - 3), mini(17, nearest + 3) + 1):
		var angle := deg_to_rad(i * 5)
		var at := _on_glass(home * (Vector3(sin(track), 0, -cos(track)) * cos(angle) + Vector3.UP * sin(angle)))
		if i == 0 or at == Vector2.INF or not on_pane(at + tilt * 100) or not on_pane(at - tilt * 100):
			continue
		for s in [-1, 1]:
			var way: Vector2 = (tilt * s + down * signi(-i) * .06).normalized()
			var inner: Vector2 = at + tilt * s * 34
			_pen.line(inner, inner + down * signi(i) * 9)
			if i > 0:
				_pen.line(inner, inner + way * 52)
			else:
				for dash in 4:
					_pen.line(inner + way * dash * 14, inner + way * (dash * 14 + 9))
			if i % 2 == 0:
				var words: Vector2 = inner + way * 70
				_symbols(words.x, words.y, str(absi(i * 5)), 17)


# Where the jet is going: a circle with wings.
func _marker_(at: Vector2) -> void:
	_pen.arc(at, 8, 0, TAU, 22)
	for s in [-1, 1]:
		_pen.line(at + Vector2(s * 8, 0), at + Vector2(s * 31, 0))
	_pen.line(at + Vector2(0, -8), at + Vector2(0, -15))


# Two arrows beside it rise as the jet gains speed: they stand level with the path it could hold.
func _energy(at: Vector2, jet: RafaleSystems) -> void:
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var gain := clampf(rad_to_deg(asin(clampf(jet.pace / 9.81, -.9, .9))) * DEGREE_, -80, 80)
	for s in [-1, 1]:
		var tip_: Vector2 = at + tilt * s * 80 + tilt.orthogonal() * gain
		_pen.path([tip_ + tilt.rotated(.5) * s * 14, tip_, tip_ + tilt.rotated(-.5) * s * 14])


# On speed the marker flies into the middle of both brackets. Behind the ship the jet shows the same.
func _approach(nose: Vector2, path: Vector2, jet: RafaleSystems) -> void:
	_pen.path([nose + Vector2(-26, 0), nose + Vector2(-11, 0), nose + Vector2(-6, 11), nose, nose + Vector2(6, 11), nose + Vector2(11, 0), nose + Vector2(26, 0)])
	var half := (jet.on_speed.y - jet.on_speed.x) * .5 * DEGREE_
	var off := bracket(jet.alpha, jet.on_speed)
	for s in [-1, 1]:
		_pen.path([path + Vector2(s * 40, off - half), path + Vector2(s * 52, off - half), path + Vector2(s * 52, off + half), path + Vector2(s * 40, off + half)])
		_pen.line(path + Vector2(s * 44, off), path + Vector2(s * 52, off))


## Height of the brackets beside the flight path, in pixels.
static func bracket(alpha: float, band: Vector2) -> float:
	return clampf(-(alpha - (band.x + band.y) * .5) * DEGREE_, -90, 90)


func _headings() -> void:
	const Y := -246.0
	var hdg := rad_to_deg(see.heading)
	var first := roundi(hdg / 5) - 2
	for i in 5:
		var x := ((first + i) * 5 - hdg) * TAPE
		if absf(x) > 100:
			continue
		var whole: bool = (first + i) % 2 == 0
		_pen.line(Vector2(x, Y), Vector2(x, Y + (12 if whole else 5)))
		if whole:
			_symbols(x, Y - 13, "%02d" % posmod((first + i) / 2, 36), 19)
	_pen.path([Vector2(-7, Y + 32), Vector2(0, Y + 16), Vector2(7, Y + 32)], true)
	if panel.avionics.route.is_empty():
		return
	var off := rad_to_deg(wrapf(Signs.bearing(see, panel.avionics.route[0]) - see.heading, -PI, PI))
	var at := clampf(off * TAPE, -104, 104)
	for s in [-4, 4]:
		_pen.line(Vector2(at + s, Y + 2), Vector2(at + s, Y + 20))


func _speeds(jet: RafaleSystems) -> void:
	_pen.box(Rect2(-254, -200, 96, 38))
	_symbols(-206, -181, str(panel.speed_kt), 25)
	_symbols(-206, -143, "%.2f" % jet.mach, 18)
	_symbols(-292, 90, "AOA %.1f" % jet.alpha, 19, 0)
	_symbols(280, 78, "G", 19)
	_symbols(280, 106, "%.1f" % jet.load, 19)
	var words := [mode(see)]
	if see.gear:
		words.append("GEAR" if jet.wheels >= 1 else "GEAR ..")
	if jet.hook:
		words.append("HOOK")
	if see.braking:
		words.append("BRK")
	if jet.alone():
		words.append("AP")
	for i in words.size():
		_symbols(-338, -48 + i * 27, words[i], 19, 0)
	if panel.deck_status and panel.deck_status != "APPROACH":
		_symbols(0, 196, panel.deck_status, 20)


# The hand goes round once for each thousand feet; tens of feet are small.
func _height() -> void:
	for i in 10:
		var dot := RING + Vector2.UP.rotated(i * TAU / 10) * RADIUS
		_pen.line(dot - Vector2(1.4, 0), dot + Vector2(1.4, 0))
	var way := Vector2.UP.rotated(fposmod(panel.altitude_ft, 1000) / 1000.0 * TAU)
	_pen.path([RING + way * (RADIUS + 9), RING + way * (RADIUS - 7) + way.orthogonal() * 6, RING + way * (RADIUS - 7) - way.orthogonal() * 6], true)
	var high := maxi(0, panel.altitude_ft)
	var large := str(high / 100)
	var wide := Signs.Stroke.width(large, 21)
	var room := wide + 5 + Signs.Stroke.width("00", 14)
	_symbols(RING.x - room * .5, RING.y, large, 21, 0)
	_symbols(RING.x - room * .5 + wide + 5, RING.y + 3.5, "%02d" % (high % 100), 14, 0)
	if panel.clearance_ft < 5000:
		_symbols(RING.x + 4, RING.y + RADIUS + 23, "H %d" % maxi(0, panel.clearance_ft), 18)


# The next waypoint, on the ground below the glass and as a distance at the right.
func _steering() -> void:
	var nav := panel.avionics
	if nav.guidance == "" or nav.route.is_empty():
		return
	var line := nav.route[0] - Vector2(see.position.x, see.position.z)
	_symbols(326, -20, Signs.range_text(line.length()) + " KM", 18, 1)
	_symbols(326, 5, nav.guidance.get_slice(" ", 0), 18, 1)
	var spot := _on_glass((see.frame.transposed() * Vector3(line.x, -see.position.y, line.y)).normalized())
	if spot != Vector2.INF and on_pane(spot):
		_pen.arc(spot, 9, 0, TAU, 20)
		_pen.line(spot - Vector2(1.5, 0), spot + Vector2(1.5, 0))


func _weapon() -> void:
	if not see.weapon:
		return
	for item in see.weapons:
		if not item.selected:
			continue
		var words := Wings.called(see, item)
		_symbols(-292, 122, words + (" %d" % item.count if item.count >= 0 else ""), 20, 0)
		if item.code == "GUN" and panel.avionics.armed:
			# The bullets of half a second ago are where the dot stands.
			var at := _on_glass(lead)
			if at != Vector2.INF and on_pane(at):
				_pen.arc(at, 25, 0, TAU, 40)
				_pen.line(at - Vector2(2, 0), at + Vector2(2, 0))
				for i in 4:
					var way := Vector2.UP.rotated(i * PI / 2)
					_pen.line(at + way * 25, at + way * 32)


func _target() -> void:
	if not see.target:
		return
	var way := (see.frame.transposed() * (see.target.place - see.position - see.frame * see.eye)).normalized()
	var spot := _on_glass(way)
	if spot != Vector2.INF and on_pane(spot):
		_pen.box(Rect2(spot - Vector2.ONE * 17, Vector2.ONE * 34))
		if see.shoot:
			_pen.path([spot + Vector2(0, -26), spot + Vector2(26, 0), spot + Vector2(0, 26), spot + Vector2(-26, 0)], true)
	else: # An arrow turns to where it is.
		var toward := Vector2(way.x, -way.y).normalized()
		var tip_ := toward * 118 + Vector2(0, -20)
		_pen.path([tip_ - toward * 34, tip_, tip_ - toward.rotated(.4) * 14])
		_pen.line(tip_, tip_ - toward.rotated(-.4) * 14)
	_symbols(-292, 150, "%s KM" % Signs.range_text(see.target.distance), 19, 0)
	var seconds := see.impact()
	_symbols(-292, 176, "TTI %d" % ceili(seconds) if seconds >= 0 else "VC %d" % see.closure(see.target), 19, 0)
	if see.reach <= 0:
		return
	# How far the missile reaches, with the target on the same scale.
	const X := 226.0
	const FOOT := 176.0
	const TALL := 128.0
	var far := see.reach * 1.35
	var place := func(metres: float) -> float: return FOOT - clampf(metres / far, 0, 1) * TALL
	var longest: float = place.call(see.reach)
	var sure: float = place.call(see.reach * .62)
	_pen.line(Vector2(X, FOOT), Vector2(X, FOOT - TALL))
	for y: float in [FOOT, sure, longest]:
		_pen.line(Vector2(X, y), Vector2(X + 11, y))
	var at: float = place.call(see.target.distance)
	_pen.path([Vector2(X + 14, at - 7), Vector2(X + 3, at), Vector2(X + 14, at + 7)])
	_symbols(X + 22, at, str(roundi(see.target.distance / 1000)), 15, 0)


# --- Touch panel --------------------------------------------------------------------------------------

## The key under a point of the window, given in its sides, or -1.
static func key_at(place: Vector2) -> int:
	if not Rect2(0, 0, 1, ROWS / TOUCH.size.y).has_point(place):
		return -1
	return int(place.x * 3) + int(place.y * TOUCH.size.y / (ROWS / 3)) * 3


## Whether what a key names is in force.
func active(index: int) -> bool:
	var title: String = KEYS[int(second)][index]
	if second:
		return title == page
	match title:
		"FPL": return mode(see) == "NAV"
		"EMC": return not panel.avionics.radar
	return title == mode(see)


func _touch() -> void:
	draw_set_transform(TOUCH.position)
	var cell := Vector2(TOUCH.size.x, ROWS) / 3
	for i in 9:
		var box := Rect2(Vector2(i % 3, i / 3) * cell, cell)
		var title: String = KEYS[int(second)][i]
		var lit := active(i)
		if lit:
			draw_rect(box.grow(-5), LIT)
		var middle := box.get_center()
		if title.begins_with(">"):
			_pen.path([middle + Vector2(-50, -7), middle + Vector2(-14, -7), middle + Vector2(-14, -20), middle + Vector2(10, 0), middle + Vector2(-14, 20), middle + Vector2(-14, 7), middle + Vector2(-50, 7)], true)
			_symbols(middle.x + 38, middle.y, title.right(1), 42)
			_pen.flush(self, WORDS_, 1, 5)
		elif lit:
			_print_dark(middle + Vector2(0, 21), title, 42)
		else:
			_symbols(middle.x, middle.y, title, 42 if title.length() < 4 else 35)
			_pen.flush(self, WORDS_, 1, 5.4)
	for i in range(1, 3):
		_pen.line(Vector2(cell.x * i, 8), Vector2(cell.x * i, ROWS))
	for i in range(1, 4):
		_pen.line(Vector2(8, cell.y * i), Vector2(TOUCH.size.x - 8, cell.y * i))
	_pen.flush(self, WORDS_, 1, 2.6)
	_symbols(28, 390, "T", 34, 0)
	_symbols(470, 390, Signs.clock(see.hour), 36, 1)
	_pen.flush(self, WORDS_, 1, 4.6)


# Black words on a green ground, without the halo that would light them up.
func _print_dark(at: Vector2, words: String, height: float) -> void:
	at -= Vector2(Signs.Stroke.width(words, height) * .5, height)
	var lines := PackedVector2Array()
	for letter in words:
		for point in Signs.Stroke._shape(letter):
			lines.append(at + point * height / 6)
		at.x += Signs.Stroke.ADVANCE * height / 6
	draw_multiline(lines, BLACK_, height * .14, true)


# --- Automatic pilot -------------------------------------------------------------------------------------

## What the automatic pilot holds: height, heading and speed. It has the jet while nobody touches the stick.
func holds() -> Array[bool]:
	var jet: RafaleSystems = see.systems
	var alone := jet.alone()
	return [alone and absf(panel.climb) < 3, alone and absf(panel.bank) < .07, alone and absf(jet.pace) < 1.2]


func _pilot() -> void:
	draw_set_transform(PILOT.position)
	var held := holds()
	var low := panel.clearance_ft < 1000 and panel.speed_kt > 300
	var hexagon := PackedVector2Array()
	for i in 6:
		hexagon.append(Vector2(118, 124) + Vector2.from_angle(PI / 6 + i * PI / 3) * 92)
	var long := PackedVector2Array([Vector2(238, 62), Vector2(266, 26), Vector2(418, 26), Vector2(446, 62), Vector2(418, 98), Vector2(266, 98)])
	var disc := PackedVector2Array()
	for i in 32:
		disc.append(Vector2(304, 174) + Vector2.from_angle(i * TAU / 32) * 62)
	_shape(hexagon, "TF" if held[0] and low else "ALT", 48, held[0], Vector2(118, 104))
	_words(Vector2(118, 158), str(panel.altitude_ft / 100 * 100), 30, held[0])
	_shape(long, "%03d" % panel.heading, 44, held[1], Vector2(342, 62))
	_shape(disc, str(panel.speed_kt), 32, held[2], Vector2(304, 160))
	_words(Vector2(304, 202), "KT", 26, held[2])
	# The transponder: a line of boxes, each with its colour.
	const TOPS := 276.0
	var x := 14.0
	var boxes := [["35", 82, LIT], ["2", 58, RED_], ["7000", 164, Color("3d55ff")], ["C", 66, Color("38e2f2")], ["A", 70, WORDS_]]
	for i in boxes.size():
		var box := Rect2(x, TOPS, boxes[i][1], 52)
		_pen.box(box)
		_symbols(box.get_center().x, box.get_center().y, boxes[i][0], 32)
		_pen.flush(self, WORDS_, 1, 3.6)
		x += boxes[i][1]
		if i < boxes.size() - 1:
			draw_line(Vector2(x, TOPS + 56), Vector2(x, 412), boxes[i][2], 6, true)
			draw_line(Vector2(x - boxes[i][1] + 8, TOPS + 60), Vector2(x, TOPS + 60), boxes[i][2], 4, true)


func _shape(skin: PackedVector2Array, words: String, height: float, held: bool, at: Vector2) -> void:
	if held:
		draw_colored_polygon(skin, LIT)
	else:
		_pen.path(skin, true)
		_pen.flush(self, LIT, 1, 4)
	_words(at, words, height, held)


func _words(at: Vector2, words: String, height: float, dark: bool) -> void:
	if dark:
		_print_dark(at + Vector2(0, height * .5), words, height)
	else:
		_symbols(at.x, at.y, words, height)
		_pen.flush(self, LIT, 1, height * .13)


# --- Standby horizon -----------------------------------------------------------------------------------------

func _standby() -> void:
	const MID := Vector2(248, 246)
	const SPAN := 172.0
	const PITCH := 4.6 # Pixels for each degree.
	draw_set_transform(STANDBY.position)
	var disc := PackedVector2Array()
	for i in 64:
		disc.append(MID + Vector2.from_angle(i * TAU / 64) * SPAN)
	draw_colored_polygon(disc, DAY)
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var down := Vector2.DOWN.rotated(panel.bank)
	var level := MID + down * clampf(rad_to_deg(panel.pitch) * PITCH, -900, 900)
	for part in Geometry2D.intersect_polygons(disc, PackedVector2Array([level - tilt * 1200, level + tilt * 1200, level + tilt * 1200 + down * 1200, level - tilt * 1200 + down * 1200])):
		draw_colored_polygon(part, DIRT)
	for run in Geometry2D.intersect_polyline_with_polygon(PackedVector2Array([level - tilt * 1200, level + tilt * 1200]), disc):
		draw_polyline(run, Color.WHITE, 4, true)
	for i in range(-18, 19):
		var at := level - down * i * 5 * PITCH
		if i == 0 or absf((at - MID).dot(down)) > SPAN - 34:
			continue
		var half := 62.0 if i % 2 == 0 else 26.0
		_pen.line(at - tilt * half, at + tilt * half)
		if i % 2 == 0:
			for s in [-1, 1]:
				var spot: Vector2 = at + tilt * s * (half + 22)
				_symbols(spot.x, spot.y, str(absi(i * 5)), 17)
	_pen.flush(self, Color.WHITE, 1, 2.8)
	# Bank, along the foot of the ball.
	for angle in [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]:
		var way := Vector2.DOWN.rotated(deg_to_rad(angle))
		_pen.line(MID + way * (SPAN + 2), MID + way * (SPAN + (14 if angle % 30 == 0 else 8)))
	_pen.flush(self, Color.WHITE, 1, 3)
	var low := MID + down * (SPAN - 4)
	draw_colored_polygon([low, low - down * 17 + tilt * 9, low - down * 17 - tilt * 9], Color.WHITE)
	# The jet itself, in black.
	draw_arc(MID, 9, 0, TAU, 24, BLACK_, 5, true)
	for s in [-1, 1]:
		draw_line(MID + Vector2(s * 9, 0), MID + Vector2(s * 58, 0), BLACK_, 6, true)
		draw_polyline([MID + Vector2(s * 98, -12), MID + Vector2(s * 80, 0), MID + Vector2(s * 98, 12)], BLACK_, 5, true)
	_standby_words(MID.x)


func _standby_words(middle: float) -> void:
	# Three numbers of the compass above the ball.
	var hdg := rad_to_deg(see.heading)
	draw_rect(Rect2(142, 0, 212, 62), BLACK_)
	var first := roundi(hdg / 10)
	for i in range(first * 2 - 4, first * 2 + 5):
		var x := middle + (i * 5 - hdg) * 6.2
		if absf(x - middle) > 96:
			continue
		_pen.line(Vector2(x, 58), Vector2(x, 44 if i % 2 == 0 else 50))
		if i % 2 == 0:
			_symbols(x, 24, "%02d" % posmod(i / 2, 36), 29)
	_pen.flush(self, YELLOW, 1, 4)
	draw_colored_polygon([Vector2(middle - 9, 76), Vector2(middle, 62), Vector2(middle + 9, 76)], YELLOW)
	_symbols(14, 30, str(panel.speed_kt), 38, 0)
	var high := maxi(0, panel.altitude_ft)
	_symbols(440, 30, str(high / 100), 38, 1)
	_symbols(484, 36, "%02d" % (high % 100), 24, 1)
	var fast := "%.2f" % see.systems.mach
	_symbols(12, 402, fast.left(1), 36, 0)
	_symbols(44, 408, fast.right(3), 25, 0)
	_symbols(486, 408, "1013", 25, 1)
	_pen.flush(self, LIT, 1, 4.6)


# --- Engines and radio ------------------------------------------------------------------------------------------

func _engines() -> void:
	draw_set_transform(ENGINE.position)
	var jet: RafaleSystems = see.systems
	var held := jet.cells()
	var low := jet.lit("CAUTION FUEL") or jet.lit("CAUTION BINGO")
	var share := clampf(jet.fuel / jet.full, 0, 1)
	var column := Rect2(30, 78, 38, 212)
	draw_rect(Rect2(column.position.x, column.end.y - column.size.y * share, column.size.x, column.size.y * share), RED_ if jet.lit("CAUTION FUEL") else LIT)
	_pen.box(column)
	_pen.flush(self, WORDS_, 1, 3)
	for row in [["FEEDERS", 38], ["TOTAL", 104], ["FUEL FLOW", 206]]:
		_symbols(258, row[1], row[0], 30)
	_pen.flush(self, YELLOW, 1, 4)
	for side in 2:
		_symbols(16 + side * 458, 38, str(roundi(held["FEEDER " + "LR"[side]])), 32, side)
	_symbols(258, 154, str(roundi(jet.fuel)), 42)
	_symbols(258, 254, str(roundi(jet.flow / 60)), 42)
	_pen.flush(self, RED_ if low and fposmod(see.now, 1) < .6 else LIT, 1, 5)
	_pen.line(Vector2(14, 312), Vector2(476, 312))
	_pen.flush(self, WORDS_, 1, 3)
	for side in 2:
		_symbols(100 + side * 290, 366, str(roundi(jet.core[side])), 66)
	_pen.flush(self, RED_ if jet.burning and fposmod(see.now, .5) < .3 else LIT, 1, 8)


func _radio() -> void:
	draw_set_transform(RADIO.get_center())
	_symbols(0, 0, "243.00", 46)
	_pen.flush(self, LIT, 1, 6.4)
