extends "res://flight/cockpit/glass_faces.gd"
## One transparent texture for what the helmet of the F-35 shows, ahead of the nose and when the pilot
## looks away, for the standby display and for the counter of the parking brake.
const Systems := preload("res://flight/cockpit/lightning_systems.gd")
const Signs := preload("res://flight/cockpit/lightning_pages/signs.gd")
const FlightPage := preload("res://flight/cockpit/lightning_pages/flight.gd")
const SHEET := Vector2i(1540, 900)
const AHEAD := Rect2(0, 0, 900, 720)
const ASIDE := Rect2(904, 0, 632, 440)
const STANDBY := Rect2(904, 444, 402, 444) # Six pixels a millimetre.
const BRAKES := Rect2(1310, 444, 190, 106) # Ten of them.
const PLATE := Vector3(0, -.014, -.600) # Middle of the symbols ahead, in metres from the pilot's design eye.
const LIGHT := Color("35ff7c") # Deep enough to stand out before bright clouds.
const CHARGES := 20 # Uses of the parking brake that are left.

var gaze := Vector3.FORWARD # Where the helmet looks, in the aircraft frame,
var course := 0.0 # and in the world, clockwise from north.


## As project() of glass_faces.gd, for the symbols ahead, which stand upright.
static func through(way: Vector3, eye := Vector3.ZERO) -> Vector2:
	if way.z > -.05:
		return Vector2.INF
	var spot := eye + way * ((PLATE.z - eye.z) / way.z) - PLATE
	return Vector2(spot.x, -spot.y) * SCALE


func _on_glass(way: Vector3) -> Vector2:
	return through(way, see.eye)


func _draw() -> void:
	draw_set_transform(Vector2.ZERO)
	draw_rect(STANDBY, Signs.NIGHT)
	draw_rect(BRAKES, Color("090c0a"))
	if not panel.powered:
		return
	_ahead()
	_aside()
	_standby()
	_brakes()


func _dash(at: Vector2, words: String, height: float, align := .5) -> void:
	_symbols(at.x, at.y, words, height, align)


# --- Ahead ------------------------------------------------------------------------------------

func _ahead() -> void:
	var jet: Systems = see.systems
	draw_set_transform(AHEAD.get_center())
	_ladder(Vector2(196, 232), 92.0)
	var path := _on_glass(see.path)
	if path == Vector2.INF:
		path = _on_glass(Vector3.FORWARD)
	path = path.clamp(Vector2(-190, -190), Vector2(190, 230))
	_marker(path)
	if see.gear:
		# The jet is on speed when the bracket stands level with the marker.
		var off := clampf(((jet.on_speed.x + jet.on_speed.y) * .5 - jet.alpha) * 11, -60, 60)
		_pen.path([path + Vector2(-36, off - 22), path + Vector2(-46, off - 22), path + Vector2(-46, off + 22), path + Vector2(-36, off + 22)])
	# The nose.
	var nose := _on_glass(Vector3.FORWARD)
	if nose != Vector2.INF and nose.distance_to(path) > 24:
		_pen.path([nose + Vector2(-20, 0), nose + Vector2(-9, 0), nose + Vector2(-4, 8), nose, nose + Vector2(4, 8), nose + Vector2(9, 0), nose + Vector2(20, 0)])
	_pen.flush(self, LIGHT, 1, 3.6)
	_heading(rad_to_deg(see.heading), -304, true)
	_dial(Vector2(-318, -40), panel.speed_kt / 100.0, str(panel.speed_kt))
	_dial(Vector2(318, -40), panel.altitude_ft / 1000.0, str(panel.altitude_ft))
	_dash(Vector2(372, 40), "%d" % (roundi(panel.climb * 19.685) * 10), 16, 1)
	if panel.clearance_ft < 5000:
		_dash(Vector2(372, 66), "R %d" % panel.clearance_ft, 17, 1)
	var rows := [["GS", str(Signs.ground_speed(see))], ["M", "%.2f" % jet.mach], ["G", "%.1f" % jet.load], ["A", "%.1f" % jet.alpha]]
	for i in rows.size():
		_dash(Vector2(-372, 42 + i * 25), rows[i][0], 15, 0)
		_dash(Vector2(-268, 42 + i * 25), rows[i][1], 16, 1)
	_goal(Vector2(372, 214), 1)
	_arms(Vector2(-372, 190))
	_bank()
	_pen.flush(self, LIGHT, 1, 3.5)
	if see.shoot and fposmod(see.now, .45) < .3:
		_dash(Vector2(0, 150), "SHOOT", 28)
		_pen.flush(self, LIGHT, 1, 4.4)
	_warn()


