extends RefCounted
## The symbols of the MiG-29's sight, drawn on the glass and again on the repeater below it.
## The jet rolls over a level horizon here, the scales stand still, and pitch is read on a
## tape. All places are pixels from the point where the nose looks.
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const Look := preload("res://flight/cockpit/viper_pages/look.gd")
const Page := preload("res://flight/cockpit/flanker_page.gd")
const CODES := {"AIM-9X": "73", "AIM-120": "27Р", "AGM-65": "29Т", "GBU-24": "КАБ", "AGM-88": "31П", "GUN": "ВПУ"}
## The same weapons where there is room for the whole name.
const KINDS := {"73": "Р-73", "27Р": "Р-27", "29Т": "Х-29", "КАБ": "КАБ-500", "31П": "Х-31П", "ВПУ": "ВПУ"}
const PITCH := 6.4 # Pixels per degree on the tape.
const SCALES := -166.0 # Height of the speed, heading and altitude.
const SIDE := 148.0 # Places of speed and altitude.
const FOOT := 168.0 # Of the words below.
const APPROACH := 280.0 # Speed for the landing, km/h.
const SLOPE := 3.0 # Degrees of the way down.


## What the sight is doing: route, home, landing, scan, attack, or the ground.
static func mode(see: Picture) -> String:
	if see.nav.armed and see.weapon != "":
		if see.strikes:
			return "ЗЕМЛЯ"
		if see.target:
			return "АТК"
		return "СНП" if see.nav.radar else "ОПТ"
	if see.gear:
		return "ПОС"
	return "МРШ" if not see.nav.route.is_empty() else "НАВ"


## Degrees to turn right and to climb more steeply toward the destination: along the approach
## path when the gear is down, else only the turn. Vector2.INF without a destination.
static func steer(see: Picture) -> Vector2:
	var goal := Page.goal(see)
	if goal == Vector2.INF:
		return Vector2.INF
	var way := Page.way_to(see, goal)
	var off := wrapf(way.x - rad_to_deg(see.heading), -180, 180)
	if not see.gear:
		return Vector2(off, 0)
	var climbing := rad_to_deg(asin(clampf(see.panel.climb / maxf(see.speed, 40), -1, 1)))
	return Vector2(off, clampf(clampf((high_at(way.y) - see.position.y) * .05 - SLOPE, -10, 5) - climbing, -15, 15))


## Height of the approach path this far from the runway, metres.
static func high_at(distance: float) -> float:
	return distance * tan(deg_to_rad(SLOPE))


static func say(pen: Look.Stroke, x: float, y: float, words: String, height: float, align := .5) -> void:
	pen.text(Vector2(x, y + height * .5), words, height, align)


## `spot` turns a direction of the aircraft frame into a pixel, for the marks on the world.
static func draw(pen: Look.Stroke, see: Picture, nose: Vector2, spot: Callable) -> void:
	var now := mode(see)
	_level(pen, see, nose)
	_craft(pen, see, nose)
	_scales(pen, see, nose, now)
	if now in ["АТК", "СНП", "ЗЕМЛЯ", "ОПТ"]:
		_attack(pen, see, nose, now, spot)
	else:
		_ring(pen, see, nose)
		if now == "ПОС":
			_landing(pen, see, nose)
	_words(pen, see, nose, now)


static func _level(pen: Look.Stroke, see: Picture, nose: Vector2) -> void:
	var pitch := rad_to_deg(see.panel.pitch)
	var level := pitch * PITCH
	if absf(level) < 140:
		pen.line(nose + Vector2(-106, level), nose + Vector2(100, level))
	for i in range(-9, 10):
		var y := (pitch - i * 10) * PITCH
		if y > -128 and y < 146:
			say(pen, nose.x + 118, nose.y + y, "%02d" % absi(i * 10), 15)


