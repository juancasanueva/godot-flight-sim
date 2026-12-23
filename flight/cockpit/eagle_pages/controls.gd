extends "res://flight/cockpit/viper_pages/look.gd"
## FCS: every control surface on its scale, with the channels of the computer that drive it.
const Systems := preload("res://flight/cockpit/eagle_systems.gd")
const SCALE := Color("ff3d3d")
const BAR := Color("ffd83a")
## Sensors and the block of channels beside each name.
const SENSORS := [["GYRO", 96, 76], ["ACCEL", 96, 98], ["ATT", 96, 120], ["AOA", 250, 76], ["A/D", 250, 98], ["CCDL", 250, 120],
	["PSTK", 408, 76], ["RSTK", 408, 98], ["PEDAL", 408, 120]]
## Surface, key and side of its angle, foot of the scale, length, full travel in degrees.
const UPRIGHT := [["L AILERON", "AIL", 0, Vector2(92, 280), 96, 20.0], ["R AILERON", "AIL", 1, Vector2(420, 280), 96, 20.0],
	["L STAB", "STAB", 0, Vector2(108, 428), 96, 25.0], ["R STAB", "STAB", 1, Vector2(404, 428), 96, 25.0]]


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	var working := jet.channels()
	pen.text(Vector2(14, 36), "ACE GW %d" % (roundi((46300 + jet.fuel) / 10) * 10), 15)
	pen.text(Vector2(256, 28), "DETAIL", 14, .5)
	pen.text(Vector2(256, 48), "BIT", 14, .5)
	pen.text(Vector2(498, 36), "LAT ASYM 0", 15, 1)
	for item in SENSORS:
		pen.text(Vector2(item[1], item[2]), item[0], 13, 1)
	pen.text(Vector2(56, 150), "PTRIM %d%%" % roundi(clampf(jet.alpha * 2, 0, 99)), 14)
	pen.text(Vector2(256, 150), "RTRIM 0%", 14, .5)
	pen.text(Vector2(456, 150), "YTRIM 0%", 14, 1)
	pen.flush(on, WHITE, 1, 2.4)
	for item in SENSORS:
		_channels(on, Vector2(item[1] + 10, item[2] - 12), working)
	var angles := jet.surfaces()
	for item in UPRIGHT:
		var angle: float = angles[item[1]][item[2]]
		if item[1] == "AIL":
			angle -= jet.flaps * .75 # The Eagle's ailerons do not droop.
		_upright(on, pen, item[0], angle, item[3], item[4], item[5], -1 if item[2] == 0 else 1)
		_channels(on, item[3] + Vector2(-29, 12), working)
	for side in 2:
		_flap(on, pen, "LR"[side] + " FLAP", jet.flaps, Vector2(182 if side == 0 else 330, 286), side)
		_rudder(on, pen, "LR"[side] + " RUDDER", angles.RUD[side], Vector2(196 if side == 0 else 316, 392))
		_channels(on, Vector2(167 if side == 0 else 287, 418), working)
		pen.text(Vector2(108 if side == 0 else 404, 466), "%s AOA %.1f" % ["LR"[side], jet.units() + side * .3], 14, .5)
	pen.flush(on, WHITE, 1, 2.4)


static func _channels(on: Control, at: Vector2, working: int) -> void:
	for i in Systems.CHANNELS:
		if i < working:
			on.draw_rect(Rect2(at + Vector2(i * 15, 0), Vector2(12, 12)), GREEN)
		else:
			on.draw_rect(Rect2(at + Vector2(i * 15, 4), Vector2(12, 4)), RED)


static func _upright(on: Control, pen: Stroke, title: String, angle: float, foot: Vector2, long: float, full: float, side: int) -> void:
	pen.text(foot + Vector2(0, -long - 10), title, 13, .5)
	pen.text(foot + Vector2(side * 14, -long * .5 - clampf(angle / full, -1, 1) * long * .5 + 6), str(absi(roundi(angle))), 14, 0 if side > 0 else 1)
	pen.flush(on, WHITE, 1, 2.4)
	for y in [0.0, long]:
		pen.line(foot + Vector2(-9, -y), foot + Vector2(9, -y))
	pen.line(foot, foot + Vector2(0, -long))
	pen.flush(on, SCALE, 1, 3.4)
	var end := -clampf(angle / full, -1, 1) * long * .5
	on.draw_rect(Rect2(foot + Vector2(-5, -long * .5 + minf(0, end) - 2), Vector2(10, absf(end) + 4)), BAR)


static func _flap(on: Control, pen: Stroke, title: String, angle: float, foot: Vector2, side: int) -> void:
	pen.text(foot + Vector2(0, -78), title, 13, .5)
	pen.text(foot + Vector2(16 if side == 0 else -16, -26), str(roundi(angle)), 14, side)
	pen.flush(on, WHITE, 1, 2.4)
	for y in [0, 68]:
		pen.line(foot + Vector2(-9, -y), foot + Vector2(9, -y))
	pen.line(foot, foot + Vector2(0, -68))
	pen.flush(on, SCALE, 1, 3.4)
	if angle > .5:
		on.draw_rect(Rect2(foot + Vector2(-5, -68), Vector2(10, 68 * clampf(angle / 30, 0, 1))), BAR)


static func _rudder(on: Control, pen: Stroke, title: String, angle: float, middle: Vector2) -> void:
	pen.text(middle + Vector2(0, -18), title, 13, .5)
	pen.text(middle + Vector2(0, 22), str(absi(roundi(angle))), 14, .5)
	pen.flush(on, WHITE, 1, 2.4)
	for x in [-46, 46]:
		pen.line(middle + Vector2(x, -9), middle + Vector2(x, 9))
	pen.line(middle - Vector2(46, 0), middle + Vector2(46, 0))
	pen.flush(on, SCALE, 1, 3.4)
	var end := clampf(angle / 15, -1, 1) * 46
	on.draw_rect(Rect2(middle + Vector2(minf(0, end) - 2, -5), Vector2(absf(end) + 4, 10)), BAR)