# The marker is a circle with wings and a fin, as project() places it.
func _heading(middle: float, y: float, boxed: bool) -> void:
	const PIXELS := 6.2 # For each degree.
	var first := roundi(middle / 5) - 4
	for i in 9:
		var mark := (first + i) * 5
		var x := (mark - middle) * PIXELS
		if absf(x) > 112:
			continue
		if mark % 10 == 0:
			_dash(Vector2(x, y + 38), "%02d" % (posmod(mark, 360) / 10), 14)
		_pen.line(Vector2(x, y + 54), Vector2(x, y + (64 if mark % 10 == 0 else 59)))
	_pen.path([Vector2(-7, y + 80), Vector2(0, y + 69), Vector2(7, y + 80)])
	if boxed:
		_pen.box(Rect2(-37, y - 19, 74, 37))
	_dash(Vector2(0, y), "%03d" % posmod(roundi(middle), 360), 24)


# Ten dots and a short hand around the reading.
func _dial(at: Vector2, turns: float, words: String) -> void:
	for i in 10:
		draw_circle(at + Vector2.UP.rotated(i * TAU / 10) * 50, 2.6, LIGHT, true, -1, true)
	var way := Vector2.UP.rotated(turns * TAU)
	_pen.line(at + way * 33, at + way * 45)
	_dash(at, words, 21)


# The angle of bank on an arc below the marker.
func _bank() -> void:
	var hub := Vector2(0, 20)
	for degree: int in [-45, -30, -20, -10, 0, 10, 20, 30, 45]:
		var way := Vector2.DOWN.rotated(deg_to_rad(degree))
		_pen.line(hub + way * 252, hub + way * (264 if degree % 30 == 0 else 259))
	var low := Vector2.DOWN.rotated(clampf(panel.bank, -.85, .85))
	var tip := hub + low * 250
	_pen.path([tip, tip - low * 14 + low.orthogonal() * 8, tip - low * 14 - low.orthogonal() * 8], true)


# The next point of the route, with the way to it and the time that it takes.
func _goal(at: Vector2, align: float) -> void:
	if see.nav.route.is_empty():
		_dash(at + Vector2(0, 52), Signs.clock(see), 15, align)
		return
	var lines := Signs.Rose.steering(see, see.nav.route[0])
	_dash(at, "STPT " + see.nav.guidance.get_slice(" ", 0), 15, align)
	_dash(at + Vector2(0, 26), lines[0], 15, align)
	_dash(at + Vector2(0, 52), lines[1], 15, align)


func _arms(at: Vector2) -> void:
	_dash(at, Signs.mode(see), 15, 0)
	for item in see.weapons:
		if item.selected:
			var words: String = item.name + (" %d" % item.count if item.count >= 0 else "")
			_dash(at + Vector2(0, 26), words, 16, 0)
			if not see.nav.armed:
				_pen.line(at + Vector2(-4, 26), at + Vector2(4 + Signs.Stroke.width(words, 16), 26))
	if see.target:
		var seconds := see.impact()
		_dash(at + Vector2(0, 52), "R %s" % Signs.range_text(see.target.distance), 16, 0)
		_dash(at + Vector2(0, 78), "TTI %02d" % ceili(seconds) if seconds >= 0 else "VC %d" % see.closure(see.target), 16, 0)


func _warn() -> void:
	if panel.sink_warning:
		for s: int in [-1, 1]:
			_pen.line(Vector2(-96 * s, -96), Vector2(96 * s, 96))
		_dash(Vector2(0, -132), "PULL UP", 27)
		_pen.flush(self, LIGHT, 1, 4.6)
	elif see.warning > 1 and fposmod(see.now, .36) < .24:
		_dash(Vector2(0, -180), "MISSILE", 27)
		_pen.flush(self, LIGHT, 1, 4.6)


