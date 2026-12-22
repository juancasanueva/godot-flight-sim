extends RefCounted
## Colours, frame and small symbols shared by every F-16 display page.
## Pages are 512 pixels square and appear about a quarter of that size on screen,
## so readings that matter in flight are at least 26 pixels high.
const Stroke := preload("res://flight/gunnery/stroke.gd")
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const SIZE := 512.0
const GREEN := Color("5dff86")
const CYAN := Color("62dcff")
const WHITE := Color("f2fff6")
const AMBER := Color("ffc23d")
const RED := Color("ff4a38")
const PINK := Color("ff8df0")
const DIM := Color("2f8a5a")
const BACK := Color("020906")
const KEYS := 82.4 # Distance between the pushbuttons on the bezel.


static func degrees(radians: float) -> int:
	return posmod(roundi(rad_to_deg(radians)), 360)


static func range_text(metres: float) -> String:
	return "%.1f" % (metres / 1000) if metres < 20000 else str(roundi(metres / 1000))


## A label in the colour of a lit pushbutton: black on a filled box.
static func tab(on: Control, centre: Vector2, words: String, height: float, color: Color) -> void:
	var pen := Stroke.new()
	var room := Vector2(Stroke.width(words, height) + 16, height + 14)
	on.draw_rect(Rect2(centre - room * .5, room), color)
	pen.text(centre + Vector2(0, height * .5), words, height, .5)
	pen.flush(on, BACK, 1, 3)


static func aircraft(on: Control, at: Vector2, turn: float, size: float, color: Color) -> void:
	var shape := PackedVector2Array()
	for corner in [Vector2(0, -1), Vector2(.68, .8), Vector2(0, .42), Vector2(-.68, .8)]:
		shape.append(at + corner.rotated(turn) * size)
	on.draw_colored_polygon(shape, color)


static func tint(contact: Picture.Contact) -> Color:
	if contact.locked:
		return RED
	return [DIM.lightened(.25), CYAN, AMBER, AMBER, RED][contact.kind]


## A dial of 270 degrees that opens at the lower left.
static func dial(on: Control, pen: Stroke, centre: Vector2, radius: float, title: String, value: String, share: float, red: float) -> void:
	const FROM := PI * .75
	const SPAN := PI * 1.5
	share = clampf(share, 0, 1)
	var color := RED if share > red else GREEN
	on.draw_arc(centre, radius, FROM, FROM + SPAN * red, 40, Color(GREEN, .22), 9, true)
	on.draw_arc(centre, radius, FROM + SPAN * red, FROM + SPAN, 12, Color(RED, .45), 9, true)
	on.draw_arc(centre, radius, FROM, FROM + SPAN * share, 40, color, 9, true)
	var way := Vector2.from_angle(FROM + SPAN * share)
	on.draw_line(centre + way * radius * .62, centre + way * (radius + 8), WHITE, 4, true)
	pen.text(centre + Vector2(0, 10), value, 25, .5)
	pen.flush(on, WHITE if share <= red else RED, 1, 3)
	pen.text(centre + Vector2(0, radius * .98), title, 16, .5)
	pen.flush(on, GREEN, 1, 2.2)
