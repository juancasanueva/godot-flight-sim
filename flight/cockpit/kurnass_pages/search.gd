extends "res://flight/cockpit/viper_pages/look.gd"
## RADAR: bearing across and range up, under a grid of 30 degrees and quarters of the range.
## A locked target turns it into the attack display: put the dot into the circle.
const MIDDLE := Vector2(256, 256)
const WIDE := 170.0 # Pixels from the middle to the edge of the scan,
const FAR := 74.0 # the end of the range scale,
const NEAR := 438.0 # and the jet.
const SCAN := PI / 3
const PERIOD := 2.4 # Seconds from one side to the other.
const PITCH := 3.4 # Pixels of the horizon line per degree.
const KNOT := .12 # Degrees of the gap in the outer circle for each knot of closure.


## Where a contact appears, or Vector2.INF outside the scan.
static func plot(bearing: float, distance: float, reach: float) -> Vector2:
	if absf(bearing) > SCAN or distance > reach:
		return Vector2.INF
	return Vector2(MIDDLE.x + bearing / SCAN * WIDE, NEAR - distance / reach * (NEAR - FAR))


## The antenna from -1 at the left to 1 at the right, and which way it moves.
static func antenna(now: float) -> Vector2:
	var run := fposmod(now / PERIOD, 2)
	return Vector2(run * 2 - 1, 1) if run < 1 else Vector2(3 - run * 2, -1)


## Seconds since the antenna last crossed a side of the scan, from -1 to 1.
static func since(side: float, now: float) -> float:
	var run := fposmod(now / PERIOD, 2)
	var there := (side + 1) * .5
	return minf(fposmod(run - there, 2), fposmod(run - (2 - there), 2)) * PERIOD


static func grid(pen: Stroke) -> void:
	for x: int in [-85, 85]:
		pen.line(Vector2(256 + x, 98), Vector2(256 + x, 414))
	for y: int in [-137, -46, 46, 137]:
		pen.line(Vector2(146, 256 + y), Vector2(366, 256 + y))
	pen.line(Vector2(256, 66), Vector2(256, 210))
	pen.line(Vector2(256, 302), Vector2(256, 446))


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	horizon(on, pen, see)
	if not see.nav.radar:
		pen.text(Vector2(256, 372), "STBY", 32, .5)
		pen.flush(on, GREEN, 1, 3.4)
		return
	var reach := see.nav.km * 1000.0
	if see.target:
		_attack(on, pen, see, reach)
	else:
		_search(on, pen, see, reach)
	pen.text(Vector2(176, 74), str(see.nav.km), 26, .5)
	pen.flush(on, GREEN, 1, 3.8)


## Two bars that stay level with the world, and the pair of dots between them.
static func horizon(on: Control, pen: Stroke, see: Picture) -> void:
	var at := MIDDLE + Vector2(0, clampf(rad_to_deg(see.panel.pitch) * PITCH, -120, 120))
	var way := Vector2.RIGHT.rotated(see.panel.bank)
	for s in [-1, 1]:
		pen.line(at + way * s * 42, at + way * s * 146)
	pen.flush(on, GREEN, 1, 4.6)
	for s in [-1, 1]:
		pen.line(MIDDLE + Vector2(s * 9, -5), MIDDLE + Vector2(s * 9, 5))
	pen.flush(on, GREEN, 1, 5)


static func _search(on: Control, pen: Stroke, see: Picture, reach: float) -> void:
	grid(pen)
	pen.flush(on, Color(GREEN, .72), 1, 2.8)
	var beam := antenna(see.now)
	var x := MIDDLE.x + beam.x * WIDE
	for i in 6: # The trace fades behind the antenna.
		var behind := x - beam.y * i * 5
		on.draw_line(Vector2(behind, FAR), Vector2(behind, NEAR), Color(GREEN, .30 - i * .05), 5)
	for contact in see.contacts:
		var at := plot(contact.bearing, contact.distance, reach)
		if at == Vector2.INF or contact.kind == Picture.SURFACE:
			continue
		var fresh := exp(-since(contact.bearing / SCAN, see.now) * .55)
		_blip(on, at, 9 if contact.kind != Picture.MISSILE else 5, fresh)
		if contact.kind == Picture.ALLY: # It answers the question who it is.
			pen.line(at + Vector2(-13, -13), at + Vector2(13, -13))
			pen.flush(on, Color(GREEN, fresh), 1, 3)


# A return of the radar: a short bright bar in its own haze.
static func _blip(on: Control, at: Vector2, half: float, strength: float) -> void:
	on.draw_rect(Rect2(at - Vector2(half + 4, 6), Vector2(half * 2 + 8, 12)), Color(GREEN, .22 * strength))
	on.draw_rect(Rect2(at - Vector2(half, 3.6), Vector2(half * 2, 7.2)), Color(WHITE, .25 + .75 * strength))


static func _attack(on: Control, pen: Stroke, see: Picture, reach: float) -> void:
	var target := see.target
	var at := plot(target.bearing, target.distance, reach)
	# The strobe on the bearing of the target, with the range it has and those of the missile.
	var x := MIDDLE.x + clampf(target.bearing / SCAN, -1, 1) * WIDE
	pen.line(Vector2(x, FAR), Vector2(x, NEAR))
	pen.flush(on, Color(GREEN, .45), 1, 2.8)
	if see.reach > 0:
		for share: float in [see.reach, see.reach * .12]:
			var y := NEAR - minf(share / reach, 1) * (NEAR - FAR)
			pen.line(Vector2(x - 12, y), Vector2(x + 12, y))
	if at != Vector2.INF:
		_blip(on, at, 12, 1)
	# The outer circle opens at the closing speed: at the top for none, clockwise as it grows.
	var gap := deg_to_rad(clampf(see.closure(target) * KNOT, -60, 260)) - PI / 2
	pen.arc(MIDDLE, 178, gap + .11, gap + TAU - .11, 72)
	# The dot belongs inside the circle, which is widest where the missile reaches best.
	var room := 40 + 74 * steering_room(target.distance, see.reach)
	pen.arc(MIDDLE, room, 0, TAU, 48)
	pen.flush(on, GREEN, 1, 3.4)
	var dot := MIDDLE + aim(see)
	on.draw_circle(dot, 8, WHITE, true, -1, true)
	if see.shoot and fposmod(see.now, .4) < .28:
		pen.line(MIDDLE + Vector2(-34, -34), MIDDLE + Vector2(34, 34))
		pen.line(MIDDLE + Vector2(-34, 34), MIDDLE + Vector2(34, -34))
		pen.flush(on, WHITE, 1, 5)
	pen.text(Vector2(256, 484), range_text(target.distance), 24, .5)
	pen.flush(on, GREEN, 1, 3.4)


## Where the steering dot stands from the middle: the way to turn the nose.
static func aim(see: Picture) -> Vector2:
	var line := see.frame.transposed() * (see.target.place - see.position)
	var off := Vector2(atan2(line.x, -line.z), -atan2(line.y, Vector2(line.x, line.z).length()))
	return (off * 260).limit_length(168)


## Room for errors of the pilot, from 0 at the ends of the missile's range to 1 between them.
static func steering_room(distance: float, reach: float) -> float:
	if reach <= 0:
		return .3
	var share := distance / reach
	return clampf(minf(share / .3, (1.1 - share) / .5), 0, 1)
