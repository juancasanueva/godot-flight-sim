extends "res://flight/cockpit/flanker_pages/flight.gd"
## The right window of the wide display: speed, attitude and height above, course and climb below (PFD),
## or a second moving map (MAP).
const Signs := preload("res://flight/cockpit/felon_pages/signs.gd")
const HEAVEN := Color("4b52dc")
const GROUND := Color("6c4322")
const TAPE := Color("44484b")
const DISC := Vector2(258, 222)
const HALF_ := Vector2(112, 152)
const DEG := 6.3 # Pixels of a degree of pitch.
const SPEED := Rect2(12, 80, 80, 292)
const HEIGHT := Rect2(418, 80, 86, 292)
const ROSE := Vector2(258, 578)
const ROSE_R := 118.0


func _init() -> void:
	super()
	titles = ["PFD", "MAP"]
	area = Vector2(515.7, 768)
	alarm_tab = Vector2(130, 15)
	back = Signs.NIGHT


func legends() -> Array:
	var list := [[BOTTOM, 3, "PFD", to(GAUGES), page == GAUGES], [BOTTOM, 4, "MAP", to(TSD), page == TSD]]
	if page == TSD:
		list += [[RIGHT, 6, "+", RANGE_KEY, false], [RIGHT, 7, "-", RANGE_KEY, false]]
	return list


func spot(edge: int, i: int) -> Vector2:
	match edge:
		TOP: return Vector2(87.4 + i * 87.33, 0)
		BOTTOM: return Vector2(80.6 + i * 87.33, area.y)
		RIGHT: return Vector2(area.x, 67.7 + i * 90.35)
	return Vector2(-999, 0)


func _ready() -> void:
	super()
	Signs.border(self)


func refresh() -> void:
	super()
	_ink.modulate = Color.WHITE # Its ground is dark already.


func _body(pen: Look.Stroke) -> void:
	pen.line(Vector2(0, 34), Vector2(0, 740))
	pen.flush(_ink, Color(Signs.LINE, .75), 1, 1.8)
	if page == TSD:
		super(pen)
		return
	_attitude(pen)
	_speeds(pen)
	_heights(pen)
	_compass(pen)
	_rise(pen)
	_figures(pen)


# --- Attitude ---------------------------------------------------------------------------

