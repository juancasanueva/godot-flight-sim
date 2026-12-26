extends "res://flight/cockpit/lightning_pages/signs.gd"
## TFLIR: symbols over the picture of the targeting camera under the nose, or of a missile in flight.
## DAS: the view of the cameras in the skin, ahead of the jet.
const Pod := preload("res://flight/cockpit/viper_pod.gd")


static func target(on: Control, pen: Stroke, see: Picture, room: Vector2, pod: Pod) -> void:
	var mid := room * .5
	if not pod.sees():
		_none(on, pen, mid, "LOST PICTURE" if pod.mode == Pod.LOST else "NO IMAGE", 24)
		title(on, pen, see, "TFLIR")
		return
	_cross(on, pen, mid, 1.0)
	var state := "POINT"
	if pod.mode == Pod.MISSILE:
		state = "SEEKER"
		Shapes.plaque(on, Vector2(mid.x, room.y - 66), "IMPACT %02d" % ceili(maxf(0, see.impact())), 22, YELLOW)
	elif see.target:
		state = "TRACK"
		var half_ := clampf(pod.size_of_target() * minf(room.x, room.y) * .5, 24, 150)
		pen.box(Rect2(mid - Vector2.ONE * half_, Vector2.ONE * half_ * 2))
		pen.flush(on, RED if see.shoot else LIME, 1, 3.2)
		for row in [[Vector2(14, room.y - 44), see.target.label, 0], [Vector2(room.x - 14, room.y - 44), range_text(see.target.distance) + " KM", 1]]:
			_label(on, pen, row[0], row[1], row[2])
	elif pod.mode == Pod.STEER:
		state = "STPT"
	_label(on, pen, Vector2(room.x - 14, 30), state, 1)
	_label(on, pen, Vector2(room.x - 14, 56), "BHOT" if see.target else "WHOT", 1)
	# Which way the camera looks, from above.
	var small := Vector2(room.x - 46, 110)
	pen.arc(small, 25, 0, TAU, 24)
	pen.line(small, small + Vector2.UP.rotated(pod.bearing) * 25)
	pen.flush(on, AQUA, 1, 2.6)
	on.draw_rect(Rect2(6, 8, 84, 50), Color(NIGHT, .75))
	title(on, pen, see, "TFLIR")


static func around(on: Control, pen: Stroke, see: Picture, room: Vector2, pod: Pod) -> void:
	var mid := room * .5
	if pod.mode != Pod.AHEAD:
		_none(on, pen, mid, "NO IMAGE", 24)
	else:
		for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			pen.line(mid + way * 28, mid + way * 84)
		pen.flush(on, PALE, 1, 3.2)
		_label(on, pen, Vector2(room.x - 14, 30), "OPER", 1)
		_label(on, pen, Vector2(room.x - 14, 56), "WHOT", 1)
	on.draw_rect(Rect2(6, 8, 84, 50), Color(NIGHT, .75))
	title(on, pen, see, "DAS")


static func glance(on: Control, pen: Stroke, see: Picture, room: Vector2, pod: Pod, ahead: bool) -> void:
	if (pod.mode == Pod.AHEAD) != ahead or not ahead and not pod.sees():
		_none(on, pen, room * .5, "NO IMAGE", 16)
		return
	_cross(on, pen, room * .5, .38)
	if pod.mode == Pod.MISSILE:
		Shapes.plaque(on, Vector2(room.x * .5, 24), "IMPACT %02d" % ceili(maxf(0, see.impact())), 14, YELLOW)


static func _none(on: Control, pen: Stroke, at: Vector2, words: String, height: float) -> void:
	pen.text(at + Vector2(0, height * .5), words, height, .5)
	pen.flush(on, PALE, 1, 2.8)


static func _cross(on: Control, pen: Stroke, mid: Vector2, size: float) -> void:
	for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		pen.line(mid + way * 26 * size, mid + way * 168 * size)
	for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		var at := mid + corner * 168 * size
		pen.path([at - Vector2(corner.x * 38 * size, 0), at, at - Vector2(0, corner.y * 38 * size)])
	pen.flush(on, AQUA, 1, 3.2 if size == 1 else 2.4)


static func _label(on: Control, pen: Stroke, at: Vector2, words: String, align: float) -> void:
	var wide := Stroke.width(words, 16)
	on.draw_rect(Rect2(at.x - wide * align - 6, at.y - 21, wide + 12, 27), Color(NIGHT, .75))
	pen.text(at, words, 16, align)
	pen.flush(on, AQUA, 1, 2.8)
