extends "res://flight/cockpit/viper_pages/map.gd"
## Colours and symbols of the F-22's displays: own ship white, friends green and cyan, enemies red.
const Systems := preload("res://flight/cockpit/raptor_systems.gd")
const BLUE := Color("5b74ff")
const VIOLET := Color("ff5ae6")
const YELLOW := Color("ffe04d")
const FILL := Color("36e3f5") # Fuel, and the sky of the standby display.
const NIGHT := Color("04060c") # The empty glass.
## Half of the jet seen from above, nose up, in units of half its length.
const HALF := [Vector2(0, -1), Vector2(.13, -.55), Vector2(.2, -.22), Vector2(.72, .32), Vector2(.72, .5), Vector2(.36, .56), Vector2(.5, .86),
	Vector2(.4, .96), Vector2(.12, .8), Vector2(0, .8)]
const DART := [Vector2(0, -1), Vector2(.16, -.2), Vector2(.8, .3), Vector2(.8, .46), Vector2(.18, .4), Vector2(.4, .9), Vector2(0, .74)]


static func outline(half: Array, at: Vector2, turn: float, size: float) -> PackedVector2Array:
	var shape := PackedVector2Array()
	for point: Vector2 in half:
		shape.append(at + point.rotated(turn) * size)
	for i in range(half.size() - 1, 0, -1):
		if half[i].x > 0:
			shape.append(at + (half[i] * Vector2(-1, 1)).rotated(turn) * size)
	return shape


static func own(on: Control, pen: Stroke, at: Vector2, size: float) -> void:
	pen.path(outline(HALF, at, 0, size), true)
	pen.flush(on, WHITE, 1, 2.8)


## A dial that opens at the upper left, where its reading stands.
static func gauge(on: Control, pen: Stroke, at: Vector2, radius: float, value: String, share: float, color := GREEN) -> void:
	const FROM := PI
	const SPAN := -PI * 1.42
	pen.arc(at, radius, FROM, FROM + SPAN, 40)
	for i in 4:
		var way := Vector2.from_angle(FROM + SPAN * i * .09)
		pen.line(at + way * radius, at + way * (radius + 6))
	pen.flush(on, color, 1, 3.4)
	var way := Vector2.from_angle(FROM + SPAN * clampf(share, 0, 1))
	pen.line(at, at + way * (radius - 2))
	pen.path([at + way * (radius - 11) + way.orthogonal() * 4, at + way * (radius - 2), at + way * (radius - 11) - way.orthogonal() * 4])
	pen.flush(on, color, 1, 2.6)
	pen.text(at + Vector2(-radius * .2, -radius * .28), value, 18, 1)
	pen.flush(on, color, 1, 3)


## Words on a dark block, so that they stand out from whatever lies below.
static func plaque(on: Control, at: Vector2, words: String, height: float, color := WHITE, framed := false) -> void:
	var pen := Stroke.new()
	var room := Vector2(Stroke.width(words, height) + 12, height + 10)
	on.draw_rect(Rect2(at - room * .5, room), Color(NIGHT, .92))
	pen.text(at + Vector2(0, height * .5), words, height, .5)
	if framed:
		pen.box(Rect2(at - room * .5, room))
	pen.flush(on, color, 1, 2.8)


## Flash with this period, on for two thirds of it.
static func flash(see: Picture, period := .45) -> bool:
	return fposmod(see.now, period) < period * .66
