extends "res://flight/cockpit/viper_pages/look.gd"
## TGP: symbols over the picture of the targeting pod or of a missile in flight.
const Pod := preload("res://flight/cockpit/viper_pod.gd")


static func draw(on: Control, pen: Stroke, see: Picture, pod: Pod) -> void:
	var middle := Vector2.ONE * SIZE * .5
	if not pod.sees():
		pen.text(middle, "LOST PICTURE" if pod.mode == Pod.LOST else "NO TARGET", 28, .5)
		pen.flush(on, WHITE, 1, 3.2)
		return
	for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		pen.line(middle + way * 26, middle + way * 118)
		if way != Vector2.UP:
			for i in 3:
				var at := middle + way * (56 + i * 24)
				pen.line(at - way.orthogonal() * 7, at + way.orthogonal() * 7)
	for corner in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		var at: Vector2 = middle + corner * 150
		pen.line(at, at - Vector2(corner.x * 34, 0))
		pen.line(at, at - Vector2(0, corner.y * 34))
	pen.flush(on, WHITE, 1, 2.8)
	if pod.mode == Pod.MISSILE:
		tab(on, Vector2(256, 32), "SEEKER", 26, AMBER)
		pen.text(Vector2(256, 452), "IMPACT %02d" % ceili(maxf(0, see.impact())), 26, .5)
		pen.flush(on, WHITE, 1, 3.2)
		return
	if see.target:
		var color := RED if see.shoot else GREEN
		var half := clampf(pod.size_of_target() * SIZE * .5, 22, 130)
		pen.box(Rect2(middle - Vector2.ONE * half, Vector2.ONE * half * 2))
		pen.text(Vector2(22, 44), see.target.label, 27)
		pen.text(Vector2(490, 44), range_text(see.target.distance) + " KM", 27, 1)
		pen.flush(on, color, 1, 3.4)
		pen.text(Vector2(22, 452), "%03d'" % degrees(see.target.bearing + see.heading), 21)
		pen.text(Vector2(490, 452), "%d FT" % roundi(see.target.place.y * 3.28084), 21, 1)
		pen.flush(on, WHITE, 1, 2.8)
	else:
		pen.text(Vector2(22, 44), "POINT" if pod.mode == Pod.GROUND else "STPT", 26)
		pen.text(Vector2(490, 44), range_text(pod.focus.distance_to(see.position)) + " KM", 26, 1)
		pen.flush(on, GREEN, 1, 3.2)
	# Which way the pod looks, from above.
	var small := Vector2(456, 390)
	pen.arc(small, 25, 0, TAU, 24)
	pen.line(small, small + Vector2.UP.rotated(pod.bearing) * 25)
	# Aircraft stand out dark against the sky; the ground picture keeps warm things white.
	pen.text(Vector2(22, 408), "BHOT" if see.target else "WHOT", 17)
	pen.flush(on, GREEN, 1, 2.8)
