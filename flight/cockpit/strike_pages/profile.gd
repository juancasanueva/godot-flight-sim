extends "res://flight/cockpit/viper_pages/look.gd"
## TF: the terrain ahead from the side, with the clearance that the jet should keep above it.
const AREA := Rect2(44, 74, 424, 360)
const MARKS := [0, 1, 2, 4, 6, 10] # Kilometres, evenly spaced: what is near matters most.
const CLEARANCES := [200, 300, 400, 500, 1000] # Feet.
const SET := 3
const FEET := .3048
const STEPS := 60
const WARNING := 14 # Seconds of flight that the computer looks ahead.


static func _away(share: float) -> float:
	var place := share * (MARKS.size() - 1)
	var i := mini(int(place), MARKS.size() - 2)
	return lerpf(MARKS[i], MARKS[i + 1], place - i) * 1000


static func _spot(metres: float) -> float:
	for i in range(1, MARKS.size()):
		if metres <= MARKS[i] * 1000:
			return AREA.position.x + AREA.size.x * (i - 1 + inverse_lerp(MARKS[i - 1], MARKS[i], metres * .001)) / (MARKS.size() - 1)
	return AREA.end.x


## True when the present flight path meets the ground, with a small margin.
static func warns(ground: Callable, place: Vector3, velocity: Vector3) -> bool:
	for second in range(1, WARNING + 1):
		var at := place + velocity * second
		if ground.call(at.x, at.z) > at.y - 30:
			return true
	return false


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	for i in CLEARANCES.size():
		var at := Vector2(72 + i * 85.3, 28)
		if i < SET + 2:
			pen.text(at, str(CLEARANCES[i]), 18, .5)
		if i == SET:
			pen.box(Rect2(at + Vector2(-32, -24), Vector2(64, 31)))
	for i in MARKS.size():
		var x := AREA.position.x + AREA.size.x * i / (MARKS.size() - 1)
		pen.line(Vector2(x, AREA.end.y), Vector2(x, AREA.end.y + 8))
		pen.text(Vector2(x, AREA.end.y + 27), str(MARKS[i]), 15, .5)
	pen.line(Vector2(AREA.position.x, AREA.end.y), AREA.end)
	pen.flush(on, GREEN, 1, 2.6)
	if not see.ground.is_valid():
		return
	# The scale grows with the height of the jet, so the ground stays in the picture.
	var span := maxf(500, see.panel.clearance_ft * FEET * 1.35)
	var middle := AREA.position.y + AREA.size.y * .30
	var unit := AREA.size.y * .70 / span
	var way := Vector2(sin(see.heading), -cos(see.heading))
	var skin := PackedVector2Array([Vector2(AREA.end.x, AREA.end.y), Vector2(AREA.position.x, AREA.end.y)])
	var guard := PackedVector2Array()
	for i in STEPS + 1:
		var share := float(i) / STEPS
		var away := _away(share)
		var height: float = see.ground.call(see.position.x + way.x * away, see.position.z + way.y * away)
		var y := middle + (see.position.y - maxf(height, 0)) * unit
		var x := AREA.position.x + AREA.size.x * share
		skin.append(Vector2(x, clampf(y, AREA.position.y, AREA.end.y - 1)))
		guard.append(Vector2(x, clampf(y - CLEARANCES[SET] * FEET * unit, AREA.position.y, AREA.end.y)))
	on.draw_colored_polygon(skin, Color(GREEN, .55))
	on.draw_polyline(skin.slice(2), GREEN, 3, true)
	for i in range(0, guard.size() - 1, 2):
		pen.line(guard[i], guard[i + 1])
	pen.flush(on, WHITE, 1, 2.6)
	# Where the jet goes from here.
	var rise := see.panel.climb / maxf(see.speed, 1)
	var last := Vector2(AREA.position.x, middle)
	for away in range(500, 10001, 500):
		var next := Vector2(_spot(away), middle - rise * away * unit)
		if next.y < AREA.position.y or next.y > AREA.end.y:
			break
		pen.line(last, next)
		last = next
	pen.flush(on, AMBER, 1, 2.8)
	aircraft(on, Vector2(AREA.position.x + 4, middle), PI / 2, 15, WHITE)
	pen.text(Vector2(14, 58), "CLR %d" % see.panel.clearance_ft, 19)
	pen.text(Vector2(498, 58), "GS %d" % see.panel.speed_kt, 19, 1)
	pen.flush(on, GREEN, 1, 3)
	if not see.gear and warns(see.ground, see.position, see.frame * see.path * see.speed) and fposmod(see.now, .5) < .34:
		tab(on, Vector2(256, AREA.position.y + 30), "FLY UP", 34, RED)
