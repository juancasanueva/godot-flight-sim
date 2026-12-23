extends "res://flight/cockpit/viper_pages/look.gd"
## VDI: a lit sky over a darker ground plane, the aircraft, headings and steering.
const Faces := preload("res://flight/cockpit/tomcat_faces.gd")
const MIDDLE := Vector2(256, 262)
const DEGREE := 4.2 # Pixels of pitch.
const FAR := 760.0 # Beyond the corners at any bank.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	_world(on, pen, see)
	_steering(on, pen, see)
	_headings(on, pen, see)
	# The aircraft never moves.
	for s in [-1, 1]:
		pen.line(MIDDLE + Vector2(s * 214, 0), MIDDLE + Vector2(s * 156, 0))
		pen.path([MIDDLE + Vector2(s * 88, 0), MIDDLE + Vector2(s * 34, 0), MIDDLE + Vector2(s * 34, 16)])
	pen.flush(on, WHITE, 1, 7)
	on.draw_circle(MIDDLE, 5, WHITE, true, -1, true)
	if see.panel.sink_warning and fposmod(see.now, .5) < .34:
		tab(on, Vector2(256, 372), "PULL UP", 34, WHITE)


static func _world(on: Control, pen: Stroke, see: Picture) -> void:
	on.draw_set_transform(MIDDLE, see.panel.bank)
	var level := rad_to_deg(see.panel.pitch) * DEGREE
	_band(on, level - FAR * 1.4, level - 230, .40, .46)
	_band(on, level - 230, level, .46, .66)
	_band(on, level, level + 160, .30, .20)
	_band(on, level + 160, level + FAR * 1.4, .20, .16)
	_fields(on, see, level)
	on.draw_rect(Rect2(-FAR, level - 4, FAR * 2, 8), BACK)
	for i in range(-9, 10):
		var y := level - i * 10 * DEGREE
		if i == 0 or absf(y) > 205:
			continue
		var numbered := i % 3 == 0
		for s in [-1, 1]:
			if numbered:
				pen.line(Vector2(s * 34, y), Vector2(s * 92, y))
			else:
				pen.line(Vector2(0, y), Vector2(s * 34, y))
		if numbered:
			pen.text(Vector2(8, y + 13), str(absi(i)), 26, .5)
			pen.line(Vector2(-22, y), Vector2(-8, y))
			if i > 0:
				pen.line(Vector2(-15, y - 7), Vector2(-15, y + 7))
		pen.flush(on, WHITE, 1, 4.6 if numbered else 2.8)
	# Bank scale around the lower edge and its pointer.
	on.draw_set_transform(MIDDLE)
	for at in [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]:
		var way := Vector2.DOWN.rotated(deg_to_rad(at))
		on.draw_line(way * (212 if at % 30 == 0 else 222), way * 268, BACK, 7, true)
	var low := Vector2.DOWN.rotated(see.panel.bank)
	pen.line(low * 200, low * 244)
	pen.flush(on, WHITE, 1, 8)
	on.draw_set_transform(Vector2.ZERO)


static func _band(on: Control, top: float, bottom: float, first: float, last: float) -> void:
	var a := Color(GREEN, first)
	var b := Color(GREEN, last)
	on.draw_polygon([Vector2(-FAR, top), Vector2(FAR, top), Vector2(FAR, bottom), Vector2(-FAR, bottom)], [a, a, b, b])


# Dark fields on the ground run toward the jet as it flies.
static func _fields(on: Control, see: Picture, level: float) -> void:
	var ahead := Vector2(sin(see.heading), -cos(see.heading))
	var run := Vector2(see.position.x, see.position.z).dot(ahead) / 700
	for row in range(0, 6):
		var near := row - fposmod(run, 1) + .45
		var parity := posmod(row + floori(run), 2)
		if near < .3:
			continue
		var a := 78 / near
		var b := 78 / (near + .32)
		for column in range(-3, 4):
			var x := (column + .5 * parity) * 2.6
			on.draw_colored_polygon([Vector2((x - .5) * a, level + a), Vector2((x + .5) * a, level + a),
				Vector2((x + .5) * b, level + b), Vector2((x - .5) * b, level + b)], Color(BACK, .55))


static func _headings(on: Control, pen: Stroke, see: Picture) -> void:
	const Y := 24.0
	var hdg := rad_to_deg(see.heading)
	var first := floori(hdg / 5) - 7
	for i in 16:
		var mark := (first + i) * 5
		var x := 256 + (mark - hdg) * 5.2
		if absf(x - 256) > 178:
			continue
		pen.line(Vector2(x, Y), Vector2(x, Y + (18 if mark % 10 == 0 else 11)))
		if mark % 10 == 0:
			pen.text(Vector2(x, Y + 48), str(posmod(mark, 360) / 10), 22, .5)
	pen.flush(on, WHITE, 1, 4)
	on.draw_colored_polygon([Vector2(256, 80), Vector2(246, 98), Vector2(266, 98)], WHITE)


# To the next steerpoint, down the glide path, or to the target.
static func _steering(on: Control, pen: Stroke, see: Picture) -> void:
	if Faces.mode(see) in ["AA", "AG"]:
		if see.target:
			_target(on, pen, see)
		return
	if see.nav.route.is_empty():
		return
	var line := see.nav.route[0] - Vector2(see.position.x, see.position.z)
	var off := rad_to_deg(wrapf(atan2(line.x, -line.y) - see.heading, -PI, PI))
	var x := 256 + clampf(off * 6, -150, 150)
	if see.gear:
		var slope := rad_to_deg(atan2(see.panel.clearance_ft * .3048, maxf(line.length(), 300)))
		var y := MIDDLE.y + clampf((slope - 3) * 40, -110, 110)
		pen.line(Vector2(x, MIDDLE.y - 112), Vector2(x, MIDDLE.y + 112))
		pen.line(Vector2(146, y), Vector2(366, y))
	else:
		pen.line(Vector2(x, MIDDLE.y - 96), Vector2(x, MIDDLE.y - 24))
		pen.path([Vector2(x - 12, MIDDLE.y - 78), Vector2(x, MIDDLE.y - 98), Vector2(x + 12, MIDDLE.y - 78)])
	pen.flush(on, WHITE, 1, 5.5)


static func _target(on: Control, pen: Stroke, see: Picture) -> void:
	var way := (see.frame.transposed() * (see.target.place - see.position)).normalized()
	var off := Vector2(atan2(way.x, -way.z), -asin(clampf(way.y, -1, 1))) * rad_to_deg(1) * 5
	var at := MIDDLE + off.limit_length(176)
	pen.path([at + Vector2(0, -17), at + Vector2(17, 0), at + Vector2(0, 17), at + Vector2(-17, 0)], true)
	if see.reach > 0:
		var close := clampf(1 - see.target.distance / see.reach, 0, 1)
		pen.arc(MIDDLE, lerpf(64, 128, close), 0, TAU, 48)
		# Range at the right against the reach of the missile.
		var most := maxf(see.reach * 1.25, see.target.distance)
		pen.line(Vector2(474, 160), Vector2(474, 380))
		for share in [see.reach / most, 0.0]:
			pen.line(Vector2(460, 380 - share * 220), Vector2(488, 380 - share * 220))
		var y := 380 - see.target.distance / most * 220
		pen.path([Vector2(452, y - 11), Vector2(470, y), Vector2(452, y + 11)])
	pen.flush(on, WHITE, 1, 4.6)
	if see.shoot and fposmod(see.now, .4) < .26:
		tab(on, Vector2(256, 418), "IN RNG", 28, WHITE)
