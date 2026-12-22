extends Control
## One transparent texture for the combiner, the data display and the small instruments.
const FlightPanel := preload("res://flight/cockpit/panel.gd")
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const Look := preload("res://flight/cockpit/viper_pages/look.gd")
const GREEN := Color("78ff75")
const BLACK := Color("10161a")
const GOLD := Color("ffc332")
const RED := Color("ff5140")
## Where each face lives in the texture.
const HUD := Rect2(0, 0, 512, 512)
const AIRSPEED := Rect2(512, 0, 224, 224)
const ALTITUDE := Rect2(736, 0, 224, 224)
const COMPASS := Rect2(736, 224, 224, 224)
const FLOW := Rect2(512, 224, 224, 96)
const DISPENSER := Rect2(512, 330, 224, 24)
const DATA := Rect2(512, 448, 448, 156)
const THREATS := Rect2(0, 608, 384, 384)
const ALPHA := Rect2(400, 608, 180, 360)
const CLIMB := Rect2(600, 608, 180, 360)
const DEGREE := 17.0 # HUD pixels per degree.
const SCOPE := 12000.0 # Metres to the rim of the threat scope.
const CODES := {"MIG-29": "29", "SU-27": "27", "SU-35": "35", "SU-57": "57"}
var panel: FlightPanel
var see: Picture
var ink: Color
var _pen := Look.Stroke.new()


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	ink = Color("b8ebd9") if panel.night else Color("eaeadf")
	_meter(AIRSPEED.get_center(), false)
	_meter(ALTITUDE.get_center(), true)
	_compass(COMPASS.get_center())
	_tape(ALPHA, see.systems.alpha, 5, 1, "AOA")
	_tape(CLIMB, panel.climb * .19685, 5, .5, "VVI")
	for face: Rect2 in [FLOW, DISPENSER, DATA, THREATS]:
		draw_set_transform(Vector2.ZERO)
		draw_rect(face, Color("04100b"))
	if not panel.powered:
		return
	_combiner()
	_flow()
	_dispenser()
	_data()
	_threats()


func _text(x: float, y: float, value: String, px: int, color: Color) -> void:
	var font := panel.face
	var w := font.get_string_size(value, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	draw_string(font, Vector2(x - w * .5, y + px * .35), value, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)


func _line(a: Vector2, b: Vector2, color: Color, width := 3.0) -> void:
	draw_line(a, b, color, width, true)


func _symbols(x: float, y: float, value: String, px: float, align := .5) -> void:
	_pen.text(Vector2(x, y + px * .5), value, px, align)


func _combiner() -> void:
	draw_set_transform(HUD.get_center())
	var hdg := panel.heading
	for i in range(-10, 11):
		var x := i * 10
		_pen.line(Vector2(x, -148), Vector2(x, -148 - (12 if (hdg + i) % 5 == 0 else 6)))
		if (hdg + i) % 10 == 0:
			_symbols(x, -179, "%02d" % (wrapi(hdg + i, 0, 360) / 10), 14)
	_pen.box(Rect2(-29, -145, 58, 28))
	_symbols(0, -131, "%03d" % hdg, 16)
	for s in [-1, 1]:
		var reading := panel.speed_kt if s < 0 else panel.altitude_ft
		var step := 10 if s < 0 else 100
		for i in range(-4, 5):
			var value: int = roundi(float(reading) / step) + i
			var y: float = (float(reading) / step - value) * 23
			if absf(y) > 95 or value < 0:
				continue
			_pen.line(Vector2(s * 130, y), Vector2(s * (149 if value % 5 == 0 else 140), y))
			if value % 5 == 0 and absf(y) > 24:
				_symbols(181 * s, y, str(value * step), 13)
		_pen.box(Rect2(s * 181 - 44, -17, 88, 34))
		_symbols(s * 181, 0, str(reading), 17)
	# Boresight cross, load, Mach number and what the jet is doing with its weapons.
	_pen.line(Vector2(-9, -100), Vector2(9, -100))
	_pen.line(Vector2(0, -109), Vector2(0, -91))
	_symbols(-205, -128, "%.1f" % see.systems.load, 16, 0)
	_symbols(-205, 128, "%.2f" % see.systems.mach, 14, 0)
	_symbols(-205, 153, see.weapon if see.weapon else "NAV", 15, 0)
	_symbols(205, 128, "R %05d" % panel.clearance_ft, 14, 1)
	if panel.avionics.guidance:
		var away := Vector2(see.position.x, see.position.z).distance_to(panel.avionics.route[0])
		_symbols(205, 153, "%s>%s" % [Look.range_text(away), panel.avionics.guidance.get_slice(" ", 0)], 14, 1)
	_pen.flush(self, GREEN, 1, 2.2)
	# Where the jet is going.
	var drift := Vector2(rad_to_deg(atan2(see.path.x, -see.path.z)), -rad_to_deg(asin(clampf(see.path.y, -1, 1)))) * DEGREE
	drift = drift.limit_length(118)
	_pen.arc(drift, 11, 0, TAU, 24)
	for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP]:
		_pen.line(drift + way * 11, drift + way * (28 if way.y == 0 else 22))
	_pen.flush(self, GREEN, 1, 2.6)
	if panel.sink_warning:
		_symbols(0, 92, "PULL UP", 24)
		for s in [-1, 1]:
			_pen.path([Vector2(70 * s, -60), Vector2(14 * s, 0), Vector2(70 * s, 60)])
		_pen.flush(self, GOLD, 1, 3.4)
	draw_set_transform(HUD.get_center(), panel.bank)
	var pitch := rad_to_deg(panel.pitch)
	for i in range(-18, 19):
		var y := (pitch - i * 5) * DEGREE
		if absf(y) > 101:
			continue
		for s in [-1, 1]:
			var end := 86 if i else 115
			if i < 0:
				for dash in 3:
					_pen.line(Vector2((38 + dash * 18) * s, y), Vector2((49 + dash * 18) * s, y))
			else:
				_pen.line(Vector2(38 * s, y), Vector2(end * s, y))
			if i:
				_pen.line(Vector2(end * s, y), Vector2(end * s, y + signi(i) * 9))
				_symbols(103 * s, y, str(absi(i * 5)), 12)
	_pen.flush(self, GREEN, 1, 2)


