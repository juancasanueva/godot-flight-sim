extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for the Su-35S: the wide head-up display with the symbols of the
## Sukhoi fighters, the screen of the up-front panel, the standby display and two small
## windows of the consoles. Metres and kilometres, as in the jet.
const Page := preload("res://flight/cockpit/flanker_page.gd")
const FRAME := Rect2(0, 0, 612, 612)
const LIFT := 124.0 # Pixels from the middle of the frame down to the point GLASS.
const ENTRY := Rect2(0, 620, 730, 245)
const STANDBY := Rect2(620, 0, 432, 320)
const RADIO := Rect2(740, 330, 216, 56)
const AZIMUTH := Rect2(740, 400, 320, 88)
const PALE := Color("eef4f0")
const SKY := Color("2458d6")
const EARTH := Color("6d3a1c")
const WIDE := 250.0 # Half the room of the symbols on the glass.
const CODES_ := {"AIM-9X": "73", "AIM-120": "77", "AGM-65": "29Т", "GBU-24": "КАБ", "AGM-88": "31П", "GUN": "ВПУ"}

var _pace := 0.0 # Acceleration in m/s2, smoothed.
var _was := Vector2.ZERO # Time and speed of the last picture.


## What the sight is doing: route, home, landing, scan, attack, or the ground.
static func mode(view: Picture) -> String:
	if view.nav.armed and view.weapon != "":
		if view.strikes:
			return "ЗЕМЛЯ"
		if view.target:
			return "АТК"
		return "СНП" if view.nav.radar else "ОПТ"
	if view.gear:
		return "ПОС"
	return "МРШ" if not view.nav.route.is_empty() else "НАВ"


func _draw() -> void:
	ink = Color("b8ebd9") if panel.night else Color("eaeadf")
	draw_set_transform(Vector2.ZERO)
	draw_rect(ENTRY, Color("040b06"))
	for face: Rect2 in [RADIO, AZIMUTH]:
		draw_rect(face, Color("0a0505"))
	_standby() # It has a battery of its own.
	if not panel.powered:
		return
	_combiner()
	_entry()
	draw_set_transform(RADIO.position)
	_symbols(108, 28, "%s.%s" % ["127", "500"], 32)
	_pen.flush(self, Color("ff4632"), 1, 4.4)
	draw_set_transform(AZIMUTH.position)
	var home := Page.goal(see)
	_symbols(160, 44, "%03d' %s" % [int(Page.way_to(see, home).x), Look.range_text(Page.way_to(see, home).y)] if home != Vector2.INF else "---", 33)
	_pen.flush(self, Color("ffb23a"), 1, 5)


# --- Head-up display -------------------------------------------------------------------

func _combiner() -> void:
	draw_set_transform(FRAME.get_center() + Vector2(0, LIFT))
	var nose := _on_glass(Vector3.FORWARD)
	var now := mode(see)
	_level()
	_craft(nose)
	_scales(now)
	match now:
		"ПОС": _landing()
		"АТК", "СНП", "ЗЕМЛЯ", "ОПТ": _attack(now)
	_words(now)
	_pen.flush(self, GREEN, 1, 3)
	var path := _on_glass(see.path)
	if path != Vector2.INF:
		_pen.arc(path.clamp(Vector2(-WIDE, -300), Vector2(WIDE, 130)), 7, 0, TAU, 18)
		_pen.flush(self, GREEN, 1, 2.8)
	if panel.sink_warning:
		for s in [-1, 1]:
			_pen.line(nose + Vector2(-110 * s, -110), nose + Vector2(110 * s, 110))
		_pen.flush(self, GREEN, 1, 5)
		_symbols(0, nose.y - 150, "ТЯНИ", 28)
		_pen.flush(self, GREEN, 1, 3.4)


# The horizon lies on the world.
func _level() -> void:
	var home := see.frame.transposed()
	var last := Vector2.INF
	for i in range(-16, 17):
		var way := home * Vector3(sin(see.heading + i * .02), 0, -cos(see.heading + i * .02))
		var at := _on_glass(way)
		if at != Vector2.INF and (absf(at.x) > WIDE or at.y < -300 or at.y > 140):
			at = Vector2.INF
		if at != Vector2.INF and last != Vector2.INF and absi(i) > 2:
			_pen.line(last, at)
		last = at


