extends "res://flight/cockpit/viper_pages/look.gd"
## ОБЗОР: bearing across and range up. The beam wanders from side to side as a band of noise, with
## the ground at its foot, and echoes stay for a moment behind it. When the radar holds a target,
## its strobe stands still, and the ring closes as the missile's reach comes near.
const FIELD := Rect2(44, 44, 424, 424)
const SCAN := PI / 3 # To each side of the nose.
const PERIOD := 2.2 # Seconds from one side to the other.
const PITCH := 3.6 # Pixels of the horizon mark per degree.
const RING := 78.0 # Radius of the ring at the end of the missile's reach.


## Where a contact appears, or Vector2.INF outside the scan.
static func plot(bearing: float, distance: float, reach: float) -> Vector2:
	if absf(bearing) > SCAN or distance > reach:
		return Vector2.INF
	return Vector2(FIELD.get_center().x + bearing / SCAN * FIELD.size.x * .5, FIELD.end.y - distance / reach * FIELD.size.y)


## The beam from -1 at the left to 1 at the right, and which way it moves.
static func beam(now: float) -> Vector2:
	var run := fposmod(now / PERIOD, 2)
	return Vector2(run * 2 - 1, 1) if run < 1 else Vector2(3 - run * 2, -1)


## Seconds since the beam last crossed a side of the scan, from -1 to 1.
static func since(side: float, now: float) -> float:
	var run := fposmod(now / PERIOD, 2)
	var there := (side + 1) * .5
	return minf(fposmod(run - there, 2), fposmod(run - (2 - there), 2)) * PERIOD


## Specks that change with every picture.
static func snow(on: Control, now: float, light: float, room: Rect2, count: int, tint := GREEN) -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = int(now * 24)
	var dots := PackedVector2Array()
	for i in count:
		var at := room.position + Vector2(dice.randf(), dice.randf()) * room.size
		dots.append_array([at, at + Vector2(0, 3)])
	on.draw_multiline(dots, Color(tint, .55 * light), 2)


static func scale(pen: Stroke) -> void:
	for i in range(1, 4): # Quarters of the range, at both edges.
		var y := FIELD.end.y - FIELD.size.y * i / 4
		pen.line(Vector2(FIELD.position.x, y), Vector2(FIELD.position.x + 16, y))
		pen.line(Vector2(FIELD.end.x - 16, y), Vector2(FIELD.end.x, y))
	for i in 5: # And bearings, thirty degrees apart.
		var x := FIELD.position.x + FIELD.size.x * i / 4
		pen.line(Vector2(x, FIELD.end.y), Vector2(x, FIELD.end.y - (16 if i % 2 == 0 else 9)))
	for x in [70, 88]:
		pen.line(Vector2(x, 62), Vector2(x, 88))


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	if not see.nav.radar:
		pen.text(Vector2(256, 268), "НАКАЛ", 30, .5)
		pen.flush(on, Color(GREEN, .7), 1, 3.4)
		return
	var reach := see.nav.km * 1000.0
	if not see.target:
		_band(on, see)
	scale(pen)
	pen.text(Vector2(FIELD.end.x - 6, 88), str(see.nav.km), 26, 1)
	pen.flush(on, Color(GREEN, .85), 1, 3)
	_horizon(on, pen, see)
	if see.target:
		_held(on, pen, see, reach)
	else:
		_echoes(on, pen, see, reach)


