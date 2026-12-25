extends "res://flight/cockpit/typhoon_pages/signs.gd"
## DASS: who looks at the jet, from where, and what the aids in the wing tips have left.
const Faces := preload("res://flight/cockpit/viper_faces.gd")
const MID := Vector2(256, 252)
const RIM := 162.0


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	for part in [1.0, .55]:
		pen.arc(MID, RIM * part, 0, TAU, 80)
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		pen.line(MID + way * RIM, MID + way * (RIM + (12 if i % 3 == 0 else 6)))
	pen.flush(on, BLUE, 1, 2.8)
	for i in 4:
		pen.text(MID + Vector2.UP.rotated(i * TAU / 4 - see.heading) * (RIM + 27) + Vector2(0, 8), "NESW"[i], 17, .5)
	pen.path(outline(HALF, MID, 0, 40), true)
	pen.flush(on, WHITE, 1, 2.8)
	var seen := false
	for contact in see.contacts:
		if contact.kind == Picture.MISSILE or contact.kind == Picture.HOSTILE and contact.speed > 0:
			seen = seen or contact.hunting or contact.kind == Picture.MISSILE
			_threat(on, pen, see, contact)
	caption(on, Vector2(14, 34), ["NO THREAT", "TRACKED", "MISSILE"][see.warning], 18, [LIME, CAPTION, ALARM][see.warning])
	var stocked := see.flares >= 0
	for row in [["CHAFF", see.chaff if stocked else 212, 32], ["FLARE", see.flares if stocked else 172, 58], ["DECOY", 2, 84]]:
		pen.text(Vector2(352, row[2]), row[0], 17)
		pen.text(Vector2(498, row[2]), str(row[1]), 17, 1)
		pen.flush(on, AMBER if row[1] < 4 and row[2] < 84 else WHITE, 1, 2.8)
	# The four aids: missile warner, laser warner, receivers and jammer.
	var state := ["ACT" if see.warning > 1 else "SRCH", "SRCH", "TRK" if see.warning else "SRCH", "JAM" if seen else "STBY"]
	for i in 4:
		var at := Vector2(76 + i * 120, 470)
		pen.box(Rect2(at - Vector2(50, 22), Vector2(100, 50)))
		pen.text(at + Vector2(0, -2), ["MAW", "LW", "ESM", "ECM"][i], 16, .5)
		pen.flush(on, WHITE, 1, 2.8)
		pen.text(at + Vector2(0, 21), state[i], 16, .5)
		pen.flush(on, AMBER if state[i] in ["ACT", "TRK", "JAM"] else LIME, 1, 2.8)


static func _threat(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact) -> void:
	var away: Vector2 = Faces.threat(contact)
	var at := MID + away * RIM
	if contact.kind == Picture.MISSILE:
		if flash(see, .3):
			pen.line(MID + away.normalized() * 44, MID + away.normalized() * RIM)
			pen.flush(on, ALARM, 1, 3.4)
			on.draw_circle(at, 17, ALARM, true, -1, true)
			print_dark(on, at + Vector2(0, 9), "M", 18, .5)
		return
	var color := ALARM if contact.hunting else AMBER
	if contact.hunting:
		var way := (MID - at).normalized()
		for side in [-1, 1]:
			pen.line(at + way.rotated(.15 * side) * 18, at + way.rotated(.15 * side) * at.distance_to(MID) * .8)
		pen.flush(on, Color(ALARM, .75), 1, 2.4)
	on.draw_circle(at, 17, NIGHT, true, -1, true)
	pen.arc(at, 17, 0, TAU, 24)
	pen.text(at + Vector2(0, 8), Faces.CODES.get(contact.label.get_slice(" ", 0), "U"), 16, .5)
	pen.flush(on, color, 1, 3)