# The jet seen from behind: it rolls, and the marks around it stand still.
func _craft(nose: Vector2) -> void:
	for mark in [0, 15, 30, 45, 60]:
		for s in [-1, 1]:
			var way := Vector2.DOWN.rotated(deg_to_rad(90 - mark) * s) if mark else Vector2(s, 0)
			_pen.line(nose + way * 122, nose + way * (140 if mark % 30 == 0 else 132))
	var tilt := Vector2.RIGHT.rotated(-panel.bank)
	var up := Vector2.UP.rotated(-panel.bank)
	for s in [-1, 1]:
		_pen.line(nose + tilt * s * 14, nose + tilt * s * 92)
		_pen.line(nose + tilt * s * 48, nose + tilt * s * 48 - up * 9)
	_pen.line(nose + up * 14, nose + up * 40)
	_pen.arc(nose, 14, 0, TAU, 24)
	_symbols(nose.x + 176, nose.y + 24, str(roundi(rad_to_deg(panel.pitch))), 20)


func _scales(now: String) -> void:
	const Y := -338.0
	const HALF := 122.0
	var hdg := rad_to_deg(see.heading)
	for i in range(-3, 4):
		var mark := (roundi(hdg / 5) + i) * 5
		var x := (mark - hdg) * 9.0
		if absf(x) > HALF:
			continue
		_pen.line(Vector2(x, Y), Vector2(x, Y - (11 if mark % 10 == 0 else 6)))
		if mark % 10 == 0:
			_symbols(x, Y - 26, "%02d" % (posmod(mark, 360) / 10), 19)
	_pen.line(Vector2(-HALF, Y), Vector2(HALF, Y))
	_pen.path([Vector2(-8, Y + 15), Vector2(0, Y + 3), Vector2(8, Y + 15)], true)
	var speed := see.indicated * 3.6
	_symbols(-206, -290, str(roundi(speed)) + ("И" if now == "АТК" and see.shoot else ""), 27)
	var high := see.position.y
	var above := panel.clearance_ft * .3048
	_symbols(206, -290, ("%dР" % roundi(above)) if above < 1500 else str(roundi(high / 10) * 10), 27)
	# Where the speed is heading: a mark that runs along a short line.
	if see.now > _was.x and see.now - _was.x < 1:
		_pace = lerpf(_pace, (see.speed - _was.y) / (see.now - _was.x), .12)
	_was = Vector2(see.now, see.speed)
	_pen.line(Vector2(-250, -262), Vector2(-162, -262))
	var at := -206 + clampf(_pace / 12, -1, 1) * 42
	_pen.path([Vector2(at, -258), Vector2(at - 7, -246), Vector2(at + 7, -246)], true)
	_symbols(206, -254, "М %.2f" % see.systems.mach, 17)


# Vertical speed at the right, and the letters of course and glide slope when both fit.
func _landing() -> void:
	const X := 244.0
	const MID := -110.0
	_pen.line(Vector2(X, MID - 100), Vector2(X, MID + 100))
	for i in range(-2, 3):
		_pen.line(Vector2(X, MID - i * 50), Vector2(X - 10, MID - i * 50))
		_symbols(X - 16, MID - i * 50, str(i * 5), 15, 1)
	var at := MID - clampf(panel.climb, -11, 11) * 10
	_pen.path([Vector2(X + 3, at), Vector2(X + 16, at - 8), Vector2(X + 16, at + 8)], true)
	var home := Page.goal(see)
	if home == Vector2.INF:
		return
	var way := Page.way_to(see, home)
	var off := wrapf(deg_to_rad(way.x) - see.heading, -PI, PI)
	var fall := rad_to_deg(atan2(see.position.y, maxf(way.y, 1)))
	if absf(off) < .12:
		_symbols(-206, -110, "К", 24)
	if absf(fall - 3) < 1.4:
		_symbols(-206, -76, "Г", 24)


