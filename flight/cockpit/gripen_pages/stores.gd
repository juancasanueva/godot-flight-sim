extends "res://flight/cockpit/gripen_pages/signs.gd"
## WPN: the jet from above with a missile at each station that still holds one, and the list below.
const MID := Vector2(256, 226)
const LONG := 200.0 # Half the length of the jet.
## Stations of the right wing, as shares of LONG. The left ones are their mirror image.
const PLACES := {"AIM9X": Vector2(.60, .58), "AIM120": Vector2(.43, .46), "AGM65": Vector2(.29, .34)}
const TITLES := {"GUN": "BK 27", "AIM9X": "IR SHORT", "AIM120": "BVR LONG", "AGM65": "TV GROUND", "GBU24": "GBU GROUND", "AGM88": "AGM RADAR"}


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var shape := Marks.outline(HALF, MID, 0, LONG)
	on.draw_colored_polygon(shape, Color(WHITE, .10))
	pen.path(shape, true)
	pen.path([MID + Vector2(-9, -140), MID + Vector2(0, -164), MID + Vector2(9, -140), MID + Vector2(0, -104)], true)
	pen.line(MID + Vector2(0, 74), MID + Vector2(0, 178))
	pen.flush(on, WHITE, 1, 2.6)
	var live: bool = see.nav.armed
	var row := 0
	for item in see.weapons:
		if PLACES.has(Picture.rack(item.code)):
			for side in 2:
				_missile(on, pen, MID + PLACES[Picture.rack(item.code)] * Vector2(side * 2 - 1, 1) * LONG, item, Racks.on_wing(item.count, side) if item.carried else 0)
		_line(on, pen, 478 + row * 34, item, live)
		row += 1
	Marks.plaque(on, Vector2(416, 40), "LIVE" if live else "SAFE", 20, ALARM if live else LIME, true)
	if see.impact() >= 0:
		Marks.plaque(on, Vector2(96, 40), "TTI %02d" % ceili(see.impact()), 18, ALARM, true)
	elif see.shoot and Marks.flash(see):
		Marks.plaque(on, Vector2(96, 40), "SHOOT", 18, LIME, true)
	if see.reach > 0:
		pen.text(Vector2(40, 650), "MAX RANGE", 15)
		pen.text(Vector2(472, 650), range_text(see.reach) + " KM", 17, 1)
		pen.flush(on, WHITE, 1, 2.8)


static func _line(on: Control, pen: Stroke, y: float, item: Dictionary, live: bool) -> void:
	var empty: bool = item.count == 0 or not item.carried
	var words := "---" if empty else (str(item.count) if item.count >= 0 else (str(GUN) if item.code == "GUN" else "4"))
	if item.selected:
		on.draw_rect(Rect2(34, y - 23, 444, 30), ALARM.darkened(.35) if live else Color(WHITE, .22))
	pen.text(Vector2(42, y), TITLES.get(item.code, item.name), 17)
	pen.text(Vector2(300, y), item.name, 15, .5)
	pen.text(Vector2(470, y), words, 18, 1)
	pen.flush(on, CAPTION if empty else WHITE, 1, 2.8)


static func _missile(on: Control, pen: Stroke, at: Vector2, item: Dictionary, left: int) -> void:
	if left == 0:
		pen.line(at + Vector2(-5, 0), at + Vector2(5, 0))
		pen.flush(on, Color(WHITE, .4), 1, 2.4)
		return
	var body := PackedVector2Array([at + Vector2(-4, 30), at + Vector2(-4, -26), at + Vector2(0, -36), at + Vector2(4, -26), at + Vector2(4, 30)])
	on.draw_colored_polygon(body, SUN if item.selected else NIGHT)
	pen.path(body, true)
	for side: int in [-1, 1]:
		pen.path([at + Vector2(side * 4, 14), at + Vector2(side * 13, 30), at + Vector2(side * 4, 30)])
	if left > 1:
		pen.text(at + Vector2(0, 52), "X%d" % left, 14, .5)
	pen.flush(on, SUN if item.selected else WHITE, 1, 2.4)
