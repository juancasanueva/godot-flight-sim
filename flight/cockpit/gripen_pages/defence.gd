extends "res://flight/cockpit/gripen_pages/signs.gd"
## EWS: who looks at the jet, by bearing and distance, and what is left to answer with.
const Faces := preload("res://flight/cockpit/viper_faces.gd")
const HUB := Vector2(256, 262)
const RIM := 188.0


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	for part: float in [.33, .67, 1.0]:
		pen.arc(HUB, RIM * part, 0, TAU, 72)
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		pen.line(HUB + way * RIM, HUB + way * (RIM - (14 if i % 9 == 0 else 8)))
	pen.flush(on, Color(WHITE, .7), 1, 2.2)
	for i in 4:
		pen.text(HUB + Vector2.UP.rotated(i * TAU / 4 - see.heading) * (RIM + 16) + Vector2(0, 7), "NESW"[i], 15, .5)
	pen.flush(on, WHITE, 1, 2.8)
	own(on, pen, HUB)
	for contact in see.contacts:
		_threat(on, pen, see, contact)
	Marks.plaque(on, Vector2(256, 36), ["NO THREAT", "TRACKED", "MISSILE"][see.warning], 20, [LIME, CAPTION, ALARM][see.warning], true)
	_stock(on, pen, see)


static func _threat(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact) -> void:
	if contact.kind not in [Picture.HOSTILE, Picture.MISSILE] or contact.speed <= 0:
		return
	var at := HUB + Faces.threat(contact) * RIM
	if contact.kind == Picture.MISSILE:
		if Marks.flash(see, .3):
			pen.line(at, HUB)
			pen.flush(on, Color(ALARM, .6), 1, 3)
			on.draw_circle(at, 13, ALARM, true, -1, true)
			Marks.print_dark(on, at + Vector2(0, 9), "M", 18, .5)
		return
	var ink := ALARM if contact.hunting else SUN
	pen.text(at + Vector2(0, 9), Faces.CODES.get(contact.label.get_slice(" ", 0), "U"), 18, .5)
	pen.path([at + Vector2(0, -26), at + Vector2(26, 0), at + Vector2(0, 26), at + Vector2(-26, 0)], true)
	if contact.hunting:
		pen.line(at, HUB)
	pen.flush(on, ink, 1, 3)


static func _stock(on: Control, pen: Stroke, see: Picture) -> void:
	var stocked := see.flares >= 0
	pen.line(Vector2(34, 484), Vector2(478, 484))
	pen.flush(on, WHITE, 1, 2.4)
	for item: Array in [["CHAFF", see.chaff if stocked else 160, 160], ["FLARE", see.flares if stocked else 80, 80], ["DECOY", 2, 2]]:
		var row := ["CHAFF", "FLARE", "DECOY"].find(item[0])
		var y := 522.0 + row * 36
		var few: bool = item[1] < 4 and row < 2
		pen.text(Vector2(40, y), item[0], 17)
		pen.text(Vector2(190, y), str(item[1]), 19, 1)
		pen.box(Rect2(210, y - 18, 268, 20))
		pen.flush(on, CAPTION if few else WHITE, 1, 2.8)
		on.draw_rect(Rect2(213, y - 15, 262 * clampf(item[1] / float(item[2]), 0, 1), 14), CAPTION if few else LIME)
	pen.text(Vector2(40, 634), "JAMMER", 17)
	pen.text(Vector2(210, 634), "RADIATING" if see.warning else "AUTO", 17)
	pen.flush(on, ALARM if see.warning else LIME, 1, 2.8)