# --- Aside --------------------------------------------------------------------------------------

## What stays before the pilot who looks away from the nose: the bearing of the view, speed, height, the
## route, and an arrow to the target.
func _aside() -> void:
	var jet: Systems = see.systems
	draw_set_transform(ASIDE.get_center())
	_heading(rad_to_deg(course), -186, false)
	_pen.line(Vector2(-9, 0), Vector2(9, 0))
	_pen.line(Vector2(0, -9), Vector2(0, 9))
	_dash(Vector2(-206, 16), str(panel.speed_kt), 21, 1)
	_dash(Vector2(290, 16), str(panel.altitude_ft), 21, 1)
	for i in 2:
		_dash(Vector2(-290, 52 + i * 26), ["G", "A"][i], 15, 0)
		_dash(Vector2(-206, 52 + i * 26), "%.1f" % [jet.load, jet.alpha][i], 16, 1)
	_goal(Vector2(290, 120), 1)
	_arms(Vector2(-290, 122))
	_pen.flush(self, LIGHT, 1, 3.6)
	if see.target:
		var way := see.frame.transposed() * (see.target.place - see.position).normalized()
		var home := Basis.looking_at(gaze).transposed() * way
		var off := Vector2(home.x, -home.y)
		if home.z > -.95 and off.length() > .01:
			var out := off.normalized()
			_pen.line(out * 26, out * 84)
			_pen.path([out * 70 + out.orthogonal() * 10, out * 88, out * 70 - out.orthogonal() * 10])
			_dash(out * 112, str(roundi(rad_to_deg(acos(clampf(-home.z, -1, 1))))), 17)
			_pen.flush(self, LIGHT, 1, 3.8)


# --- Panel ----------------------------------------------------------------------------------------

func _standby() -> void:
	draw_set_transform(STANDBY.position)
	FlightPage.ball(self, _pen, see, Rect2(84, 26, 234, 300), 6.4)
	# Speed and height on tapes beside the ball.
	for side in 2:
		var box := Rect2(8 if side == 0 else 322, 26, 72, 300)
		draw_rect(box, Color("20262b"))
		var value: float = panel.speed_kt if side == 0 else panel.altitude_ft
		var step := 20.0 if side == 0 else 200.0
		for i in range(-3, 4):
			var mark := (roundf(value / step) + i) * step
			var y := box.get_center().y + (value - mark) / step * 48
			if mark < 0 or absf(y - box.get_center().y) > 138:
				continue
			_pen.line(Vector2(box.end.x - 12 if side == 0 else box.position.x, y), Vector2(box.end.x if side == 0 else box.position.x + 12, y))
			if absf(y - box.get_center().y) > 25:
				_dash(Vector2(box.get_center().x + (-5 if side == 0 else 6), y), str(int(mark)), 13)
		_pen.flush(self, Signs.PALE, 1, 2.6)
		var read_ := Rect2(box.position.x + 1, box.get_center().y - 17, 70, 34)
		draw_rect(read_, Color.BLACK)
		_pen.box(read_)
		_dash(read_.get_center(), str(int(value)), 18 if value < 10000 else 15)
		_pen.flush(self, Signs.PALE, 1, 2.9)
	_dash(Vector2(44, 350), "KT", 13)
	_dash(Vector2(358, 350), "FT", 13)
	_dash(Vector2(200, 392), "%03d" % Signs.degrees(see.heading), 26)
	_pen.box(Rect2(158, 370, 84, 43))
	_dash(Vector2(44, 396), "%.1fG" % see.systems.load, 16)
	_dash(Vector2(358, 396), "M%.2f" % see.systems.mach, 16)
	_pen.flush(self, Signs.PALE, 1, 3)


func _brakes() -> void:
	draw_set_transform(BRAKES.position)
	_dash(BRAKES.size * .5, "%02d" % CHARGES, 62)
	_pen.flush(self, Color("52ff74"), 1, 9)
