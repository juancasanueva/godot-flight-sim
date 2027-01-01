extends "res://flight/cockpit/viper_pages/look.gd"
## The picture of the RP-22. In search it is a map: range up to 30 km upward, bearing across, and an
## echo is a dash with a tick toward the side where the target flies, above or below. With a target
## in hold it looks ahead: a long bar with the target in its gap, as far from the circle in the
## middle as the target from the nose, and two marks on the bar that tell its range.
const Older := preload("res://flight/cockpit/flagon_pages/search.gd") # The beam and its noise are those of the Su-15.
const FIELD := Rect2(84, 84, 344, 344)
const SCAN := PI / 6 # To each side of the nose.
const TRACE := Color("d6ff3c")
const ETCHED := Color("d9742b", .62) # The scale is cut into the glass and lit from its edge.
const LEVEL := 300.0 # Metres of height within which a target flies as high as the jet.
const WIDE := 168.0 # Half the long bar.
const AHEAD := 6.0 # Pixels per degree off the nose while a target is held.
const TICK := 11.0 # Pixels on the bar per kilometre of range.


## Where a contact appears, or Vector2.INF outside the scan.
static func plot(bearing: float, distance: float, far: float) -> Vector2:
	if absf(bearing) > SCAN or distance > far:
		return Vector2.INF
	return Vector2(FIELD.get_center().x + bearing / SCAN * FIELD.size.x * .5, FIELD.end.y - distance / far * FIELD.size.y)


## Which ticks an echo has: -1 one below, 1 one above, 0 both.
static func side(climb: float) -> int:
	return 0 if absf(climb) < LEVEL else signi(int(climb))


## Where a held target stands, seen from the seat: degrees right and up of the nose.
static func off_nose(see: Picture) -> Vector2:
	var line := see.frame.transposed() * (see.target.place - see.position)
	return Vector2(rad_to_deg(atan2(line.x, -line.z)), rad_to_deg(atan2(line.y, Vector2(line.x, line.z).length())))


## Kilometres up to the upper edge: the toggle of the sight picks the near or the far scale.
static func reach(km: int) -> int:
	return 30 if km > 10 else 15


static func scale(pen: Stroke, far := 30) -> void:
	var middle := FIELD.get_center()
	for i in range(1, 3): # A third of the range each.
		var y := FIELD.end.y - FIELD.size.y * i / 3
		for s in [-1, 1]:
			pen.line(Vector2(middle.x + s * 172, y), Vector2(middle.x + s * 150, y))
			pen.text(Vector2(middle.x + s * 196, y + 8), str(far * i / 3), 17, .5)
	pen.text(Vector2(middle.x, FIELD.position.y + 4), str(far), 17, .5)
	for s in [-1, 1]:
		pen.line(Vector2(middle.x + s * 20, FIELD.position.y - 4), Vector2(middle.x + s * 46, FIELD.position.y - 4))
		for i in [1, 2]: # Ten and twenty degrees.
			var x: float = middle.x + s * FIELD.size.x * .5 * i / 3
			pen.line(Vector2(x, middle.y - 12), Vector2(x, middle.y + 12))
			pen.line(Vector2(x, FIELD.end.y - 10), Vector2(x, FIELD.end.y))
	pen.arc(middle, 15, 0, TAU, 24)
	pen.line(middle + Vector2(-5, 0), middle + Vector2(5, 0))
	pen.line(middle + Vector2(0, -5), middle + Vector2(0, 5))
	pen.box(Rect2(middle.x - 15, middle.y + 26, 30, FIELD.end.y - middle.y - 26))


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var far := reach(see.nav.km)
	scale(pen, far)
	pen.flush(on, ETCHED, 1, 2.6)
	if not see.nav.radar:
		return
	if see.target:
		_held(on, pen, see)
		return
	_band(on, see)
	_echoes(on, pen, see, far * 1000.0)


# The beam wanders from side to side; low down the ground fills the foot of the picture.
static func _band(on: Control, see: Picture) -> void:
	var now := Older.beam(see.now)
	var x := FIELD.get_center().x + now.x * FIELD.size.x * .5
	var dice := RandomNumberGenerator.new()
	dice.seed = int(see.now * 24)
	for i in 5:
		var behind := x - now.y * i * 5
		if behind > FIELD.position.x and behind < FIELD.end.x:
			on.draw_line(Vector2(behind, FIELD.position.y), Vector2(behind, FIELD.end.y), Color(TRACE, .34 - i * .065), 5)
	var low := clampf(1 - see.panel.clearance_ft / 9000.0, .08, 1)
	var dashes := PackedVector2Array()
	for i in 150:
		var at := Vector2(x - now.y * 120 * pow(dice.randf(), 1.5), FIELD.end.y - FIELD.size.y * low * pow(dice.randf(), 1.6))
		if FIELD.has_point(at):
			dashes.append_array([at, at + Vector2(minf(13, FIELD.end.x - at.x), 0)])
	if dashes:
		on.draw_multiline(dashes, Color(TRACE, .62), 3)


static func _echoes(on: Control, pen: Stroke, see: Picture, far: float) -> void:
	for contact in see.contacts:
		var at := plot(contact.bearing, contact.distance, far)
		if at == Vector2.INF or contact.kind in [Picture.SURFACE, Picture.MISSILE]:
			continue
		var fresh := .3 + .7 * exp(-Older.since(contact.bearing / SCAN, see.now) * .5)
		on.draw_rect(Rect2(at - Vector2(15, 3.5), Vector2(30, 7)), Color(TRACE, fresh))
		var tick := side(contact.place.y - see.position.y)
		if tick >= 0:
			pen.line(at, at + Vector2(0, -15))
		if tick <= 0:
			pen.line(at, at + Vector2(0, 15))
		if contact.kind == Picture.ALLY: # It answers who it is with a second dash.
			pen.line(at + Vector2(-15, -20), at + Vector2(15, -20))
		pen.flush(on, Color(TRACE, fresh), 1, 4.4)


static func _held(on: Control, pen: Stroke, see: Picture) -> void:
	var off := off_nose(see)
	var at := FIELD.get_center() + Vector2(clampf(off.x * AHEAD, -150, 150), -clampf(off.y * AHEAD, -150, 150))
	for s in [-1, 1]:
		pen.line(at + Vector2(s * 34, 0), at + Vector2(s * WIDE, 0))
		var far := 34 + clampf(see.target.distance * .001, 0, 12) * TICK # They close in with the range.
		pen.line(at + Vector2(s * far, 0), at + Vector2(s * far, -20))
	pen.line(at + Vector2(-15, 0), at + Vector2(15, 0))
	pen.line(at, at + Vector2(0, -24))
	pen.flush(on, TRACE, 1, 5)
	if see.reach > 0: # The two bars in the middle column: the reach of the missile, and the target.
		for share: float in [see.target.distance / see.reach, 1.0]:
			if share <= 1:
				var y := FIELD.end.y - 8 - share * 110
				pen.line(Vector2(FIELD.get_center().x - 11, y), Vector2(FIELD.get_center().x + 11, y))
		pen.flush(on, TRACE, 1, 4)
	if see.shoot and fposmod(see.now, .4) < .28:
		pen.text(Vector2(FIELD.position.x - 8, FIELD.get_center().y + 60), "ПУСК", 24, .5)
		pen.flush(on, RED, 1, 4)