func _attitude(pen: Look.Stroke) -> void:
	var rim := PackedVector2Array()
	for i in 72:
		var way := Vector2.from_angle(i * TAU / 72) * HALF_.y
		rim.append(DISC + Vector2(clampf(way.x, -HALF_.x, HALF_.x), way.y))
	var tilt := Vector2.RIGHT.rotated(see.panel.bank)
	var down := Vector2.DOWN.rotated(see.panel.bank)
	var level := DISC + down * clampf(rad_to_deg(see.panel.pitch) * DEG, -900, 900)
	_ink.draw_colored_polygon(rim, HEAVEN)
	for part in Geometry2D.intersect_polygons(rim, PackedVector2Array([level - tilt * 900, level + tilt * 900, level + tilt * 900 + down * 2600, level - tilt * 900 + down * 2600])):
		_ink.draw_colored_polygon(part, GROUND)
	for i in range(-36, 37):
		var at := level - down * i * 2.5 * DEG
		if absf((at - DISC).y) > HALF_.y * .80 or absf((at - DISC).x) > HALF_.x * .5:
			continue
		var half := 104.0 if i == 0 else (38.0 if i % 4 == 0 else (20.0 if i % 2 == 0 else 10.0))
		for s in [-1, 1]:
			var end: Vector2 = at + tilt * s * half
			if i == 0: # The horizon ends at the rim.
				end.x = clampf(end.x, DISC.x - HALF_.x, DISC.x + HALF_.x)
			pen.line(at, end)
		if i % 4 == 0 and i:
			for s in [-1, 1]:
				pen.text(at + tilt * s * 60 + Vector2(0, 7), str(absi(i * 5 / 2)), 15, .5)
	pen.flush(_ink, Look.WHITE, 1, 2.4)
	_ink.draw_polyline(rim + PackedVector2Array([rim[0]]), Signs.LINE, 2.2, true)
	# Bank above the disc: the marks stand still and the white triangle moves.
	for mark in [-60, -45, -30, -20, -10, 10, 20, 30, 45, 60]:
		var way := Vector2.UP.rotated(deg_to_rad(mark))
		pen.line(DISC + way * (HALF_.y + 3), DISC + way * (HALF_.y + (17 if mark % 30 == 0 else 10)))
	pen.path([DISC + Vector2(0, -HALF_.y - 2), DISC + Vector2(-9, -HALF_.y - 18), DISC + Vector2(9, -HALF_.y - 18)], true)
	pen.flush(_ink, Signs.LINE, 1, 2.2)
	var top := Vector2.UP.rotated(clampf(see.panel.bank, -1.2, 1.2))
	_ink.draw_colored_polygon([DISC + top * (HALF_.y - 3), DISC + top * (HALF_.y - 19) + top.orthogonal() * 9, DISC + top * (HALF_.y - 19) - top.orthogonal() * 9], Look.WHITE)
	# The jet itself.
	for s in [-1, 1]:
		_ink.draw_colored_polygon([DISC + Vector2(s * 2, 0), DISC + Vector2(s * 62, 28), DISC + Vector2(s * 36, 24), DISC + Vector2(s * 2, 14)], Color("16140a"))
		_ink.draw_polyline([DISC, DISC + Vector2(s * 62, 28), DISC + Vector2(s * 36, 24), DISC + Vector2(0, 14), DISC], Signs.YELLOW, 2.8, true)
		_ink.draw_rect(Rect2(DISC + Vector2(s * 96 - 14, -4), Vector2(28, 8)), Color("16140a"))
		_ink.draw_rect(Rect2(DISC + Vector2(s * 96 - 14, -4), Vector2(28, 8)), Signs.YELLOW, false, 2.4)
	var above := see.panel.clearance_ft * .3048
	if above < 1500:
		var box := Rect2(DISC.x - 40, DISC.y + 104, 80, 32)
		_ink.draw_rect(box, GROUND)
		Signs.framed(_ink, pen, box, str(roundi(above)), 21, Signs.LIME, .5, 3.2)
	if see.panel.sink_warning:
		Look.tab(_ink, DISC + Vector2(0, -74), "PULL UP", 27, Look.RED)


# --- Tapes ------------------------------------------------------------------------------

func _speeds(pen: Look.Stroke) -> void:
	const PER := .62 # Pixels of 1 km/h.
	var speed := see.indicated * 3.6
	_ink.draw_rect(SPEED, TAPE)
	pen.path([SPEED.position, Vector2(SPEED.end.x, SPEED.position.y), SPEED.end, Vector2(SPEED.position.x, SPEED.end.y)])
	for i in range(floori((speed - 240) / 50), ceili((speed + 240) / 50) + 1):
		var y := SPEED.get_center().y - (i * 50 - speed) * PER
		if i < 0 or y < SPEED.position.y + 10 or y > SPEED.end.y - 8:
			continue
		pen.line(Vector2(SPEED.end.x, y), Vector2(SPEED.end.x - (14 if i % 2 == 0 else 8), y))
		if i % 2 == 0:
			pen.text(Vector2(SPEED.end.x - 20, y + 7), str(i * 50), 15, 1)
	pen.flush(_ink, Signs.LINE, 1, 2.2)
	_pointer(pen, Rect2(SPEED.position.x - 6, SPEED.get_center().y - 20, 84, 40), 1, str(roundi(speed)))
	Signs.framed(_ink, pen, Rect2(SPEED.position.x, 42, 80, 30), "M %.2f" % see.systems.mach, 13, Signs.CYAN_)
	say(pen, Vector2(SPEED.get_center().x, 392), "KM/H", 13, Signs.LINE, .5, 2.2)


