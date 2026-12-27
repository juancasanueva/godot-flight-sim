extends "res://flight/cockpit/viper_pages/map.gd"
## Colours and symbols of the YF-23's displays: teal sky, ochre ground, traffic in magenta.
## Everything that also goes on the flat screen of the pedestal stays between FRAME's edges.
const Systems := preload("res://flight/cockpit/widow_systems.gd")
const FRAME := Rect2(0, 64, 512, 383)
const SKY := Color("2b7f8c")
const EARTH := Color("8a6526")
const GOLD := Color("ffcf4a")
const MAGENTA := Color("ff62e2")
const ICE := Color("8fe6ff") # Fuel, and whatever moves.
const SCALE := 5.35 # Pixels for each foot of the jet.
## Half of the jet from above, in feet from its nose: the body with the wing, and one tail.
const BODY := [Vector2(0, 0), Vector2(1.7, 4.5), Vector2(3.1, 11), Vector2(4.2, 19), Vector2(5.4, 26.5), Vector2(7.2, 29.8), Vector2(21.8, 42.2), Vector2(21.8, 44.6),
	Vector2(9.4, 55), Vector2(8.2, 62.4), Vector2(5.4, 59.8), Vector2(2.6, 63.4), Vector2(0, 61)]
const TAIL := [Vector2(9.6, 50.4), Vector2(17.4, 59), Vector2(17.4, 61), Vector2(11, 66.4)]
const CABIN := [Vector2(0, 9.4), Vector2(1.5, 11.6), Vector2(1.8, 15), Vector2(1.1, 20), Vector2(0, 22.4)]


## A point of the jet, given in feet to the right of its middle and behind its nose.
static func spot(foot: Vector2, nose: Vector2, side := 1) -> Vector2:
	return nose + foot * Vector2(side, 1) * SCALE


static func jet_above(on: Control, pen: Stroke, nose: Vector2, color := GREEN) -> void:
	for side in [-1, 1]:
		pen.path(BODY.map(func(foot: Vector2) -> Vector2: return spot(foot, nose, side)))
		pen.path(TAIL.map(func(foot: Vector2) -> Vector2: return spot(foot, nose, side)), true)
	pen.flush(on, color, 1, 2.8)
	for side in [-1, 1]:
		pen.path(CABIN.map(func(foot: Vector2) -> Vector2: return spot(foot, nose, side)))
	pen.flush(on, Color(color, .6), 1, 2.2)


## Name at the left, reading at the right.
static func entry(on: Control, pen: Stroke, at: Vector2, wide: float, title: String, value: String, color := WHITE) -> void:
	pen.text(at, title, 17)
	pen.flush(on, GREEN, 1, 2.6)
	pen.text(at + Vector2(wide, 0), value, 21, 1)
	pen.flush(on, color, 1, 3)


## Words on a dark block, so that they stand out from whatever lies below.
static func plaque(on: Control, at: Vector2, words: String, height: float, color := WHITE, framed := false) -> void:
	var pen := Stroke.new()
	var room := Vector2(Stroke.width(words, height) + 14, height + 12)
	on.draw_rect(Rect2(at - room * .5, room), Color(BACK, .92))
	pen.text(at + Vector2(0, height * .5), words, height, .5)
	if framed:
		pen.box(Rect2(at - room * .5, room))
	pen.flush(on, color, 1, 2.8)