# The jet from behind, between marks at 15, 30 and 45 degrees of bank.
static func _craft(pen: Look.Stroke, see: Picture, nose: Vector2) -> void:
	for mark in [15, 30, 45, 60]:
		for s in [-1, 1]:
			var way := Vector2(s, 0).rotated(deg_to_rad(mark) * s)
			pen.line(nose + way * 88, nose + way * (106 if mark % 30 == 0 else 98))
	var across := Vector2.RIGHT.rotated(-see.panel.bank)
	var up := Vector2.UP.rotated(-see.panel.bank)
	for s in [-1, 1]:
		pen.line(nose + across * s * 9, nose + across * s * 26)
		pen.line(nose + across * s * 32, nose + across * s * 82)
		pen.line(nose + across * s * 38, nose + across * s * 38 - up * 10)
	pen.line(nose + up * 9, nose + up * 22)
	pen.line(nose + up * 28, nose + up * 58)
	pen.line(nose - up * 9, nose - up * 18)


static func _scales(pen: Look.Stroke, see: Picture, nose: Vector2, now: String) -> void:
	const HALF := 74.0
	var y := nose.y + SCALES
	var hdg := rad_to_deg(see.heading)
	for i in range(-3, 4):
		var mark := (roundi(hdg / 5) + i) * 5
		var x := (mark - hdg) * 5.8
		if absf(x) > HALF:
			continue
		pen.line(Vector2(nose.x + x, y), Vector2(nose.x + x, y - (10 if mark % 10 == 0 else 6)))
		if mark % 10 == 0:
			say(pen, nose.x + x, y - 21, "%02d" % (posmod(mark, 360) / 10), 14)
	pen.line(Vector2(nose.x - HALF, y), Vector2(nose.x + HALF, y))
	pen.path([Vector2(nose.x - 12, y + 16), Vector2(nose.x, y + 4), Vector2(nose.x + 12, y + 16)], true)
	say(pen, nose.x - SIDE, y - 14, str(roundi(see.indicated * 3.6)), 22)
	# An arrow under the speed shows where it is heading.
	pen.line(Vector2(nose.x - SIDE - 42, y + 5), Vector2(nose.x - SIDE + 42, y + 5))
	var at := nose.x - SIDE + clampf(see.systems.pace / 10, -1, 1) * 38
	pen.path([Vector2(at, y + 8), Vector2(at - 6, y + 18), Vector2(at + 6, y + 18)], true)
	# Close to the ground the radar measures the height.
	var above := see.panel.clearance_ft * .3048
	say(pen, nose.x + SIDE, y - 14, "%dР" % roundi(above) if above < 1500 else str(roundi(see.position.y / 10) * 10), 22)
	if now == "ПОС":
		var goal := Page.goal(see)
		say(pen, nose.x - SIDE, y - 41, str(roundi(APPROACH)), 14)
		if goal != Vector2.INF:
			say(pen, nose.x + SIDE, y - 41, str(clampi(roundi(high_at(Page.way_to(see, goal).y) / 10) * 10, 0, 9990)), 14)


# Where to steer.
static func _ring(pen: Look.Stroke, see: Picture, nose: Vector2) -> void:
	var off := steer(see)
	if off == Vector2.INF:
		return
	pen.arc(nose + Vector2(clampf(off.x * 6, -92, 92), clampf(-off.y * PITCH, -118, 128)), 13, 0, TAU, 24)


# Rate of climb at the left, and the letters of course and glide slope when both fit.
static func _landing(pen: Look.Stroke, see: Picture, nose: Vector2) -> void:
	var x := nose.x - SIDE - 30
	pen.line(Vector2(x, nose.y - 80), Vector2(x, nose.y + 80))
	for i in range(-2, 3):
		pen.line(Vector2(x, nose.y - i * 40), Vector2(x + 9, nose.y - i * 40))
		say(pen, x + 15, nose.y - i * 40, str(i * 5), 13, 0)
	var at := nose.y - clampf(see.panel.climb, -11, 11) * 8
	pen.path([Vector2(x - 3, at), Vector2(x - 15, at - 7), Vector2(x - 15, at + 7)], true)
	var goal := Page.goal(see)
	if goal == Vector2.INF:
		return
	var way := Page.way_to(see, goal)
	if absf(steer(see).x) < 7:
		say(pen, nose.x + SIDE, nose.y - 60, "К", 20)
	if absf(rad_to_deg(atan2(see.position.y, maxf(way.y, 1))) - SLOPE) < 1.4:
		say(pen, nose.x + SIDE, nose.y - 30, "Г", 20)


