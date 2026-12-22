extends "res://flight/cockpit/viper_pages/look.gd"
## FCR: what the nose radar sees, bearing across and range up, as on the real B-scope.
const SCOPE := Rect2(66, 92, 356, 336)
const SCAN := PI / 3 # Half the width of the scan.
const PERIOD := 2.6 # Seconds from one side to the other.


## Where a contact appears, or Vector2.INF outside the scan.
static func plot(bearing: float, distance: float, reach: float, scope := SCOPE) -> Vector2:
	if absf(bearing) > SCAN or distance > reach:
		return Vector2.INF
	return Vector2(scope.get_center().x + bearing / SCAN * scope.size.x * .5, scope.end.y - distance / reach * scope.size.y)


static func draw(on: Control, pen: Stroke, see: Picture) -> void:
	var reach := see.nav.km * 1000.0
	if not see.nav.radar:
		pen.text(SCOPE.get_center(), "FCR", 40, .5)
		pen.text(SCOPE.get_center() + Vector2(0, 50), "STANDBY", 30, .5)
		pen.flush(on, AMBER, 1, 3.4)
		return
	_grid(on, pen, see)
	var locked := see.target
	for contact in see.contacts:
		var at := plot(contact.bearing, contact.distance, reach)
		if at == Vector2.INF:
			continue
		var color := tint(contact)
		if contact.kind == Picture.MISSILE:
			on.draw_circle(at, 7 + 3 * sin(see.now * 18), RED, true, -1, true)
			continue
		var turn := contact.course - see.heading
		if contact.locked:
			on.draw_circle(at, 21, Color(RED, .2), true, -1, true)
			on.draw_arc(at, 21, 0, TAU, 28, RED, 3.4, true)
			pen.line(at + Vector2.UP.rotated(turn) * 21, at + Vector2.UP.rotated(turn) * 44)
			pen.flush(on, RED, 1, 3.4)
			aircraft(on, at, turn, 13, WHITE)
		elif contact.kind == Picture.TRAFFIC:
			on.draw_rect(Rect2(at - Vector2(5, 4), Vector2(10, 8)), color)
		else:
			on.draw_rect(Rect2(at - Vector2(10, 7), Vector2(20, 14)), color)
			pen.line(at, at + Vector2.UP.rotated(turn) * 26)
			pen.flush(on, color, 1, 3)
	if locked:
		pen.text(Vector2(28, 42), locked.label, 28)
		pen.text(Vector2(484, 42), range_text(locked.distance) + " KM", 28, 1)
		pen.flush(on, RED, 1, 3.6)
		pen.text(Vector2(28, 74), "%03d'" % degrees(locked.course), 20)
		if locked.speed > 0:
			pen.text(Vector2(256, 74), "%+d KT" % see.closure(locked), 20, .5)
		pen.text(Vector2(484, 74), "%.1f KFT" % (locked.place.y * .00328084), 20, 1)
		pen.flush(on, WHITE, 1, 2.6)
	else:
		pen.text(Vector2(28, 46), "RWS", 26)
		pen.text(Vector2(484, 46), "%d KM" % see.nav.km, 30, 1)
		pen.flush(on, GREEN, 1, 3.2)
	_zone(on, pen, see, reach)
	if see.shoot and fposmod(see.now, .4) < .26:
		tab(on, Vector2(SCOPE.get_center().x, SCOPE.end.y - 40), "SHOOT", 30, RED)


static func _grid(on: Control, pen: Stroke, see: Picture) -> void:
	on.draw_rect(SCOPE, Color("04160e"))
	pen.box(SCOPE)
	pen.flush(on, DIM, 1, 2.6)
	for i in range(1, 4):
		var x := SCOPE.position.x + SCOPE.size.x * i / 4
		var y := SCOPE.position.y + SCOPE.size.y * i / 4
		pen.line(Vector2(x, SCOPE.position.y), Vector2(x, SCOPE.end.y))
		pen.line(Vector2(SCOPE.position.x, y), Vector2(SCOPE.end.x, y))
	pen.flush(on, Color(DIM, .4), 1, 1.6)
	# The antenna sweeps to and fro and lights what it passes.
	var swing := pingpong(see.now / PERIOD, 1)
	var way := 1.0 if fposmod(see.now / PERIOD, 2) < 1 else -1.0
	var x := SCOPE.position.x + SCOPE.size.x * swing
	for i in 12:
		var behind := x - way * i * 7
		if behind > SCOPE.position.x and behind < SCOPE.end.x:
			on.draw_line(Vector2(behind, SCOPE.position.y + 2), Vector2(behind, SCOPE.end.y - 2), Color(GREEN, .20 - .016 * i), 7)
	pen.path([Vector2(x - 9, SCOPE.end.y + 12), Vector2(x + 9, SCOPE.end.y + 12)])
	pen.line(Vector2(x, SCOPE.end.y + 12), Vector2(x, SCOPE.end.y + 1))
	pen.flush(on, CYAN, 1, 3)
	# Attitude on the scope, so the pilot can fly while looking at it.
	var middle := SCOPE.get_center() + Vector2(0, clampf(see.panel.pitch * 190, -140, 140))
	for side in [-1, 1]:
		pen.line(middle + Vector2(38 * side, 0).rotated(see.panel.bank), middle + Vector2(150 * side, 0).rotated(see.panel.bank))
		pen.line(middle + Vector2(38 * side, 0).rotated(see.panel.bank), middle + Vector2(38 * side, 12).rotated(see.panel.bank))
	pen.flush(on, Color(CYAN, .8), 1, 2.8)


# Launch zone of the selected missile beside the scope, with the target sliding along it.
static func _zone(on: Control, pen: Stroke, see: Picture, reach: float) -> void:
	if see.reach <= 0:
		return
	const X := 444.0
	var top := SCOPE.end.y - minf(see.reach / reach, 1) * SCOPE.size.y
	pen.path([Vector2(X + 12, top), Vector2(X, top), Vector2(X, SCOPE.end.y), Vector2(X + 12, SCOPE.end.y)])
	pen.flush(on, GREEN, 1, 3)
	if see.target:
		var y := SCOPE.end.y - minf(see.target.distance / reach, 1) * SCOPE.size.y
		var color := RED if see.target.distance <= see.reach else AMBER
		on.draw_colored_polygon([Vector2(X + 3, y), Vector2(X + 22, y - 11), Vector2(X + 22, y + 11)], color)
	var seconds := see.impact()
	if seconds >= 0:
		pen.text(Vector2(500, SCOPE.position.y + 24), "%02d" % ceili(seconds), 26, 1)
		pen.flush(on, WHITE, 1, 3.2)
