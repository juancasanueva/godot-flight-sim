extends "res://flight/cockpit/viper_pages/look.gd"
## What the pages of the radar display share: the fan of the antenna with its marks, the level bar
## around the sign of the jet, and the heading along the lower edge.
const APEX := Vector2(256, 412)
const RADIUS := 350.0
const SCAN := PI / 3 # Half of what the antenna covers.
const LEVEL := Vector2(256, 236) # The sign of the jet.
const PITCH := 3.0 # Pixels of the level bar per degree.
const COMPASS := 452.0 # Height of the heading marks,
const DEGREE := 4.4 # and pixels per degree.


## Place in the fan of a point on the ground, or Vector2.INF outside it.
static func place(point: Vector2, see: Picture) -> Vector2:
	var off := (point - Vector2(see.position.x, see.position.z)).rotated(-see.heading) / (see.nav.km * 1000.0) * RADIUS
	return APEX + off if off.length() < RADIUS and absf(atan2(off.x, -off.y)) < SCAN else Vector2.INF


## The far edge, and dashes at 30 and 60 degrees that count the quarters of the range.
static func arcs(pen: Stroke) -> void:
	pen.arc(APEX, RADIUS, -PI / 2 - .57, -PI / 2 + .57, 48)
	pen.line(APEX + Vector2.UP * RADIUS, APEX + Vector2.UP * (RADIUS - 20))
	for s in [-1, 1]:
		var way := Vector2.UP.rotated(s * PI / 6)
		pen.line(APEX + way * RADIUS, APEX + way * (RADIUS - 14))
		for i in 3:
			var at: float = RADIUS * (i + 1) / 4
			pen.line(APEX + way * (at - 9), APEX + way * (at + 9))
			if i < 2:
				var side := Vector2.UP.rotated(s * PI / 3)
				pen.line(APEX + side * (at - 9), APEX + side * (at + 9))


## The jet as a bar with a fin, and the horizon that rolls behind it.
static func level(on: Control, pen: Stroke, see: Picture) -> void:
	pen.line(LEVEL + Vector2(-29, 0), LEVEL + Vector2(29, 0))
	pen.line(LEVEL, LEVEL + Vector2(0, -13))
	pen.flush(on, WHITE, 1, 4)
	var at := LEVEL + Vector2(0, clampf(rad_to_deg(see.panel.pitch) * PITCH, -90, 90))
	var way := Vector2.RIGHT.rotated(see.panel.bank)
	for s in [-1, 1]:
		pen.line(at + way * s * 34, at + way * s * 104)
	pen.flush(on, GREEN, 1, 3.4)


## Marks every ten degrees and a number every thirty; the triangle stands over the course to the next
## point, or at the edge where that lies.
static func compass(on: Control, pen: Stroke, see: Picture) -> void:
	var here := rad_to_deg(see.heading)
	var first := roundi(here / 10)
	for i in range(first - 5, first + 6):
		var x := 256 + (i * 10 - here) * DEGREE
		if absf(x - 256) > 200:
			continue
		var big := posmod(i, 3) == 0
		pen.line(Vector2(x, COMPASS - (18 if big else 9)), Vector2(x, COMPASS))
		if big:
			pen.text(Vector2(x, COMPASS + 25), "%02d" % posmod(i, 36), 18, .5)
	pen.path([Vector2(247, COMPASS + 16), Vector2(256, COMPASS + 2), Vector2(265, COMPASS + 16)], true)
	if not see.nav.route.is_empty():
		var x := 256 + clampf(rad_to_deg(wrapf(course(see, see.nav.route[0]) - see.heading, -PI, PI)) * DEGREE, -200, 200)
		pen.line(Vector2(x, COMPASS - 30), Vector2(x, COMPASS - 4))
		pen.path([Vector2(x - 7, COMPASS - 26), Vector2(x, COMPASS - 38), Vector2(x + 7, COMPASS - 26)])
	pen.flush(on, GREEN, 1, 3.2)


## Way to a point on the ground, clockwise from north.
static func course(see: Picture, point: Vector2) -> float:
	var line := point - Vector2(see.position.x, see.position.z)
	return atan2(line.x, -line.y)


## Range at the upper end, and speed and Mach number in the lower left corner.
static func figures(on: Control, pen: Stroke, see: Picture, mode: String) -> void:
	pen.text(Vector2(268, 94), str(see.nav.km), 20)
	pen.text(Vector2(492, 40), mode, 20, 1)
	pen.text(Vector2(24, 476), str(see.panel.speed_kt), 20)
	pen.text(Vector2(24, 502), "%.2f" % see.systems.mach, 18)
	pen.text(Vector2(492, 476), "%03d" % roundi(see.panel.altitude_ft / 100.0), 20, 1)
	pen.flush(on, GREEN, 1, 3.2)
