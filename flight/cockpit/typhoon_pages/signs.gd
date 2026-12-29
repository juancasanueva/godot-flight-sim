extends "res://flight/cockpit/viper_pages/map.gd"
## Colours and symbols of the Typhoon's displays: white words, blue scales, amber captions.
const Systems := preload("res://flight/cockpit/typhoon_systems.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const BLUE := Color("1f35ff")
const TANK := Color("1420e0") # What a tank holds.
const SKY := Color("1a22dc")
const EARTH := Color("a3302a")
const LIME := Color("35ff4a")
const AQUA := Color("35dcf5")
const CAPTION := Color("f58a2c") # Behind black words.
const ALARM := Color("ff3a26")
const NIGHT := Color("030407") # The empty glass.
## Half of the jet seen from above, nose up, in units of half its length.
const HALF := [Vector2(0, -1), Vector2(.07, -.80), Vector2(.10, -.62), Vector2(.30, -.50), Vector2(.30, -.45), Vector2(.12, -.44), Vector2(.15, -.20),
	Vector2(.66, .60), Vector2(.68, .72), Vector2(.60, .76), Vector2(.18, .80), Vector2(.16, .95), Vector2(0, .95)]
const DART := [Vector2(0, -1), Vector2(.16, -.2), Vector2(.8, .3), Vector2(.8, .46), Vector2(.18, .4), Vector2(.4, .9), Vector2(0, .74)]


static func outline(half: Array, at: Vector2, turn: float, size: float) -> PackedVector2Array:
	var shape := PackedVector2Array()
	for point: Vector2 in half:
		shape.append(at + point.rotated(turn) * size)
	for i in range(half.size() - 1, 0, -1):
		if half[i].x > 0:
			shape.append(at + (half[i] * Vector2(-1, 1)).rotated(turn) * size)
	return shape


## The jet on a map: a slim triangle with its line of flight.
static func own(on: Control, pen: Stroke, at: Vector2, size := 17.0) -> void:
	pen.path([at + Vector2(0, -size), at + Vector2(size * .52, size), at + Vector2(-size * .52, size)], true)
	pen.line(at + Vector2(0, -size), at + Vector2(0, size))
	pen.flush(on, LIME, 1, 3)


## Black words on a filled box, from its left edge. Returns how wide it is.
static func caption(on: Control, at: Vector2, words: String, height: float, color := CAPTION, wide := 0.0) -> float:
	var room := maxf(wide, Stroke.width(words, height) + 12)
	on.draw_rect(Rect2(at - Vector2(0, height + 5), Vector2(room, height + 10)), color)
	print_dark(on, at + Vector2(6, 0), words, height)
	return room


## Words for a bright ground: no halo, which would light them up.
static func print_dark(on: Control, at: Vector2, words: String, height: float, align := 0.0, tone := NIGHT) -> void:
	at.x -= Stroke.width(words, height) * align
	at.y -= height
	var lines := PackedVector2Array()
	for letter in words:
		for point in Stroke._shape(letter):
			lines.append(at + point * height / 6)
		at.x += Stroke.ADVANCE * height / 6
	if not lines.is_empty():
		on.draw_multiline(lines, tone, 3.2, true)


## Words on a dark block, so that they stand out from whatever lies below.
static func plaque(on: Control, at: Vector2, words: String, height: float, color := WHITE, framed := false) -> void:
	var pen := Stroke.new()
	var room := Vector2(Stroke.width(words, height) + 12, height + 10)
	on.draw_rect(Rect2(at - room * .5, room), Color(NIGHT, .85))
	pen.text(at + Vector2(0, height * .5), words, height, .5)
	if framed:
		pen.box(Rect2(at - room * .5, room))
	pen.flush(on, color, 1, 2.8)


## Flash with this period, on for two thirds of it.
static func flash(see: Picture, period := .45) -> bool:
	return fposmod(see.now, period) < period * .66


static func ground_speed(see: Picture) -> int:
	return roundi(see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384)


## What the stores page and the head-up display call each weapon.
static func short_name(code: String) -> String:
	return {"AIM120": "MRAAM", "AIM9X": "SRAAM", "AGM65": "AGM", "GUN": "GUN"}.get(code, code.left(3))


## Words of a window key: those in force stand between two lines.
static func legend(on: Control, pen: Stroke, at: Vector2, words: Array, lit: int, height: float, color := LIME) -> void:
	for i in words.size():
		var y := at.y + (i - (words.size() - 1) * .5) * height * 1.75
		pen.text(Vector2(at.x, y + height * .5), words[i], height, .5)
		if i == lit:
			var half := maxf(Stroke.width(words[i], height), height * 3) * .5
			for side in [-1, 1]:
				pen.line(Vector2(at.x - half, y + side * height * .85), Vector2(at.x + half, y + side * height * .85))
	pen.flush(on, color, 1, height * .15)
