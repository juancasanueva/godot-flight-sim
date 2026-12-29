extends "res://flight/cockpit/viper_pages/map.gd"
## Colours and symbols of the Rafale's displays: green for what is well, amber for what is not in use
## or needs care, red for failures, magenta for what the pilot may set and blue for the menu.
const Systems := preload("res://flight/cockpit/rafale_systems.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const LIME := Color("22f03c")
const PAPER := Color("eef2ec")
const YELLOW := Color("f4ec2c")
const AQUA := Color("38e2f2")
const MENU := Color("2f9cff")
const MAGENTA := Color("ff3cf0")
const PURPLE := Color("b765ff")
const OCHRE := Color("b56a2c")
const EARTH := Color("6b3f1c")
const ALARM := Color("ff3a28")
const NIGHT := Color("04060a") # The empty glass.
const LEVELS := [ALARM, AMBER, PAPER] # Of a warning, a caution and an advisory.
const THICK := .135 # Of a letter, in shares of its height.
## Half of the jet seen from above, nose up, in units of half its length: the fuselage with the wing.
const HALF := [Vector2(0, -1), Vector2(.045, -.84), Vector2(.075, -.62), Vector2(.13, -.44), Vector2(.17, -.24), Vector2(.21, -.12),
	Vector2(.72, .48), Vector2(.72, .60), Vector2(.16, .70), Vector2(.13, .86), Vector2(0, .86)]
const FIN := [Vector2(.13, -.50), Vector2(.33, -.29), Vector2(.33, -.21), Vector2(.13, -.25)] # Its right canard.


## Words of one colour. `at` is the start, the middle or the end of their baseline.
static func say(on: Control, pen: Stroke, at: Vector2, words: String, height: float, color: Color, align := 0.0) -> void:
	pen.text(at, words, height, align)
	pen.flush(on, color, 1, maxf(1.8, height * THICK))


## Letters that lean with a turning scale. `at` is their middle.
static func turned(pen: Stroke, at: Vector2, words: String, height: float, turn: float) -> void:
	var unit := height / 6
	var start := -Stroke.width(words, height) * .5
	for i in words.length():
		var shape := Stroke._shape(words[i])
		var corner := Vector2(start + i * Stroke.ADVANCE * unit, -height * .5)
		for k in range(0, shape.size(), 2):
			pen.line(at + (corner + shape[k] * unit).rotated(turn), at + (corner + shape[k + 1] * unit).rotated(turn))


## Words in a frame on dark ground: green when what they name is in force.
static func key(on: Control, pen: Stroke, box: Rect2, words: String, lit: bool, height: float, ink := PAPER) -> void:
	on.draw_rect(box, Color(NIGHT, .82))
	pen.box(box)
	pen.flush(on, LIME if lit else Color(ink, .34), 1, 2.2)
	say(on, pen, box.get_center() + Vector2(0, height * .5), words, height, LIME if lit else ink, .5)


## Four points: what the sensors have found.
static func star(on: Control, at: Vector2, size: float, color: Color) -> void:
	var shape := PackedVector2Array()
	for i in 8:
		shape.append(at + Vector2.UP.rotated(i * TAU / 8) * size * (1.0 if i % 2 == 0 else .36))
	on.draw_colored_polygon(shape, color)


static func outline(half: Array, at: Vector2, size: float) -> PackedVector2Array:
	var shape := PackedVector2Array()
	for point: Vector2 in half:
		shape.append(at + point * size)
	for i in range(half.size() - 1, 0, -1):
		if half[i].x > 0:
			shape.append(at + half[i] * Vector2(-size, size))
	return shape


## The own jet on a map: a small triangle with its line of flight.
static func own(on: Control, pen: Stroke, at: Vector2, size: float) -> void:
	pen.path([at + Vector2(0, -size * .6), at + Vector2(size * .55, size), at + Vector2(-size * .55, size)], true)
	pen.line(at + Vector2(0, -size * .6), at + Vector2(0, -size * 2.6))
	pen.flush(on, LIME, 1, 3)


## Dots along a line.
static func dotted(pen: Stroke, from: Vector2, to: Vector2, step := 11.0, share := .42) -> void:
	var way := to - from
	for i in int(way.length() / step):
		var at := from + way.normalized() * i * step
		pen.line(at, at + way.normalized() * step * share)


static func ground_speed(see: Picture) -> int:
	return roundi(see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384)


## Flash with this period, on for two thirds of it.
static func flash(see: Picture, period := .45) -> bool:
	return fposmod(see.now, period) < period * .66


static func level(contact: Picture.Contact) -> String:
	return "%03d" % maxi(0, roundi(contact.place.y * .0328084))


## A contact is yellow until the pilot knows better.
static func shade(contact: Picture.Contact) -> Color:
	if contact.locked or contact.hunting or contact.kind == Picture.MISSILE:
		return ALARM
	return {Picture.ALLY: LIME, Picture.HOSTILE: ALARM, Picture.SURFACE: AMBER}.get(contact.kind, YELLOW)


## Name and place of the airfields and the carrier.
static func fields(see: Picture) -> Dictionary:
	var named := see.nav.places()
	var found := {}
	var starts := see.nav.runways().map(func(strip) -> Vector2: return strip[0])
	for title: String in named:
		if title == "CV" or named[title] in starts:
			found[title] = named[title]
	return found


## The nearest of them, as [name, place], or an empty list.
static func home(see: Picture) -> Array:
	var here := Vector2(see.position.x, see.position.z)
	var best := []
	var found := fields(see)
	for title: String in found:
		if best.is_empty() or here.distance_to(found[title]) < here.distance_to(best[1]):
			best = [title, found[title]]
	return best


static func bearing(see: Picture, to: Vector2) -> float:
	var line := to - Vector2(see.position.x, see.position.z)
	return atan2(line.x, -line.y)


## Clock time after some seconds of flight.
static func clock(hour: float, later := 0.0) -> String:
	var seconds := roundi(hour * 3600 + later) % 86400
	return "%02d:%02d:%02d" % [seconds / 3600, seconds / 60 % 60, seconds % 60]


## Seconds to a point at the present speed.
static func time_to(see: Picture, to: Vector2) -> float:
	return to.distance_to(Vector2(see.position.x, see.position.z)) / maxf(see.speed, 30)
