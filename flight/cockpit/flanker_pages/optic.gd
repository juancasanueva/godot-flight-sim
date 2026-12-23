extends "res://flight/cockpit/viper_pages/look.gd"
## OLS: the infrared and laser sight ahead of the windscreen, or the seeker of a missile.
const Pod := preload("res://flight/cockpit/viper_pod.gd")


## Symbols over a square picture with this middle and side.
static func show(on: Control, pen: Stroke, see: Picture, pod: Pod, middle: Vector2, side: float) -> void:
	var half := side * .5
	if not pod.sees():
		pen.text(middle, "NO PICTURE" if pod.mode == Pod.LOST else "NO TARGET", 28, .5)
		pen.flush(on, WHITE, 1, 3.2)
		return
	for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		pen.line(middle + way * 24, middle + way * half * .42)
	pen.box(Rect2(middle - Vector2.ONE * half * .62, Vector2.ONE * half * 1.24))
	pen.flush(on, Color(WHITE, .8), 1, 2.4)
	# Azimuth below the picture and elevation beside it, with the line of sight on both.
	var foot := middle.y + half * .86
	pen.line(Vector2(middle.x - half * .6, foot), Vector2(middle.x + half * .6, foot))
	for i in range(-3, 4):
		pen.line(Vector2(middle.x + i * half * .2, foot), Vector2(middle.x + i * half * .2, foot - 9))
	var at := middle.x + clampf(pod.bearing / (PI / 2), -1, 1) * half * .6
	pen.path([Vector2(at - 8, foot + 14), Vector2(at, foot + 3), Vector2(at + 8, foot + 14)], true)
	pen.flush(on, GREEN, 1, 2.6)
	var top := middle.y - half * .74
	if pod.mode == Pod.MISSILE:
		tab(on, Vector2(middle.x, top), "SEEKER", 26, AMBER)
		pen.text(Vector2(middle.x, foot - 26), "IMPACT %02d" % ceili(maxf(0, see.impact())), 26, .5)
		pen.flush(on, WHITE, 1, 3.2)
	elif see.target:
		var close := clampf(pod.size_of_target() * half, 22, half * .5)
		pen.box(Rect2(middle - Vector2.ONE * close, Vector2.ONE * close * 2))
		pen.text(Vector2(middle.x - half * .6, top), see.target.label, 25)
		pen.text(Vector2(middle.x + half * .6, top), "%s KM" % range_text(see.target.distance), 25, 1)
		pen.flush(on, RED if see.shoot else GREEN, 1, 3.4)
		pen.text(Vector2(middle.x - half * .6, foot - 24), "%03d'" % degrees(see.target.bearing + see.heading), 20)
		pen.text(Vector2(middle.x + half * .6, foot - 24), "H %d" % roundi(see.target.place.y), 20, 1)
		pen.flush(on, WHITE, 1, 2.8)
	else:
		pen.text(Vector2(middle.x - half * .6, top), "GROUND" if pod.mode == Pod.GROUND else "WPT", 24)
		pen.text(Vector2(middle.x + half * .6, top), "%s KM" % range_text(pod.focus.distance_to(see.position)), 24, 1)
		pen.flush(on, GREEN, 1, 3.2)