func _meter(center: Vector2, altimeter: bool) -> void:
	draw_set_transform(center)
	draw_circle(Vector2.ZERO, 111, BLACK)
	draw_circle(Vector2.ZERO, 66, Color("0b1013"))
	var divisions := 10 if altimeter else 8
	for i in divisions * 5:
		var v := Vector2.UP.rotated(i * TAU / (divisions * 5))
		_line(v * 107, v * (90 if i % 5 == 0 else 99), ink, 4 if i % 5 == 0 else 2)
		if i % 5 == 0:
			var p := v * 77
			_text(p.x, p.y, str(i / 5 if i or altimeter else 8), 23, ink)
	_text(0, -37, "ALT" if altimeter else "KNOTS", 17, ink)
	_text(0, 38, "1013" if altimeter else "× 100", 14, ink)
	var value := panel.altitude_ft if altimeter else panel.speed_kt
	var angle := value * TAU / (1000 if altimeter else 800)
	if altimeter:
		# The short hand counts thousands.
		var k := Vector2.UP.rotated(value * TAU / 10000)
		draw_colored_polygon([k * 60, k * 18 + k.orthogonal() * 8, k * 18 - k.orthogonal() * 8], Color(ink, .8))
	var n := Vector2.UP.rotated(angle)
	_line(n * 22 + Vector2(3, 4), n * 99 + Vector2(3, 4), Color(0, 0, 0, .5), 6)
	_line(n * 22, n * 99, ink, 5)
	draw_colored_polygon([n * 101, n * 69 + n.orthogonal() * 6, n * 69 - n.orthogonal() * 6], ink)
	draw_rect(Rect2(-51, -17, 102, 34), Color.BLACK)
	draw_rect(Rect2(-51, -17, 102, 34), ink, false, 1.5)
	_text(0, 0, "%05d" % value if altimeter else str(value), 24, ink)


func _compass(center: Vector2) -> void:
	draw_set_transform(center)
	draw_circle(Vector2.ZERO, 110, BLACK)
	for i in 72:
		var v := Vector2.UP.rotated(deg_to_rad(i * 5 - panel.heading))
		_line(v * 107, v * (91 if i % 2 == 0 else 100), ink, 2.5)
		if i % 6 == 0:
			var p := v * 79
			_text(p.x, p.y, "NESW"[i / 18] if i % 18 == 0 else str(i / 2), 19, ink)
	if not panel.avionics.route.is_empty():
		# The needle points at the next waypoint.
		var line := panel.avionics.route[0] - Vector2(see.position.x, see.position.z)
		var way := Vector2.UP.rotated(atan2(line.x, -line.y) - see.heading)
		_line(way * -62, way * 58, Look.PINK, 4)
		draw_colored_polygon([way * 68, way * 46 + way.orthogonal() * 9, way * 46 - way.orthogonal() * 9], Look.PINK)
	_line(Vector2(0, -40), Vector2(0, 42), ink, 5)
	_line(Vector2(-32, -12), Vector2(32, -12), ink, 5)
	_line(Vector2(-14, 28), Vector2(14, 28), ink, 4)
	draw_colored_polygon([Vector2(-8, -108), Vector2(8, -108), Vector2(0, -87)], GOLD)


