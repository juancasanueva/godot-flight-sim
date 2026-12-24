extends "res://flight/cockpit/raptor_pages/signs.gd"
## FCS: the jet from behind with its surfaces where they stand, the flaps ahead, and the stick.
const MID := Vector2(256, 160)


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	var angles := jet.surfaces()
	for side in 2:
		var way := Vector2(side * 2 - 1, 1)
		pen.path([MID + Vector2(0, -26) * way, MID + Vector2(40, -26) * way, MID + Vector2(74, 0) * way, MID + Vector2(52, 30) * way, MID + Vector2(0, 30) * way])
		pen.line(MID + Vector2(74, 0) * way, MID + Vector2(216, 0) * way)
		pen.line(MID + Vector2(40, -26) * way, MID + Vector2(86, -84) * way)
		pen.line(MID + Vector2(52, 30) * way, MID + Vector2(140, 30) * way)
		pen.flush(on, GREEN, 1, 2.6)
		# Each surface is a white bar that moves with its angle.
		for item in [["FLPN", 84, 134, 0], ["AIL", 146, 206, 0], ["STAB", 82, 136, 30]]:
			var angle: float = angles[item[0]][side]
			var drop := angle * .8
			pen.path([MID + Vector2(item[1], item[3] + drop) * way, MID + Vector2(item[2], item[3] + drop) * way])
			pen.line(MID + Vector2(item[1], item[3]) * way, MID + Vector2(item[1], item[3] + drop) * way)
			pen.line(MID + Vector2(item[2], item[3]) * way, MID + Vector2(item[2], item[3] + drop) * way)
			pen.text(MID + Vector2((item[1] + item[2]) * .5, item[3] + (40 if item[3] else -22)) * way, str(absi(roundi(angle))), 16, .5)
		var fin: float = angles.RUD[side]
		pen.line(MID + Vector2(48, -30) * way + Vector2(fin, 0), MID + Vector2(88, -80) * way + Vector2(fin * 1.6, 0))
		pen.text(MID + Vector2(108, -86) * way, str(absi(roundi(fin))), 16, .5)
		var jet_ := Rect2(MID + Vector2(8 if side else -44, -4 + angles.NOZ[side] * .5), Vector2(36, 12))
		pen.box(jet_)
		pen.flush(on, WHITE, 1, 2.8)
		gauge(on, pen, Vector2(166 + side * 196, 256), 26, str(roundi(jet.thrust[side])), jet.thrust[side] / Systems.WET)
		# Leading edge flap against its scale.
		var hub := Vector2(256 + (56 if side else -56), 326)
		var out: float = side * 2 - 1
		for i in 5:
			var ray := Vector2(out, 0).rotated(out * i * .1)
			pen.line(hub + ray * 134, hub + ray * 144)
			if i % 2 == 0:
				pen.text(hub + ray * 160 + Vector2(0, 6), str(i * 10), 14, .5)
		pen.flush(on, WHITE, 1, 2.4)
		var ray := Vector2(out, 0).rotated(out * angles.LEF[side] * .01)
		pen.path([hub + Vector2(0, -7), hub + ray * 130, hub + Vector2(0, 7)], true)
		pen.flush(on, WHITE, 1, 2.8)
	pen.text(Vector2(256, 264), "THRUST", 17, .5)
	pen.text(Vector2(256, 322), "LE", 17, .5)
	pen.text(Vector2(256, 344), "FLAPS", 17, .5)
	pen.flush(on, GREEN, 1, 2.8)
	# What the pilot asks for.
	var cross := Vector2(346, 420)
	for i in range(-3, 4):
		pen.line(cross + Vector2(i * 13, -5), cross + Vector2(i * 13, 5))
		pen.line(cross + Vector2(-5, i * 13), cross + Vector2(5, i * 13))
	pen.line(cross - Vector2(44, 0), cross + Vector2(44, 0))
	pen.line(cross - Vector2(0, 40), cross + Vector2(0, 40))
	pen.flush(on, GREEN, 1, 2.2)
	on.draw_rect(Rect2(cross + jet.stick * Vector2(39, 39) - Vector2.ONE * 6, Vector2.ONE * 12), FILL)
	pen.text(Vector2(396, 426), "STICK", 14)
	pen.flush(on, FILL, 1, 2.6)
	pen.text(Vector2(112, 398), "AOA %.1f" % jet.alpha, 18)
	pen.text(Vector2(112, 424), "LOAD %.1f G" % jet.load, 18)
	pen.flush(on, GREEN, 1, 3)
	pen.text(Vector2(112, 450), "FLCS FAIL" if jet.lit("FCS FAIL") else ("FLCS DEGD" if jet.lit("FCS DEGD") else "FLCS OK"), 18)
	pen.flush(on, GREEN if jet.condition > .6 else YELLOW, 1, 3)
