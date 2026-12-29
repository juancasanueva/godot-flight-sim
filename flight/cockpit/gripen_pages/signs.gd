extends "res://flight/cockpit/viper_pages/map.gd"
## Colours, dials and symbols of the Gripen's tall displays, 512 by 688 pixels.
const Systems := preload("res://flight/cockpit/gripen_systems.gd")
const Marks := preload("res://flight/cockpit/typhoon_pages/signs.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const Racks := preload("res://flight/cockpit/hornet_pages/racks.gd")
const TALL := 688.0
const MARGIN := 28.0 # Black strip at each side for the words of the keys.
const SKY := Color("5a53b0")
const EARTH := Color("a05a47")
const AQUA := Color("25d3d6") # The route, and the horizon across a map.
const LIME := Color("3bee5c")
const SUN := Color("f4dd27")
const ALARM := Color("ff3b28")
const CAPTION := Color("f59a2c") # Behind black words.
const GROUND := Color("58595a") # Radar picture without an echo.
const NIGHT := Color("030405") # The empty glass.
const GUN := 120 # Rounds of the BK 27.
## Half of the jet seen from above, nose up, in units of half its length.
const HALF := [Vector2(0, -1), Vector2(.045, -.86), Vector2(.085, -.62), Vector2(.10, -.44), Vector2(.17, -.38), Vector2(.35, -.22), Vector2(.36, -.15),
	Vector2(.19, -.12), Vector2(.20, -.04), Vector2(.58, .56), Vector2(.60, .74), Vector2(.52, .72), Vector2(.16, .76), Vector2(.13, .92), Vector2(0, .94)]
## Where the hand of a dial points: readings and degrees from the foot of the dial, clockwise.
const RPM_SCALE := [[0, 0], [60, 90], [90, 185], [110, 270]]
const RPM_LIMIT := 103.5 # The red marks.
const HEAT_LIMIT := 910.0
const HEAT_SCALE := [[0, 0], [320, 92], [480, 125], [680, 190], [900, 243], [1000, 270]]


static func read(points: Array, value: float) -> float:
	for i in range(1, points.size()):
		if value <= points[i][0]:
			return remap(maxf(value, points[0][0]), points[i - 1][0], points[i][0], points[i - 1][1], points[i][1])
	return points[-1][1]


## Letters one below the other beside a key, in a frame when the key is in force.
static func column(pen: Stroke, at: Vector2, word: String, framed: bool) -> void:
	const PITCH := 14.0
	var top := at.y - (word.length() - 1) * PITCH * .5
	for i in word.length():
		pen.text(Vector2(at.x, top + i * PITCH + 5), word[i], 11, .5)
	if framed:
		pen.box(Rect2(at.x - 9, top - 9, 18, word.length() * PITCH + 4))


static func clock(see: Picture) -> String:
	return "%02d.%02d.%02d" % [int(see.hour), int(see.hour * 60) % 60, int(see.hour * 3600) % 60]


static func thousands(feet: float) -> String:
	return "%.1f" % (feet / 1000) if absf(feet) < 10000 else str(roundi(feet / 1000))


## A round scale with figures inside; zero lies at its foot. `far` is how many of them it has.
static func ring(on: Control, pen: Stroke, at: Vector2, radius: float, figures: Array, unit: float, value: float, hub: float) -> void:
	pen.arc(at, radius, 0, TAU, 64)
	for i in figures.size() * 2:
		var way := Vector2.DOWN.rotated(deg_to_rad(i * unit * .5))
		pen.line(at + way * radius, at + way * (radius - (9 if i % 2 == 0 else 6)))
	pen.flush(on, WHITE, 1, 2.4)
	for i in figures.size():
		var way := Vector2.DOWN.rotated(deg_to_rad(i * unit))
		if figures[i] != "":
			pen.text(at + way * (radius - 20) + Vector2(0, 7), figures[i], 14, .5)
	pen.flush(on, WHITE, 1, 2.6)
	var hand := Vector2.DOWN.rotated(deg_to_rad(value * unit))
	on.draw_line(at + hand * hub, at + hand * (radius - 7), WHITE, 6, true)
	if hub > 0:
		pen.arc(at, hub, 0, TAU, 40)
		pen.flush(on, WHITE, 1, 2.4)


static func speed_dial(on: Control, pen: Stroke, see: Picture, at: Vector2, radius: float) -> void:
	var knots: int = see.panel.speed_kt
	var fast := knots > 800 # Beyond the first scale, each figure stands for twice as much.
	var figures := []
	for i in 9:
		figures.append(str(i * (2 if fast else 1)) if i else "")
	ring(on, pen, at, radius, figures, 42.0, minf(knots / (200.0 if fast else 100.0), 8.2), radius * .39)
	pen.text(at + Vector2(0, -5), "V", 11, .5)
	pen.text(at + Vector2(0, 15), str(knots), 14, .5)
	pen.flush(on, WHITE, 1, 2.4)


static func height_dial(on: Control, pen: Stroke, see: Picture, at: Vector2, radius: float) -> void:
	var feet: int = see.panel.altitude_ft
	ring(on, pen, at, radius, ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"], 36.0, fposmod(feet, 1000) / 100.0, 0)
	on.draw_circle(at, radius * .46, NIGHT, true, -1, true)
	pen.text(at + Vector2(0, 10), str(floori(feet / 1000.0)), 20, .5)
	pen.flush(on, WHITE, 1, 3)


## The ball: sky and earth behind a round window, a line for every ten degrees, arrows that point
## back to the horizon, and the flight path marker.
static func ball(on: Control, pen: Stroke, see: Picture, at: Vector2, radius: float, unit: float, sky := SKY, earth := EARTH, arrow := NIGHT) -> void:
	var tilt := Vector2.RIGHT.rotated(see.panel.bank)
	var down := Vector2.DOWN.rotated(see.panel.bank)
	var level := rad_to_deg(see.panel.pitch) * unit
	on.draw_circle(at, radius, sky, true, -1, true)
	if level < radius:
		var half := acos(clampf(level / radius, -1, 1))
		var shape := PackedVector2Array()
		for i in 49:
			shape.append(at + down.rotated(lerpf(-half, half, i / 48.0)) * radius)
		on.draw_colored_polygon(shape, earth)
	for i in range(-9, 10):
		var off := level - i * 10 * unit
		if absf(off) > radius - 3:
			continue
		var reach := sqrt(radius * radius - off * off)
		pen.line(at + down * off - tilt * reach, at + down * off + tilt * reach)
	pen.flush(on, Color(WHITE, .62), 1, 1.8)
	# Three arrows between the lines of twenty degrees and those further down.
	for row in 5:
		var off := level + (13 + row * 20) * unit
		for i in 3:
			var foot := at + down * off + tilt * (i - 1) * radius * (.52 if row % 2 == 0 else .38)
			if foot.distance_to(at) > radius * .84:
				continue
			var size := radius * .15
			on.draw_colored_polygon([foot - down * size, foot + tilt * size * .62, foot - tilt * size * .62], arrow)
			on.draw_line(foot, foot + down * size, arrow, size * .32, true)
	# Headings along the horizon.
	if absf(level) < radius - 26:
		for i in 12:
			var x := rad_to_deg(wrapf(i * TAU / 12 - see.heading, -PI, PI)) * unit
			if absf(x) > sqrt(radius * radius - level * level) - 20:
				continue
			var spot := at + down * level + tilt * x
			pen.line(spot, spot - down * 6)
			pen.text(spot + Vector2(0, -8), "NESW"[i / 3] if i % 3 == 0 else "%02d" % (i * 3), 12, .5)
	pen.flush(on, WHITE, 1, 2.3)
	var drift := Vector2(rad_to_deg(atan2(see.path.x, -see.path.z)), -rad_to_deg(asin(clampf(see.path.y, -1, 1)))) * unit
	var marker := at + drift.limit_length(radius - 24)
	pen.arc(marker, 7, 0, TAU, 20)
	pen.line(marker + Vector2(-22, 0), marker + Vector2(-7, 0))
	pen.line(marker + Vector2(7, 0), marker + Vector2(22, 0))
	pen.line(marker + Vector2(0, 7), marker + Vector2(0, 17))
	pen.flush(on, LIME, 1, 2.8)


## Scale of the bank angle around the ball, with a pointer that hangs from the top.
static func banks(on: Control, pen: Stroke, see: Picture, at: Vector2, radius: float) -> void:
	for turn: int in [-90, -60, -45, -30, -20, -10, 10, 20, 30, 45, 60, 90]:
		var way := Vector2.UP.rotated(deg_to_rad(turn))
		pen.line(at + way * (radius + 1), at + way * (radius + (10 if turn % 30 == 0 else 6)))
	pen.path([at + Vector2(-7, -radius - 13), at + Vector2(0, -radius - 1), at + Vector2(7, -radius - 13)])
	var way := Vector2.UP.rotated(see.panel.bank)
	pen.path([at + way * (radius - 1), at + way * (radius - 13) + way.orthogonal() * 7, at + way * (radius - 13) - way.orthogonal() * 7], true)
	pen.flush(on, WHITE, 1, 2.4)


## The horizon across a tactical picture, so that the pilot never loses the attitude.
static func horizon(on: Control, pen: Stroke, see: Picture, at: Vector2, half: float) -> void:
	var middle := at + Vector2(0, clampf(rad_to_deg(see.panel.pitch) * 3, -110, 110))
	var way := Vector2.RIGHT.rotated(see.panel.bank)
	var reach := half / maxf(absf(way.x), .2)
	pen.line(middle - way * minf(reach, half * 1.3), middle - way * 9)
	pen.line(middle + way * 9, middle + way * minf(reach, half * 1.3))
	pen.arc(middle, 9, 0, TAU, 20)
	pen.line(middle + Vector2(0, 9), middle + Vector2(0, 22))
	pen.text(middle + way * 92 + Vector2(0, -7), "A " + thousands(see.panel.altitude_ft), 14)
	pen.flush(on, AQUA, 1, 2.6)


## Time to a point at the present speed, as minutes and seconds.
static func lasts(see: Picture, metres: float) -> String:
	var seconds := int(minf(metres / maxf(see.speed, 1), 35999))
	return "%02d.%02d.%02d" % [seconds / 3600, seconds / 60 % 60, seconds % 60]


## Name of the point that the route leads to and how far it is, or empty words.
static func steering(see: Picture) -> Array[String]:
	if see.nav.guidance == "" or see.nav.route.is_empty():
		return ["", "", ""]
	var away := Vector2(see.position.x, see.position.z).distance_to(see.nav.route[0])
	return [see.nav.guidance.get_slice(" ", 0), range_text(away), lasts(see, away)]


## A contact on a map: a dart with a line ahead of it, by its speed.
static func track(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact, at: Vector2) -> void:
	var turn := contact.course - see.heading
	var way := Vector2.UP.rotated(turn)
	var ahead := at + way * (20 + minf(contact.speed * .07, 26))
	match contact.kind:
		Picture.MISSILE:
			if Marks.flash(see, .3):
				aircraft(on, at, turn, 13, ALARM)
		Picture.TRAFFIC:
			pen.arc(at, 5, 0, TAU, 12)
			pen.line(at + way * 5, at + way * 15)
			pen.flush(on, Color(WHITE, .85), 1, 2.2)
		Picture.SURFACE:
			pen.box(Rect2(at - Vector2.ONE * 7, Vector2.ONE * 14))
			pen.line(at - Vector2(7, 7), at + Vector2(7, 7))
			pen.flush(on, ALARM if contact.locked else SUN, 1, 2.6)
		Picture.ALLY:
			pen.arc(at, 9, 0, TAU, 18)
			pen.line(at + way * 9, ahead)
			pen.flush(on, LIME, 1, 2.8)
		_:
			var ink := ALARM if contact.locked or contact.hunting else SUN
			on.draw_colored_polygon([at + way * 12, at - way * 9 + way.orthogonal() * 9, at - way * 9 - way.orthogonal() * 9], ink)
			pen.line(at + way * 12, ahead)
			pen.arc(ahead, 2, 0, TAU, 6)
			pen.flush(on, ink, 1, 2.4)
	if contact.locked:
		pen.arc(at, 19, 0, TAU, 28)
		pen.text(at + Vector2(24, -2), contact.label.get_slice(" ", 0), 13)
		pen.text(at + Vector2(24, 16), thousands(contact.place.y * 3.28084), 13)
		pen.flush(on, WHITE, 1, 2.5)


static func own(on: Control, pen: Stroke, at: Vector2) -> void:
	pen.path([at + Vector2(0, -15), at + Vector2(9, 11), at + Vector2(-9, 11)], true)
	pen.line(at + Vector2(0, -15), at + Vector2(0, -26))
	pen.flush(on, LIME, 1, 3)


## What the pages call each weapon.
static func short_name(code: String) -> String:
	return {"AIM120": "BVR", "AIM9X": "IR", "AGM65": "TV", "GUN": "GUN"}.get(code, code.left(3))