func _heights(pen: Look.Stroke) -> void:
	const PER := .24 # Pixels of 1 m.
	var high := see.position.y
	var middle := HEIGHT.get_center().y
	_ink.draw_rect(HEIGHT, TAPE)
	# Below the ground the tape is brown.
	var land := clampf(middle + see.panel.clearance_ft * .3048 * PER, HEIGHT.position.y, HEIGHT.end.y)
	_ink.draw_rect(Rect2(HEIGHT.position.x, land, HEIGHT.size.x, HEIGHT.end.y - land), GROUND)
	pen.path([HEIGHT.end, HEIGHT.position + Vector2(0, HEIGHT.size.y), HEIGHT.position, Vector2(HEIGHT.end.x, HEIGHT.position.y)])
	for i in range(floori((high - 620) / 100), ceili((high + 620) / 100) + 1):
		var y := middle - (i * 100 - high) * PER
		if y < HEIGHT.position.y + 10 or y > HEIGHT.end.y - 8:
			continue
		pen.line(Vector2(HEIGHT.position.x, y), Vector2(HEIGHT.position.x + (14 if i % 5 == 0 else 8), y))
		if i % 5 == 0:
			pen.text(Vector2(HEIGHT.position.x + 20, y + 7), str(i * 100), 15)
	pen.flush(_ink, Signs.LINE, 1, 2.2)
	_pointer(pen, Rect2(HEIGHT.position.x + 4, middle - 20, 88, 40), -1, str(roundi(high)))
	Signs.framed(_ink, pen, Rect2(HEIGHT.position.x, 42, 86, 30), "H M", 16, Signs.CYAN_)
	say(pen, Vector2(HEIGHT.end.x, 392), "760 MM", 13, Signs.CYAN_, 1, 2.2)


# Black box with a point towards the attitude.
func _pointer(pen: Look.Stroke, box: Rect2, side: int, words: String) -> void:
	var x := box.end.x if side > 0 else box.position.x
	var shape := PackedVector2Array([Vector2(x, box.position.y), Vector2(x + side * 12, box.get_center().y), Vector2(x, box.end.y),
		Vector2(box.position.x if side > 0 else box.end.x, box.end.y), Vector2(box.position.x if side > 0 else box.end.x, box.position.y)])
	_ink.draw_colored_polygon(shape, Color("020303"))
	pen.path(shape, true)
	pen.flush(_ink, Signs.LINE, 1, 2.2)
	say(pen, Vector2(box.get_center().x, box.get_center().y + 12), words, 24, Signs.LIME, .5, 3.8)


# --- Course -----------------------------------------------------------------------------

func _compass(pen: Look.Stroke) -> void:
	for i in 72:
		var way := Vector2.UP.rotated(i * TAU / 72 - see.heading)
		pen.line(ROSE + way * ROSE_R, ROSE + way * (ROSE_R - (15 if i % 6 == 0 else (11 if i % 2 == 0 else 6))))
	pen.flush(_ink, Signs.LINE, 1, 2)
	for i in 12:
		var turn := i * TAU / 12 - see.heading
		_ink.draw_set_transform(ROSE + Vector2.UP.rotated(turn) * (ROSE_R - 32), turn)
		pen.text(Vector2(0, 8), "NESW"[i / 3] if i % 3 == 0 else str(i * 3), 16, .5)
		pen.flush(_ink, Signs.LINE, 1, 2.5)
	_ink.draw_set_transform(Vector2.ZERO)
	var top := ROSE + Vector2(0, -ROSE_R - 3)
	pen.path([top, top + Vector2(-10, -15), top + Vector2(10, -15)], true)
	for quarter: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.DOWN]:
		pen.line(ROSE + quarter * (ROSE_R + 3), ROSE + quarter * (ROSE_R + 14))
	pen.flush(_ink, Signs.LINE, 1, 2.2)
	# Runways nearby in red, the way to go in green and the wind of the turn in cyan.
	var point := goal(see)
	if point != Vector2.INF:
		var way := Vector2.UP.rotated(deg_to_rad(way_to(see, point).x) - see.heading)
		_ink.draw_line(ROSE + way * 30, ROSE + way * 70, Signs.LIME, 5, true)
		_ink.draw_colored_polygon([ROSE + way * 90, ROSE + way * 66 + way.orthogonal() * 11, ROSE + way * 66 - way.orthogonal() * 11], Signs.LIME)
		_ink.draw_line(ROSE - way * 34, ROSE - way * 86, Signs.LIME, 5, true)
	var nearest := _strip()
	if nearest != Vector2.INF:
		var line := nearest.rotated(-see.heading) * 60
		for s in [-1, 1]:
			_ink.draw_line(ROSE - line + line.orthogonal().normalized() * s * 6, ROSE + line + line.orthogonal().normalized() * s * 6, Color("d0251d"), 2.6, true)
	Look.aircraft(_ink, ROSE, 0, 15, Signs.NIGHT)
	pen.path([ROSE + Vector2(0, -15), ROSE + Vector2(10, 12), ROSE + Vector2(0, 6), ROSE + Vector2(-10, 12)], true)
	pen.flush(_ink, Signs.LINE, 1, 2.4)


