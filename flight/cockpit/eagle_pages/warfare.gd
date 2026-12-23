extends "res://flight/cockpit/viper_pages/look.gd"
## EW-P: who listens, aims or shoots, around a plan of the jet and its four receivers.
const Faces := preload("res://flight/cockpit/viper_faces.gd")
const MID := Vector2(256, 262)
const RIM := 176.0
const JET := [Vector2(0, -1), Vector2(.13, -.42), Vector2(.22, -.2), Vector2(.78, .22), Vector2(.78, .36), Vector2(.24, .4), Vector2(.22, .6), Vector2(.46, .8), Vector2(.46, .92), Vector2(0, .8)]


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	# Each receiver lights the quarter where it hears a radar that is aiming, or a missile.
	var heard := [false, false, false, false]
	for contact in see.contacts:
		if contact.kind == Picture.MISSILE or contact.hunting:
			heard[posmod(floori(contact.bearing / (PI / 2)), 4)] = true
	for i in 4:
		var wedge := PackedVector2Array([MID])
		for j in 13:
			wedge.append(MID + Vector2.UP.rotated((i + (j + .3) / 12.6) * PI / 2) * RIM)
		on.draw_colored_polygon(wedge, Color(RED, .26) if heard[i] else Color(CYAN, .06))
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36)
		pen.line(MID + way * RIM, MID + way * (RIM + (12 if i % 9 == 0 else 6)))
	pen.arc(MID, RIM, 0, TAU, 72)
	pen.arc(MID, RIM * .55, 0, TAU, 48)
	pen.flush(on, Color(GREEN, .75), 1, 2.4)
	var shape := PackedVector2Array()
	for side in [1, -1]:
		var half: Array = JET.duplicate()
		if side < 0:
			half.reverse()
		for p: Vector2 in half:
			shape.append(MID + Vector2(p.x * side, p.y) * 40)
	pen.path(shape, true)
	pen.flush(on, WHITE, 1, 2.6)
	var threats := 0
	for contact in see.contacts:
		var at := MID + Faces.threat(contact) * RIM
		if contact.kind == Picture.MISSILE:
			threats += 1
			var way := (at - MID).normalized()
			for i in 7:
				if fposmod(see.now * 3 + i * .14, 1) < .6:
					pen.line(MID + way * (44 + i * 19), MID + way * (55 + i * 19))
			pen.arc(at, 17, 0, TAU, 24)
			pen.text(at + Vector2(0, 10), "M", 21, .5)
			pen.flush(on, RED, 1, 3.6)
		elif contact.kind == Picture.HOSTILE and contact.speed > 0:
			threats += 1
			pen.text(at + Vector2(0, 11), Faces.CODES.get(contact.label.get_slice(" ", 0), "U"), 22, .5)
			pen.path([at + Vector2(-13, -15), at + Vector2(0, -25), at + Vector2(13, -15)])
			if contact.hunting:
				pen.path([at + Vector2(0, -36), at + Vector2(34, 0), at + Vector2(0, 34), at + Vector2(-34, 0)], true)
			pen.flush(on, AMBER if contact.hunting else GREEN, 1, 3.2)
	pen.text(Vector2(14, 28), "EPAWSS", 18)
	pen.text(Vector2(14, 52), "AUTO", 16)
	pen.flush(on, GREEN, 1, 2.8)
	pen.text(Vector2(14, 460), ["QUIET", "LOCK", "LAUNCH"][see.warning], 21)
	pen.flush(on, RED if see.warning else GREEN, 1, 3.2)
	var stocked := see.flares >= 0
	for row in [["CHF", see.chaff if stocked else 120, 30], ["FLR", see.flares if stocked else 60, 56]]:
		pen.text(Vector2(392, row[2]), row[0], 18)
		pen.text(Vector2(498, row[2]), str(row[1]), 20, 1)
		pen.flush(on, AMBER if row[1] < 5 else GREEN, 1, 3)
	pen.text(Vector2(498, 460), "THREATS %d" % threats, 17, 1)
	pen.flush(on, AMBER if threats else GREEN, 1, 2.8)