# The band of the beam: sharp in front, noisy behind, with the ground growing out of its foot.
static func _band(on: Control, see: Picture) -> void:
	var now := beam(see.now)
	var x := FIELD.get_center().x + now.x * FIELD.size.x * .5
	var dice := RandomNumberGenerator.new()
	dice.seed = int(see.now * 24)
	on.draw_line(Vector2(x, FIELD.position.y), Vector2(x, FIELD.end.y), Color(GREEN, .75), 5)
	for i in 5:
		var behind := x - now.y * (4 + i * 5)
		on.draw_line(Vector2(behind, FIELD.position.y), Vector2(behind, FIELD.end.y), Color(GREEN, .26 - i * .05), 6)
	var low := clampf(1 - see.panel.clearance_ft / 9000.0, .12, 1)
	var dots := PackedVector2Array()
	for i in 230:
		var down := dice.randf()
		var wide := 26 + 74 * low * smoothstep(.55, 1, down)
		var at := Vector2(x - now.y * wide * pow(dice.randf(), 1.7), FIELD.position.y + down * FIELD.size.y)
		if FIELD.has_point(at):
			dots.append_array([at, at + Vector2(0, 3)])
	if dots: # At the end of its way there is nothing behind it.
		on.draw_multiline(dots, Color(GREEN, .8), 2.4)


# The small ring is the jet, and the bars beside it stay level with the world.
static func _horizon(on: Control, pen: Stroke, see: Picture) -> void:
	var middle := FIELD.get_center()
	var at := middle + Vector2(0, clampf(rad_to_deg(see.panel.pitch) * PITCH, -130, 130))
	var way := Vector2.RIGHT.rotated(see.panel.bank)
	for s in [-1, 1]:
		pen.line(at + way * s * 96, at + way * s * 150)
	pen.flush(on, GREEN, 1, 4)


static func _echoes(on: Control, pen: Stroke, see: Picture, reach: float) -> void:
	for contact in see.contacts:
		var at := plot(contact.bearing, contact.distance, reach)
		if at == Vector2.INF or contact.kind == Picture.SURFACE:
			continue
		var fresh := exp(-since(contact.bearing / SCAN, see.now) * .5)
		_blip(on, at, 12 if contact.kind != Picture.MISSILE else 6, fresh)
		if contact.kind == Picture.ALLY: # It answers who it is with a second mark.
			pen.line(at + Vector2(-14, -13), at + Vector2(14, -13))
			pen.flush(on, Color(GREEN, fresh), 1, 3.4)


static func _blip(on: Control, at: Vector2, half: float, strength: float) -> void:
	on.draw_rect(Rect2(at - Vector2(half + 5, 7), Vector2(half * 2 + 10, 14)), Color(GREEN, .2 * strength))
	on.draw_rect(Rect2(at - Vector2(half, 4), Vector2(half * 2, 8)), Color(WHITE, .22 + .78 * strength))


static func _held(on: Control, pen: Stroke, see: Picture, reach: float) -> void:
	var target := see.target
	var middle := FIELD.get_center()
	var x := middle.x + clampf(target.bearing / SCAN, -1, 1) * FIELD.size.x * .5
	pen.line(Vector2(x, FIELD.position.y), Vector2(x, FIELD.end.y))
	pen.flush(on, Color(GREEN, .4), 1, 3)
	if see.reach > 0: # The ends of the missile's range, on the strobe.
		for share: float in [see.reach, see.reach * .12]:
			var y := FIELD.end.y - minf(share / reach, 1) * FIELD.size.y
			pen.line(Vector2(x - 20, y), Vector2(x + 20, y))
	var at := plot(target.bearing, target.distance, reach)
	if at != Vector2.INF:
		_blip(on, at, 15, 1)
	# Put the dot into the ring.
	var close := RING * clampf(remap(target.distance / maxf(see.reach, 1), .1, 1, .45, 1), .45, 1)
	pen.arc(middle, close, 0, TAU, 48)
	pen.flush(on, GREEN, 1, 3.6)
	var line := see.frame.transposed() * (target.place - see.position)
	var off := Vector2(atan2(line.x, -line.z), -atan2(line.y, Vector2(line.x, line.z).length()))
	on.draw_circle(middle + (off * 260).limit_length(190), 8, WHITE, true, -1, true)
	pen.text(Vector2(FIELD.position.x + 6, FIELD.end.y - 26), range_text(target.distance), 28)
	pen.flush(on, GREEN, 1, 3.4)
	if see.shoot and fposmod(see.now, .4) < .28:
		pen.text(Vector2(middle.x, FIELD.end.y - 26), "ПР", 40, .5)
		pen.flush(on, WHITE, 1, 5)
