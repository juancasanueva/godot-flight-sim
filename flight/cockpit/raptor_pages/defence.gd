extends "res://flight/cockpit/raptor_pages/signs.gd"
## DEF: who sees the jet, from where, and what is left to throw at a missile.
const Faces := preload("res://flight/cockpit/viper_faces.gd")
const MID := Vector2(256, 246)
const RIM := 150.0


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		pen.line(MID + way * RIM, MID + way * (RIM - (13 if i % 3 == 0 else 7)))
	for part in [1.0, .5]:
		pen.arc(MID, RIM * part, 0, TAU, 80)
	pen.flush(on, BLUE, 1, 2.6)
	for i in 4:
		pen.text(MID + Vector2.UP.rotated(i * TAU / 4 - see.heading) * (RIM - 26) + Vector2(0, 8), "NESW"[i], 17, .5)
	pen.flush(on, BLUE.lightened(.15), 1, 2.8)
	own(on, pen, MID, 17)
	var seen := false
	for contact in see.contacts:
		if contact.kind == Picture.MISSILE or contact.kind == Picture.HOSTILE and contact.speed > 0:
			seen = seen or contact.hunting or contact.kind == Picture.MISSILE
			_threat(on, pen, see, contact)
	pen.text(Vector2(14, 70), "RWR", 19)
	pen.text(Vector2(14, 96), ["QUIET", "TRACKED", "LAUNCH"][see.warning], 19)
	pen.flush(on, RED if see.warning > 1 else (YELLOW if see.warning else GREEN), 1, 3)
	pen.text(Vector2(498, 70), "EMCON", 19, 1)
	pen.text(Vector2(498, 96), "ACTIVE" if see.nav.radar else "SILENT", 19, 1)
	pen.flush(on, GREEN, 1, 3)
	pen.text(Vector2(14, 420), "SIGNATURE", 17)
	pen.text(Vector2(14, 444), "SEEN" if seen else ("NOMINAL" if see.systems.condition == 1 else "DEGRADED"), 17)
	pen.flush(on, YELLOW if seen or see.systems.condition < 1 else GREEN, 1, 2.8)
	var stocked := see.flares >= 0
	for row in [["M CHAFF", see.chaff if stocked else 60, 396], ["M FLARE", see.flares if stocked else 60, 420], ["1 PROG", 10, 444]]:
		pen.text(Vector2(458, row[2]), row[0], 17, 1)
		pen.text(Vector2(500, row[2]), str(row[1]), 17, 1)
		pen.flush(on, YELLOW if row[1] < 4 else WHITE, 1, 2.8)


static func _threat(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact) -> void:
	var away: Vector2 = Faces.threat(contact)
	var at := MID + away * RIM
	if contact.kind == Picture.MISSILE:
		if flash(see, .3):
			pen.line(MID + away.normalized() * 24, MID + away.normalized() * RIM)
			pen.flush(on, RED, 1, 3)
			on.draw_circle(at, 17, NIGHT, true, -1, true)
			pen.text(at + Vector2(0, 9), "M", 18, .5)
			pen.arc(at, 17, 0, TAU, 24)
			pen.flush(on, RED, 1, 3.4)
		return
	var color := RED if contact.hunting else YELLOW
	var turn := contact.course - see.heading
	if contact.hunting:
		# The sector its radar looks through.
		var way := (MID - at).normalized()
		pen.line(at + way.rotated(.16) * 18, at + way.rotated(.16) * at.distance_to(MID) * .8)
		pen.line(at + way.rotated(-.16) * 18, at + way.rotated(-.16) * at.distance_to(MID) * .8)
		pen.flush(on, Color(RED, .7), 1, 2.2)
	pen.path(outline(DART, at, turn, 15), true)
	pen.text(at + Vector2(0, 34), Faces.CODES.get(contact.label.get_slice(" ", 0), "U"), 16, .5)
	pen.flush(on, color, 1, 2.8)
