extends "res://flight/cockpit/mirage_pages/scan.gd"
## RDR: the air ahead. A return fades until the antenna comes back; the nearest one that matters
## gets the cross, with its height, how far away it is and how fast the gap closes.
const PERIOD := 1.9 # Seconds from one side of the scan to the other.


## The antenna from -1 at the left to 1 at the right.
static func antenna(now: float) -> float:
	return 1 - absf(fposmod(now / PERIOD, 2) - 1) * 2


## Seconds since the antenna last crossed a side of the scan, from -1 to 1.
static func since(side: float, now: float) -> float:
	var run := fposmod(now / PERIOD, 2)
	var there := (side + 1) * .5
	return minf(fposmod(run - there, 2), fposmod(run - (2 - there), 2)) * PERIOD


## The contact under the cross: the nearest fighter in the fan, or the nearest aircraft when none is there.
static func tracked(see: Picture) -> Picture.Contact:
	var best: Picture.Contact
	for contact in see.contacts:
		if contact.kind not in [Picture.HOSTILE, Picture.TRAFFIC] or _spot(contact, see) == Vector2.INF:
			continue
		if not best or contact.kind > best.kind or (contact.kind == best.kind and contact.distance < best.distance):
			best = contact
	return best


static func _spot(contact: Picture.Contact, see: Picture) -> Vector2:
	return place(Vector2(contact.place.x, contact.place.z), see)


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	arcs(pen)
	pen.flush(on, GREEN, 1, 3.2)
	level(on, pen, see)
	compass(on, pen, see)
	figures(on, pen, see, "HFR" if see.nav.radar else "SIL")
	if not see.nav.radar:
		pen.text(Vector2(256, 150), "ATT", 30, .5) # The transmitter waits.
		pen.flush(on, GREEN, 1, 3.6)
		return
	var beam := antenna(see.now)
	var way := Vector2.UP.rotated(beam * SCAN)
	on.draw_line(APEX + way * 30, APEX + way * RADIUS, Color(GREEN, .20), 5, true)
	var watched := tracked(see)
	for contact in see.contacts:
		var at := _spot(contact, see)
		if at == Vector2.INF or contact.kind == Picture.SURFACE:
			continue
		var fresh := 1.0 if contact == watched else exp(-since(contact.bearing / SCAN, see.now) * .5)
		on.draw_rect(Rect2(at - Vector2(8, 3), Vector2(16, 6)), Color(WHITE, .25 + .75 * fresh))
		if contact.kind == Picture.ALLY: # It answers the question who it is.
			pen.arc(at, 13, PI, TAU, 14)
			pen.flush(on, Color(GREEN, .3 + .7 * fresh), 1, 3)
	if watched:
		_cross(on, pen, see, watched)


static func _cross(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact) -> void:
	var at := _spot(contact, see)
	for turn in 4:
		var way := Vector2.UP.rotated(turn * PI / 2)
		pen.line(at + way * 13, at + way * 27)
	pen.text(at + Vector2(-34, 9), "%02d" % roundi(contact.place.y * 3.28084 / 1000), 19, 1)
	if contact.speed > 0: # Its course, as a line that leaves the return.
		pen.line(at, at + Vector2.UP.rotated(contact.course - see.heading) * 26)
	pen.flush(on, WHITE, 1, 3.6)
	pen.text(Vector2(492, 412), "PID", 19, 1) # Followed while the search goes on.
	pen.text(Vector2(24, 412), range_text(contact.distance), 19)
	pen.text(Vector2(24, 388), "%03d" % degrees(contact.bearing + see.heading), 19)
	if contact.speed > 0:
		pen.text(Vector2(492, 388), "%d" % see.closure(contact), 19, 1)
	pen.flush(on, GREEN, 1, 3.2)
