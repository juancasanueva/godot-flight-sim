extends RefCounted
## Everything that stands for something on the map: frames as staffs draw them, blue boxes
## and red diamonds, with what is inside drawn into them. Drawn, not loaded.
const Look := preload("res://flight/campaign/screen/look.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Kind := Theatre.Kind

const BOX := Vector2(27, 18)
const DIAMOND := 15.0 # From the middle to a corner.
const PLANE := [Vector2(0, -8), Vector2(1.3, -4), Vector2(1.6, -1.2), Vector2(7.4, 3), Vector2(7.4, 4.6), Vector2(1.7, 3), Vector2(1.4, 5.4),
	Vector2(3.6, 7.2), Vector2(3.6, 8.2), Vector2(0, 7.4), Vector2(-3.6, 8.2), Vector2(-3.6, 7.2), Vector2(-1.4, 5.4), Vector2(-1.7, 3),
	Vector2(-7.4, 4.6), Vector2(-7.4, 3), Vector2(-1.6, -1.2), Vector2(-1.3, -4)]


## The frame of a side around a point, larger by some units.
static func frame(side: int, at := Vector2.ZERO, more := 0.0) -> PackedVector2Array:
	if side == Theatre.BLUE:
		var h := BOX * .5 + Vector2.ONE * more
		return PackedVector2Array([at - h, at + Vector2(h.x, -h.y), at + h, at + Vector2(-h.x, h.y)])
	var d := DIAMOND + more * 1.4
	return PackedVector2Array([at + Vector2(0, -d), at + Vector2(d, 0), at + Vector2(0, d), at + Vector2(-d, 0)])


## A unit of the ground: battalion or battery, or ships.
static func unit(on: CanvasItem, at: Vector2, side: int, kind: String, strength := -1.0, picked := false) -> void:
	var color: Color = Look.SIDES[side]
	if picked:
		on.draw_colored_polygon(frame(side, at, 4), Look.AMBER)
	on.draw_colored_polygon(frame(side, at, 2), Look.INK)
	on.draw_colored_polygon(frame(side, at), color)
	glyph(on, at, side, kind, Look.INK)
	# Size: two strokes for a battalion, one for a battery.
	var top := at.y - (BOX.y * .5 if side == Theatre.BLUE else DIAMOND) - 3
	var strokes := [-2.0, 2.0] if Roster.TROOPS.has(kind) else [0.0]
	for x: float in strokes:
		on.draw_line(Vector2(at.x + x, top - 5), Vector2(at.x + x, top), Look.INK, 4)
		on.draw_line(Vector2(at.x + x, top - 5), Vector2(at.x + x, top), color, 1.8)
	if strength >= 0:
		var low := at.y + (BOX.y * .5 if side == Theatre.BLUE else DIAMOND) + 4
		on.draw_rect(Rect2(at.x - 13.5, low - 1, 27, 4), Look.INK)
		on.draw_rect(Rect2(at.x - 12.5, low, 25 * clampf(strength, .04, 1), 2), color if strength > .5 else Look.AMBER)


static func glyph(on: CanvasItem, at: Vector2, side: int, kind: String, ink: Color) -> void:
	var h := BOX * .5 if side == Theatre.BLUE else Vector2(8.5, 6)
	match kind:
		"Tank":
			_oval(on, at, Vector2(7.5, 4), ink)
		"Rifle":
			on.draw_line(at - h, at + h, ink, 1.5, true)
			on.draw_line(at + Vector2(-h.x, h.y), at + Vector2(h.x, -h.y), ink, 1.5, true)
			_oval(on, at, Vector2(6, 3.2), ink)
		"Guns":
			on.draw_circle(at, 3.2, ink, true, -1, true)
		"Fleet":
			var hull := PackedVector2Array([at + Vector2(-8, 1), at + Vector2(8, 1), at + Vector2(5.5, 5), at + Vector2(-6, 5)])
			on.draw_colored_polygon(hull, ink)
			on.draw_rect(Rect2(at + Vector2(-3, -3), Vector2(6, 4)), ink)
			on.draw_line(at + Vector2(0, -7), at + Vector2(0, -3), ink, 1.5)
		_:
			# Air defence: a dome, and what stands under it.
			var base := at + Vector2(0, h.y - (1.5 if side == Theatre.BLUE else 0.0))
			on.draw_arc(base, 8.5 if side == Theatre.BLUE else 7.5, PI, TAU, 14, ink, 1.6, true)
			match kind:
				"Flak":
					for x: float in [-2.2, 2.2]:
						on.draw_line(base + Vector2(x, 0), base + Vector2(x, -5.5), ink, 1.6)
				"Point", "Avenger":
					on.draw_line(base, base + Vector2(0, -6), ink, 1.8)
				_:
					on.draw_line(base, base + Vector2(0, -6), ink, 1.8)
					on.draw_line(base + Vector2(-3, -3), base + Vector2(0, -7), ink, 1.6, true)
					on.draw_line(base + Vector2(3, -3), base + Vector2(0, -7), ink, 1.6, true)


static func _oval(on: CanvasItem, at: Vector2, r: Vector2, ink: Color) -> void:
	var points := PackedVector2Array()
	for i in 17:
		points.append(at + Vector2.from_angle(TAU * i / 16) * r)
	on.draw_polyline(points, ink, 1.5, true)


## An aircraft: an open arch for ours, a gable for theirs, with the jet pointing its way.
static func flight(on: CanvasItem, at: Vector2, side: int, heading: float, color: Color, task := -1, size := 1.0) -> void:
	on.draw_colored_polygon(_arch(side, at, size, 2), Look.INK)
	on.draw_colored_polygon(_arch(side, at, size, 0), color)
	match task:
		Roster.Task.AWACS:
			on.draw_circle(at, 6.2 * size, Look.INK, false, 1.8, true)
			on.draw_circle(at, 2.2 * size, Look.INK, true, -1, true)
		Roster.Task.TANKER:
			on.draw_line(at + Vector2(-6, -5) * size, at + Vector2(6, -5) * size, Look.INK, 2 * size)
			on.draw_line(at + Vector2(0, -5) * size, at + Vector2(0, 7) * size, Look.INK, 2 * size)
		_:
			plane(on, at, heading, Look.INK, .88 * size)


static func _arch(side: int, at: Vector2, size: float, more: float) -> PackedVector2Array:
	var r := 9.5 * size + more
	var out := PackedVector2Array([at + Vector2(-r, r), at + Vector2(-r, 0)])
	if side == Theatre.RED:
		out.append(at + Vector2(0, -r * 1.25))
	else:
		for i in range(1, 12):
			out.append(at + Vector2.from_angle(PI + PI * i / 12) * r)
	out.append_array([at + Vector2(r, 0), at + Vector2(r, r)])
	return out


## Heading is an angle on the map, 0 to the east.
static func plane(on: CanvasItem, at: Vector2, heading: float, color: Color, size := 1.0) -> void:
	var points := PackedVector2Array()
	for p: Vector2 in PLANE:
		points.append(at + p.rotated(heading + PI / 2) * size)
	on.draw_colored_polygon(points, color)


## A place: airfields with their runways, everything else as a small sign of its kind.
static func place(on: CanvasItem, at: Vector2, kind: int, color: Color, runways := [], open := true) -> void:
	if kind == Kind.AIRFIELD:
		on.draw_circle(at, 11.5, Look.INK, true, -1, true)
		on.draw_circle(at, 9, color, false, 2, true)
		for turn: float in runways:
			var way := Vector2.from_angle(turn - PI / 2) * 12.5
			on.draw_line(at - way, at + way, Look.INK, 6, true)
			on.draw_line(at - way, at + way, color, 2.6, true)
		if not open:
			for s: float in [-1.0, 1.0]:
				on.draw_line(at + Vector2(-8, -8 * s), at + Vector2(8, 8 * s), Look.INK, 5.5, true)
				on.draw_line(at + Vector2(-8, -8 * s), at + Vector2(8, 8 * s), Look.AMBER, 2.4, true)
		return
	if kind == Kind.TOWN:
		on.draw_rect(Rect2(at - Vector2.ONE * 5.5, Vector2.ONE * 11), Look.INK)
		on.draw_rect(Rect2(at - Vector2.ONE * 3.5, Vector2.ONE * 7), color, false, 1.8)
		return
	on.draw_rect(Rect2(at - Vector2.ONE * 9.5, Vector2.ONE * 19), Look.INK)
	on.draw_rect(Rect2(at - Vector2.ONE * 8, Vector2.ONE * 16), color, false, 1.6)
	match kind:
		Kind.RADAR:
			on.draw_arc(at + Vector2(-3, 3), 7.5, -PI / 2, 0, 8, color, 1.6, true)
			on.draw_arc(at + Vector2(-3, 3), 4, -PI / 2, 0, 6, color, 1.6, true)
			on.draw_circle(at + Vector2(-3, 3), 1.6, color, true, -1, true)
		Kind.DEPOT:
			on.draw_arc(at + Vector2(0, -2.6), 4, PI, TAU, 8, color, 1.5, true)
			on.draw_rect(Rect2(at + Vector2(-4, -2.6), Vector2(8, 7)), color)
		Kind.PORT:
			on.draw_line(at + Vector2(0, -5), at + Vector2(0, 5), color, 1.6)
			on.draw_line(at + Vector2(-3, -2.5), at + Vector2(3, -2.5), color, 1.6)
			on.draw_arc(at + Vector2(0, .5), 4.6, .2, PI - .2, 8, color, 1.6, true)
		Kind.HEADQUARTERS:
			on.draw_line(at + Vector2(-4, -5), at + Vector2(-4, 5.5), color, 1.6)
			on.draw_colored_polygon(PackedVector2Array([at + Vector2(-4, -5), at + Vector2(5, -2.5), at + Vector2(-4, .5)]), color)
		Kind.POWER:
			on.draw_polyline(PackedVector2Array([at + Vector2(2, -6), at + Vector2(-3, .5), at + Vector2(2.6, .5), at + Vector2(-2, 6)]), color, 1.7, true)


## Shots are exchanged here.
static func battle(on: CanvasItem, at: Vector2) -> void:
	var star := PackedVector2Array()
	var rim := PackedVector2Array()
	for i in 16:
		var way := Vector2.from_angle(TAU * i / 16 + .2)
		star.append(at + way * (10.0 if i % 2 == 0 else 4.6))
		rim.append(at + way * (12.6 if i % 2 == 0 else 6.6))
	on.draw_colored_polygon(rim, Look.INK)
	on.draw_colored_polygon(star, Look.AMBER)
	on.draw_circle(at, 2.4, Look.WHITE, true, -1, true)


## A broad arrow along a bend, for units on the march; full for an attack.
static func arrow(on: CanvasItem, from: Vector2, to: Vector2, color: Color, attack: bool) -> void:
	var far := from.distance_to(to)
	if far < 14:
		return
	var way := from.direction_to(to)
	var side := way.orthogonal() * minf(far * .12, 16)
	var spine := PackedVector2Array()
	for i in 9:
		var t := i / 8.0 * maxf(.1, 1 - 9 / far)
		spine.append(from.lerp(to, t) + side * 4 * t * (1 - t))
	var wide := 3.4 if attack else 1.6
	on.draw_polyline(spine, Color(Look.INK, color.a), wide + 3, true)
	on.draw_polyline(spine, color, wide, true)
	var head := spine[-2].direction_to(spine[-1])
	var tip := spine[-1] + head * 9
	var wing := head.orthogonal() * (7.5 if attack else 5.0)
	on.draw_colored_polygon(PackedVector2Array([tip + head * 2, spine[-1] - head * 3 + wing * 1.25, spine[-1] - head * 3 - wing * 1.25]), Color(Look.INK, color.a))
	on.draw_colored_polygon(PackedVector2Array([tip, spine[-1] - head * 2 + wing, spine[-1] - head * 2 - wing]), color)


## The pattern of whoever waits in the air.
static func racetrack(on: CanvasItem, from: Vector2, to: Vector2, r: float, color: Color, width := 2.0) -> void:
	var way := from.direction_to(to).angle()
	var points := PackedVector2Array()
	for i in 9:
		points.append(to + Vector2.from_angle(way - PI / 2 + PI * i / 8) * r)
	for i in 9:
		points.append(from + Vector2.from_angle(way + PI / 2 + PI * i / 8) * r)
	points.append(points[0])
	on.draw_polyline(points, color, width, true)


## Words on a dark plate.
static func label(on: CanvasItem, at: Vector2, words: String, color: Color, font: Font = Look.TEXT, size := 17) -> void:
	on.draw_rect(Rect2(at + Vector2(-5, -16), Vector2(Look.wide(words, size, font) + 10, 21)), Color(Look.INK, .86))
	Look.write(on, at, words, size, color, font)