# Range scale of the sight at the left, the target on the world, and leave to fire.
func _attack(now: String) -> void:
	const X := -244.0
	const TOP_ := -200.0
	const FOOT := 0.0
	var reach := see.nav.km * 1000.0
	_symbols(X, TOP_ - 20, str(see.nav.km), 19)
	if see.nav.radar and now != "ОПТ":
		_symbols(X + 50, TOP_ - 20, "ИЗЛ", 17, 0)
	_pen.line(Vector2(X, TOP_), Vector2(X, FOOT))
	for i in 5:
		var y := lerpf(FOOT, TOP_, i / 4.0)
		_pen.line(Vector2(X, y), Vector2(X + 8, y))
	var place := func(metres: float) -> float: return FOOT - minf(metres / reach, 1) * (FOOT - TOP_)
	if see.reach > 0:
		for share in [1.0, .62, .08]:
			var y: float = place.call(see.reach * share)
			for k in 3:
				_pen.line(Vector2(X, y + k), Vector2(X + 16, y + k))
	if not see.target:
		if now != "ЗЕМЛЯ":
			for foe in see.contacts:
				if foe.kind == Picture.HOSTILE and see.nav.radar and absf(foe.bearing) < 1.05 and foe.distance < reach:
					var x: float = foe.bearing / 1.05 * 180
					var y: float = lerpf(20, -230, foe.distance / reach)
					_pen.line(Vector2(x - 9, y), Vector2(x + 9, y))
		return
	var arrow: float = place.call(see.target.distance)
	_pen.path([Vector2(X + 20, arrow - 8), Vector2(X + 5, arrow), Vector2(X + 20, arrow + 8)], true)
	_symbols(X + 28, arrow, Look.range_text(see.target.distance), 17, 0)
	_symbols(X + 50, FOOT + 22, "А", 21)
	var spot := _on_glass((see.frame.transposed() * (see.target.place - see.position)).normalized())
	if spot != Vector2.INF:
		spot = spot.clamp(Vector2(-WIDE, -300), Vector2(WIDE, 120))
		_pen.arc(spot, 24, 0, TAU, 32)
		# The arc around the target closes as it comes nearer.
		var share := clampf(1 - see.target.distance / maxf(see.reach, 1), 0, 1) if see.reach > 0 else 0.0
		_pen.arc(spot, 30, -PI / 2, -PI / 2 + TAU * share, 40)
	_symbols(X + 28, arrow + 24, "%+d" % roundi(see.closure(see.target) * 1.852), 15, 0)
	if see.shoot and fposmod(see.now, .4) < .28:
		_symbols(0, 74, "ПР", 34)


func _words(now: String) -> void:
	_symbols(-206, 62, now, 23)
	var second := ""
	if now in ["АТК", "СНП"]:
		second = "БВБ" if see.weapon in ["AIM-9X", "GUN"] else "ДВБ"
	elif now in ["МРШ", "НАВ"] and panel.avionics.guidance:
		second = panel.avionics.guidance.get_slice(" ", 0)
	if second:
		_symbols(-206, 92, second, 21)
	if see.nav.armed and see.weapon:
		var left := -1
		for item in see.weapons:
			if item.selected:
				left = item.count
		_symbols(206, 62, CODES_.get(see.weapon, see.weapon), 23)
		if left >= 0:
			_symbols(206, 92, str(left), 21)
	else:
		_symbols(206, 62, "%.1f" % see.systems.load, 21)
	var seconds := see.impact()
	if seconds >= 0:
		_symbols(0, 112, "%02d" % ceili(seconds), 24)
	else:
		var home := Page.goal(see)
		if home != Vector2.INF:
			_symbols(0, 112, Look.range_text(Page.way_to(see, home).y), 22)


# --- Up-front panel --------------------------------------------------------------------

## Six lines of two fields; the first of each pair stands left.
func entry() -> Array:
	var own := Vector2(see.position.x, see.position.z)
	var home := Page.goal(see)
	var way := Page.way_to(see, home) if home != Vector2.INF else Vector2.ZERO
	var place := "NO DATA"
	var near := INF
	var named := see.nav.places()
	for title: String in named:
		if own.distance_to(named[title]) < near:
			near = own.distance_to(named[title])
			place = title
	return [["NVG", "PLAND: 760.0 MM"], ["ILS" if see.gear else "RSBN", "PLAND: 1013.2 MB"],
		["N %+.2f KM" % (-own.y * .001), "TLOC: " + Page.clock(see.hour * 3600)], ["E %+.2f KM" % (own.x * .001), "TFLY: " + Page.clock(see.now)],
		["ELEV: %d M" % roundi(see.position.y - panel.clearance_ft * .3048), "G: %.1f" % see.systems.load],
		[place.to_upper().left(16), "C %03d' R %s KM" % [int(way.x), Look.range_text(way.y)]]]