# A drum that rolls behind a fixed index. `value` is in the numbers printed on it.
func _tape(face: Rect2, value: float, major: int, small: float, title: String) -> void:
	draw_set_transform(face.position)
	draw_rect(Rect2(Vector2.ZERO, face.size), BLACK)
	const GAP := 19.0
	var middle := face.size.y * .5
	var first := roundi(value / small) - 9
	for i in 19:
		var step := first + i
		var y := middle - (step * small - value) / small * GAP
		var big := posmod(step, major) == 0
		if y < 30 or y > face.size.y - 8:
			continue
		var tone := Color(ink, 1 - .7 * absf(y - middle) / middle)
		_line(Vector2(38, y), Vector2(82 if big else 62, y), tone, 5 if big else 3)
		if big:
			_text(124, y, _short(step * small), 32, tone)
	draw_rect(Rect2(0, 0, face.size.x, 30), BLACK)
	_text(face.size.x * .5, 17, title, 24, ink)
	_line(Vector2(4, middle), Vector2(176, middle), GOLD, 4)
	draw_colored_polygon([Vector2(0, middle - 14), Vector2(26, middle), Vector2(0, middle + 14)], GOLD)


func _short(value: float) -> String:
	return str(roundi(value)) if is_equal_approx(value, roundf(value)) else "%.1f" % value


func _flow() -> void:
	draw_set_transform(FLOW.get_center())
	var digits := "%05d" % (roundi(see.systems.flow / 100) * 100)
	for i in 5:
		var x := (i - 2) * 43
		draw_rect(Rect2(x - 19, -42, 38, 84), Color("1b2022"))
		draw_rect(Rect2(x - 19, -42, 38, 16), Color(0, 0, 0, .45))
		draw_rect(Rect2(x - 19, 26, 38, 16), Color(0, 0, 0, .45))
		_text(x, 0, digits[i], 58, ink)


func _dispenser() -> void:
	draw_set_transform(DISPENSER.get_center())
	var words := "FL %02d     CH %02d     RDY" % [see.flares, see.chaff] if see.flares >= 0 else "CMDS     GO"
	_text(0, 0, words, 19, GREEN)


# Three lines: where to go, what to fight and how much fuel is left.
func _data() -> void:
	draw_set_transform(DATA.position)
	var nav := panel.avionics
	var clock := "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60]
	_text(224, 30, "STPT %s     %s" % [nav.guidance if nav.guidance else "—", clock], 35, GREEN)
	if see.target:
		_text(224, 78, "%s   %s KM" % [see.target.label, Look.range_text(see.target.distance)], 35, GREEN)
	else:
		_text(224, 78, "HDG %03d     %d KM" % [panel.heading, nav.km], 35, GREEN)
	_text(224, 126, "FUEL %d     %s" % [roundi(see.systems.fuel / 10) * 10, "ARM" if nav.armed else "SAFE"], 35, GREEN)


## Place on the threat scope, from -1 to 1: near threats sit close to the middle.
static func threat(contact: Picture.Contact) -> Vector2:
	return Vector2.UP.rotated(contact.bearing) * clampf(.2 + .75 * contact.distance / SCOPE, .2, .95)


func _threats(face := THREATS) -> void:
	draw_set_transform(face.get_center(), 0, face.size / 384)
	const R := 182.0
	draw_circle(Vector2.ZERO, R, Color("06140d"))
	var line := Color("3c9a5c")
	for share in [.3, .62, .97]:
		_pen.arc(Vector2.ZERO, R * share, 0, TAU, 56)
	for i in 24:
		var way := Vector2.UP.rotated(i * TAU / 24)
		_pen.line(way * R * (.86 if i % 6 == 0 else .91), way * R * .97)
	_pen.line(Vector2(-14, 0), Vector2(14, 0))
	_pen.line(Vector2(0, -14), Vector2(0, 14))
	_pen.flush(self, line, 1, 3)
	for contact in see.contacts:
		var at := threat(contact) * R
		if contact.kind == Picture.MISSILE:
			if fposmod(see.now, .3) < .2:
				draw_circle(at, 26, Color(RED, .3))
				_symbols(at.x, at.y, "M", 28)
				_pen.arc(at, 27, 0, TAU, 28)
				_pen.flush(self, RED, 1, 5)
		elif contact.kind == Picture.HOSTILE and contact.speed > 0:
			_symbols(at.x, at.y + 6, CODES.get(contact.label.get_slice(" ", 0), "U"), 31)
			_pen.path([at + Vector2(-17, -18), at + Vector2(0, -32), at + Vector2(17, -18)])
			if contact.hunting:
				_pen.path([at + Vector2(0, -50), at + Vector2(46, 0), at + Vector2(0, 46), at + Vector2(-46, 0)], true)
			_pen.flush(self, GOLD if contact.hunting else GREEN, 1, 3.6)