# Range scale at the left with the reach of the missile, the target, and leave to fire.
static func _attack(pen: Look.Stroke, see: Picture, nose: Vector2, now: String, spot: Callable) -> void:
	const X := -SIDE - 38
	const TOP_ := -110.0
	const LOW := 84.0
	var reach := see.nav.km * 1000.0
	var place := func(metres: float) -> float: return nose.y + LOW - minf(metres / reach, 1) * (LOW - TOP_)
	var x := nose.x + X
	say(pen, x, nose.y + TOP_ - 14, str(see.nav.km), 15, 0)
	pen.line(Vector2(x, nose.y + TOP_), Vector2(x, nose.y + LOW))
	for i in 5:
		var y := nose.y + lerpf(LOW, TOP_, i / 4.0)
		pen.line(Vector2(x, y), Vector2(x + 7, y))
	if see.reach > 0:
		for share in [1.0, .6, .08]:
			var y: float = place.call(see.reach * share)
			for k in 3:
				pen.line(Vector2(x, y + k), Vector2(x + 14, y + k))
	if see.nav.radar and now != "ОПТ":
		say(pen, x + 54, nose.y + TOP_ - 14, "И", 15, 0)
	if not see.target:
		if now == "СНП":
			for foe in see.contacts:
				if foe.kind == Picture.HOSTILE and absf(foe.bearing) < 1.05 and foe.distance < reach:
					var at := nose + Vector2(foe.bearing / 1.05 * 100, lerpf(LOW, TOP_, foe.distance / reach))
					pen.line(at - Vector2(8, 0), at + Vector2(8, 0))
					pen.line(at + Vector2(-8, 5), at + Vector2(8, 5))
		return
	var arrow: float = place.call(see.target.distance)
	pen.path([Vector2(x + 18, arrow - 7), Vector2(x + 4, arrow), Vector2(x + 18, arrow + 7)], true)
	say(pen, x + 24, arrow, Look.range_text(see.target.distance), 15, 0)
	say(pen, x + 24, arrow + 19, "%+d" % roundi(see.closure(see.target) * 1.852), 12, 0)
	say(pen, x + 6, nose.y + LOW + 18, "А", 18, 0)
	var at: Vector2 = spot.call((see.frame.transposed() * (see.target.place - see.position)).normalized())
	if at != Vector2.INF:
		at = (at - nose).clamp(Vector2(-200, -250), Vector2(200, 150)) + nose
		pen.arc(at, 22, 0, TAU, 32)
		if see.reach > 0: # The arc around the target closes as it comes nearer.
			pen.arc(at, 28, -PI / 2, -PI / 2 + TAU * clampf(1 - see.target.distance / see.reach, 0, 1), 40)
	if see.shoot and fposmod(see.now, .4) < .28:
		say(pen, nose.x, nose.y + 118, "ПР", 30)


static func _words(pen: Look.Stroke, see: Picture, nose: Vector2, now: String) -> void:
	say(pen, nose.x - SIDE, nose.y + FOOT, now, 19)
	var right := ""
	if see.nav.armed and see.weapon:
		right = CODES.get(see.weapon, see.weapon)
		for item in see.weapons:
			if item.selected and item.count >= 0:
				right += " %d" % item.count
	elif see.nav.guidance:
		right = see.nav.guidance.get_slice(" ", 0).left(5)
	if right:
		say(pen, nose.x + SIDE, nose.y + FOOT, right, 17)
	var seconds := see.impact()
	var goal := Page.goal(see)
	if seconds >= 0:
		say(pen, nose.x, nose.y + FOOT, "%02d" % ceili(seconds), 21)
	elif goal != Vector2.INF:
		say(pen, nose.x, nose.y + FOOT, Look.range_text(Page.way_to(see, goal).y), 17)
	if see.panel.sink_warning:
		for s in [-1, 1]:
			pen.line(nose + Vector2(-90 * s, -90), nose + Vector2(90 * s, 90))
		say(pen, nose.x, nose.y - 118, "ТЯНИ", 26)