func _entry() -> void:
	draw_set_transform(ENTRY.position)
	var rows := entry()
	for y in [83, 162]:
		_pen.line(Vector2(6, y), Vector2(724, y))
	_pen.line(Vector2(330, 83), Vector2(330, 240))
	_pen.flush(self, Color(PALE, .55), 1, 2)
	for side in 2:
		for i in rows.size():
			_symbols(14 if side == 0 else 344, 23 + i * 39.6, rows[i][side], 23, 0)
			_pen.flush(self, PALE if i < 2 or i == 5 else Color("56ff6e"), 1, 3.6)


# --- Standby display -------------------------------------------------------------------

func _standby() -> void:
	draw_set_transform(STANDBY.position)
	draw_rect(Rect2(Vector2.ZERO, STANDBY.size), Color("e9ece9"))
	const DARK := Color("14181a")
	var middle := Vector2(144, 176)
	var rim := PackedVector2Array()
	for i in 56:
		var way := Vector2.from_angle(i * TAU / 56)
		rim.append(middle + Vector2(clampf(way.x * 1.2, -1, 1) * 100, way.y * 122))
	var tilt := Vector2.RIGHT.rotated(panel.bank)
	var down := Vector2.DOWN.rotated(panel.bank)
	var level := middle + down * clampf(rad_to_deg(panel.pitch) * 4.6, -700, 700)
	draw_colored_polygon(rim, SKY)
	for part in Geometry2D.intersect_polygons(rim, PackedVector2Array([level - tilt * 800, level + tilt * 800, level + tilt * 800 + down * 2000, level - tilt * 800 + down * 2000])):
		draw_colored_polygon(part, EARTH)
	for i in range(-9, 10):
		var at := level - down * i * 46
		if (at - middle).length() > 88:
			continue
		var half := 84.0 if i == 0 else 26.0
		draw_line(at - tilt * half, at + tilt * half, Color.WHITE, 3, true)
		if i:
			_text((at + tilt * 44).x, (at + tilt * 44).y, str(absi(i * 10)), 19, Color.WHITE)
	draw_polyline(rim + PackedVector2Array([rim[0]]), DARK, 3, true)
	for s in [-1, 1]:
		draw_polyline([middle + Vector2(s * 78, 0), middle + Vector2(s * 34, 0), middle + Vector2(s * 22, 12), middle + Vector2(s * 10, 0)], Color("ffd43a"), 5, true)
	# Heading across the top.
	var hdg := rad_to_deg(see.heading)
	for i in range(-6, 7):
		var mark := (roundi(hdg / 5) + i) * 5
		var x := middle.x + (mark - hdg) * 4.6
		if absf(x - middle.x) > 116:
			continue
		draw_line(Vector2(x, 44), Vector2(x, 34 if mark % 10 == 0 else 38), DARK, 2.4)
		if mark % 20 == 0:
			_text(x, 21, str(posmod(mark, 360) / 10), 20, DARK)
	draw_colored_polygon([middle + Vector2(0, -130), middle + Vector2(-8, -118), middle + Vector2(8, -118)], Color("c01818"))
	# Speed above and height below, each as a dial with its figure.
	for row in 2:
		var hub := Vector2(346, 82 + row * 154)
		var value := see.indicated * 3.6 if row == 0 else see.position.y
		draw_arc(hub, 68, 0, TAU, 48, DARK, 3, true)
		for i in 10:
			var way := Vector2.UP.rotated(i * TAU / 10)
			draw_line(hub + way * 68, hub + way * 58, DARK, 2.6, true)
			_text((hub + way * 47).x, (hub + way * 47).y, str(i * (2 if row == 0 else 1)), 17, DARK)
		var turn := value / 2000 if row == 0 else fposmod(value, 1000) / 1000
		draw_line(hub, hub + Vector2.UP.rotated(minf(turn, .98) * TAU if row == 0 else turn * TAU) * 56, Color("c01818"), 5, true)
		var box := Rect2(hub.x - 38, hub.y + 8, 76, 26)
		draw_rect(box, Color.WHITE)
		draw_rect(box, DARK, false, 2)
		_text(box.get_center().x, box.get_center().y, str(roundi(value)), 22, DARK)
	if panel.night:
		draw_rect(Rect2(Vector2.ZERO, STANDBY.size), Color(0, 0, 0, .55)) # Dimmed.
