extends "res://flight/cockpit/viper_pages/look.gd"
## Colours, boxes and outlines of the jet that the Su-57 pages share.
const LIME := Color("37e070")
const LINE := Color("e6ebe9") # White lines and names on the right half of the wide display,
const CYAN_ := Color("35cfe0") # its titles,
const GRAY := Color("8f9a9c")
const YELLOW := Color("f0dc3a")
const ORANGE := Color("ff8a2c")
const NIGHT := Color("06090a") # and the empty glass.
## Half of the jet from above, in metres from the nose and the middle.
const ABOVE := [Vector2(0, 0), Vector2(.35, 1), Vector2(.8, 2.6), Vector2(1.05, 4.2), Vector2(1.3, 4.7), Vector2(2.2, 7.1), Vector2(2.5, 7.9),
	Vector2(7.05, 12.8), Vector2(7.05, 13.8), Vector2(6.8, 14.3), Vector2(4.5, 14.9), Vector2(3.2, 14.9), Vector2(3.3, 15.3), Vector2(5.3, 17.6), Vector2(5.3, 18.4),
	Vector2(3.4, 18.2), Vector2(2.45, 18), Vector2(2.3, 19.2), Vector2(1.2, 19.2), Vector2(1.05, 17.9), Vector2(.45, 18.1), Vector2(.3, 20.1), Vector2(0, 20.1)]
## Half of it from ahead, up positive: hump, wing and intake.
const AHEAD := [Vector2(0, 1.5), Vector2(.42, 1.3), Vector2(.62, .68), Vector2(1.3, .5), Vector2(2.2, .34), Vector2(7.05, .2), Vector2(7.05, .08), Vector2(2.5, -.12),
	Vector2(2.3, -1.15), Vector2(1.15, -1.25), Vector2(.95, -.42), Vector2(0, -.5)]
const FIN := [Vector2(2.2, .34), Vector2(3.35, 2.75), Vector2(3.6, 2.72), Vector2(2.75, .32)]
## Names of the stores by the code of the game.
const STORES := {"AIM9X": "R-74M2", "AIM120": "R-77M", "AGM65": "KH-38M", "GBU24": "KAB-500", "AGM88": "KH-58", "GUN": "9-A1"}


static func half(shape: Array, middle: Vector2, unit: float, side: int, up := 1.0) -> PackedVector2Array:
	var line := PackedVector2Array()
	for at: Vector2 in shape:
		line.append(middle + Vector2(at.x * side, at.y * up) * unit)
	return line


static func from_above(pen: Stroke, middle: Vector2, unit: float) -> void:
	for s in [-1, 1]:
		pen.path(half(ABOVE, middle - Vector2(0, 10.6 * unit), unit, s))
		pen.path(half([Vector2(.42, 3.2), Vector2(.5, 4.6), Vector2(0, 6.4)], middle - Vector2(0, 10.6 * unit), unit, s)) # Canopy,
		pen.path(half([Vector2(2.5, 14.4), Vector2(3.5, 17.2)], middle - Vector2(0, 10.6 * unit), unit, s)) # and fin.


static func from_ahead(pen: Stroke, middle: Vector2, unit: float) -> void:
	for s in [-1, 1]:
		pen.path(half(AHEAD, middle, unit, s, -1))
		pen.path(half(FIN, middle, unit, s, -1))
		pen.path(half([Vector2(1.25, -.4), Vector2(2.2, -.3)], middle, unit, s, -1))


## Words in a thin frame of their own colour.
static func framed(on: Control, pen: Stroke, box: Rect2, words: String, height: float, tone: Color, align := .5, thick := 2.6) -> void:
	pen.box(box)
	pen.flush(on, tone, 1, 1.9)
	var x := lerpf(box.position.x + 7, box.end.x - 7, align)
	pen.text(Vector2(x, box.get_center().y + height * .5), words, height, align)
	pen.flush(on, tone, 1, thick)


## How much of a store is left, as text.
static func left(item: Dictionary) -> String:
	if not item.carried:
		return "0"
	return str(item.count) if item.count >= 0 else ("150" if item.code == "GUN" else str({"AIM9X": 2, "AIM120": 4, "AGM65": 2}.get(item.code, 4)))


## The red frame of an alarm runs along the edge of the glass, clear of the words.
static func border(page: Control) -> void:
	page.alarm_frame = Rect2(Vector2.ZERO, page.area).grow(-3)


static func flash(see: Picture, period := .4) -> bool:
	return fposmod(see.now, period) < period * .64
