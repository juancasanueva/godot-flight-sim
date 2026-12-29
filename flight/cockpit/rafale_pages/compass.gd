extends "res://flight/cockpit/rafale_pages/signs.gd"
## HSI: a white rose with the green course to the next waypoint and the magenta one to the nearest
## place to land. The corners say when the jet will be there and with how much fuel.
const MID := Vector2(256, 268)
const RIM := 140.0


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	_rose(on, pen, see)
	var way := see.nav.guidance.get_slice(" ", 0)
	var next := see.nav.route[0] if way and not see.nav.route.is_empty() else Vector2.INF
	var base := home(see)
	if base:
		var line := Vector2.UP.rotated(bearing(see, base[1]) - see.heading)
		for part in [[-RIM, -40], [40, RIM]]:
			pen.line(MID + line * part[0], MID + line * part[1])
		for side in [-1, 1]:
			pen.line(MID + line * RIM, MID + line * (RIM - 15) + line.orthogonal() * side * 8)
		pen.flush(on, MAGENTA, 1, 3)
	if next != Vector2.INF:
		_course(on, pen, bearing(see, next) - see.heading)
	# The jet, and where it really goes.
	pen.path([MID + Vector2(0, -13), MID + Vector2(0, 12)])
	pen.path([MID + Vector2(-14, 1), MID + Vector2(14, 1)])
	pen.path([MID + Vector2(-6, 12), MID + Vector2(6, 12)])
	var drift := Vector2.UP.rotated(atan2(see.path.x, -see.path.z))
	var tip := MID + drift * (RIM - 13)
	pen.path([tip, tip + drift.rotated(2.7) * 12, tip + drift.rotated(-2.7) * 12], true)
	pen.flush(on, AQUA, 1, 3)
	_corner(on, pen, see, way, next, false)
	_corner(on, pen, see, base[0] if base else "", base[1] if base else Vector2.INF, true)
	var fast := ground_speed(see)
	say(on, pen, Vector2(256, 460), "GS %d KT" % fast, 19, AQUA, .5)
	if fast > 40:
		say(on, pen, Vector2(256, 485), "%.1f KG/KM" % (see.systems.flow / (fast * 1.852)), 17, AQUA, .5)


static func _rose(on: Control, pen: Stroke, see: Picture) -> void:
	for i in 72:
		var way := Vector2.UP.rotated(i * TAU / 72 - see.heading)
		if i % 6 == 0:
			continue # A number stands there.
		pen.line(MID + way * (RIM - (13 if i % 2 == 0 else 3)), MID + way * RIM)
	pen.flush(on, PAPER, 1, 3.4)
	for i in 12:
		var turn := i * TAU / 12 - see.heading
		turned(pen, MID + Vector2.UP.rotated(turn) * (RIM - 8), "NESW"[i / 3] if i % 3 == 0 else str(i * 3), 18, turn)
	pen.flush(on, PAPER, 1, 2.8)
	for i in 8:
		var way := Vector2.UP.rotated(i * TAU / 8)
		var tip := MID + way * (RIM + 5)
		var shape := PackedVector2Array([tip, tip + way * 14 + way.orthogonal() * 8, tip + way * 14 - way.orthogonal() * 8])
		if i == 0:
			on.draw_colored_polygon(shape, PAPER)
		else:
			pen.path(shape, true)
	pen.flush(on, PAPER, 1, 2.2)
	say(on, pen, MID + Vector2(0, -RIM - 26), "%03d" % degrees(see.heading), 22, PAPER, .5)


# Two lines side by side, from the tail to the head of the course.
static func _course(on: Control, pen: Stroke, turn: float) -> void:
	var way := Vector2.UP.rotated(turn)
	var side := way.orthogonal() * 5
	for part in [[-RIM + 18, -34], [34, RIM - 40]]:
		pen.path([MID + way * part[0] + side, MID + way * part[1] + side, MID + way * part[1] - side, MID + way * part[0] - side], true)
	pen.path([MID + way * (RIM - 40) + side * 2, MID + way * (RIM - 14), MID + way * (RIM - 40) - side * 2], true)
	pen.line(MID + way * (RIM - 14), MID + way * (RIM - 2))
	pen.flush(on, LIME, 1, 3)


static func _corner(on: Control, pen: Stroke, see: Picture, title: String, to: Vector2, right: bool) -> void:
	var x := 500.0 if right else 12.0
	var align := float(right)
	var tone := MAGENTA if right else LIME
	if to == Vector2.INF:
		say(on, pen, Vector2(x, 74), "NO BASE" if right else "NO ROUTE", 17, AMBER, align)
		return
	var away := to.distance_to(Vector2(see.position.x, see.position.z))
	var seconds := time_to(see, to)
	say(on, pen, Vector2(x, 74), "%03d %s" % [degrees(bearing(see, to)), title], 20, tone, align)
	say(on, pen, Vector2(x, 100), range_text(away) + " KM", 20, tone, align)
	if see.speed < 20:
		return # Standing, it never gets there.
	say(on, pen, Vector2(x, 126), "TTG %d'%02d" % [mini(int(seconds) / 60, 99), int(seconds) % 60], 17, YELLOW, align)
	var left := maxf(0, see.systems.fuel - see.systems.flow * seconds / 3600)
	say(on, pen, Vector2(x, 460), clock(see.hour, seconds), 16, YELLOW, align)
	say(on, pen, Vector2(x, 484), "%d KG" % left, 16, YELLOW, align)