# Direction of the runway that is nearest, north up.
func _strip() -> Vector2:
	var own := Vector2(see.position.x, see.position.z)
	var best := Vector2.INF
	var near := INF
	for strip in see.nav.runways():
		var gap := own.distance_to((strip[0] + strip[1]) * .5)
		if gap < near:
			near = gap
			best = ((strip[1] as Vector2) - strip[0]).normalized()
	return best


# Half a scale at the right: tens of metres per second.
func _rise(pen: Look.Stroke) -> void:
	var hub := Vector2(570, ROSE.y)
	const R := 132.0
	const SPAN := .88
	for i in range(-6, 7):
		var way := Vector2.LEFT.rotated(i / 6.0 * SPAN)
		pen.line(hub + way * R, hub + way * (R - (11 if i % 2 == 0 else 6)))
		if i % 2 == 0:
			pen.text(hub + way * (R + 13) + Vector2(0, 6), str(absi(i * 5)), 14, .5)
	pen.arc(hub, R, PI - SPAN, PI + SPAN, 40)
	pen.flush(_ink, Signs.LINE, 1, 2.1)
	var hand := Vector2.LEFT.rotated(clampf(see.panel.climb / 30, -1.05, 1.05) * SPAN)
	_ink.draw_line(hub + hand * (R - 72), hub + hand * (R - 6), Signs.LIME, 4, true)
	_ink.draw_colored_polygon([hub + hand * (R - 1), hub + hand * (R - 17) + hand.orthogonal() * 7, hub + hand * (R - 17) - hand.orthogonal() * 7], Signs.LIME)
	say(pen, Vector2(506, 724), "VY %+d" % roundi(see.panel.climb), 16, Signs.LIME, 1)


func _figures(pen: Look.Stroke) -> void:
	var point := goal(see)
	var way := way_to(see, point) if point != Vector2.INF else Vector2.ZERO
	var name_ := "RWY" if see.nav.route.is_empty() else "WPT"
	say(pen, Vector2(12, 426), "%03d CRS" % int(way.x) if point != Vector2.INF else "--- CRS", 16, Signs.LIME)
	say(pen, Vector2(12, 450), name_, 16, Signs.LIME)
	say(pen, Vector2(12, 474), "%s KM" % Look.range_text(way.y) if point != Vector2.INF else "--.- KM", 16, Signs.YELLOW)
	say(pen, Vector2(12, 672), "A %.1f" % see.systems.alpha, 17, Look.RED if see.systems.alpha > see.systems.STEEP else Look.WHITE)
	say(pen, Vector2(12, 698), "N %.1f" % see.systems.load, 17, Look.RED if see.systems.lit("MANEUVER") else Look.WHITE)
	say(pen, Vector2(12, 726), "HDG", 14, Signs.LINE, 0, 2.3)
	say(pen, Vector2(60, 726), "%03d" % Look.degrees(see.heading), 19, Signs.CYAN_, 0, 3)
	say(pen, Vector2(506, 426), "GSPD", 13, Signs.LINE, 1, 2.2)
	say(pen, Vector2(506, 448), str(roundi(see.speed * 3.6 * cos(asin(clampf((see.frame * see.path).y, -1, 1))))), 17, Signs.YELLOW, 1)
