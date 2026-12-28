extends "res://flight/cockpit/flanker_page.gd"
## Left half of the right display: the flight instruments on their light panel (PFD), or a
## second moving map (TSD).
enum { GAUGES, TSD }
const BOARD := Color("a9adac")
const DARK := Color("14181a")
const SKY := Color("1c46c0")
const EARTH := Color("66301a")
const BALL := Vector2(276, 226)
const HALF := Vector2(142, 158)
const DEGREE_ := 5.6 # Pixels.
const HERE := Vector2(256, 470)
const RING := 320.0


func _init() -> void:
	titles = ["PFD", "TSD"]
	map_page = TSD
	pod_page = -1
	engine_page = GAUGES
	area = Vector2(512, 768)
	super()


func legends() -> Array:
	var list := [[BOTTOM, 4, "PFD", to(GAUGES), page == GAUGES], [BOTTOM, 5, "TSD", to(TSD), page == TSD]]
	if page == TSD:
		list += [[LEFT, 6, "+", RANGE_KEY, false], [LEFT, 7, "-", RANGE_KEY, false]]
	return list


func refresh() -> void:
	super()
	# The light panel would blind the pilot at night.
	_ink.modulate = Color(.46, .46, .44) if see.panel.night and page == GAUGES else Color.WHITE


func _lay(chart: Control) -> void:
	chart.modulate = Color(.62, .66, .64) * (.5 if see.panel.night else 1.0)
	Chart.place(chart, see, HERE, RING)


func _body(pen: Look.Stroke) -> void:
	if page == TSD:
		_ink.draw_rect(Rect2(0, area.y - 34, area.x, 34), Look.BACK)
		_map(pen)
		return
	_ink.draw_rect(Rect2(0, 0, area.x, area.y - 34), BOARD)
	_ball(pen)
	_loads(pen)
	_climb(pen)
	var speed := see.speed * 3.6
	for i in 3:
		var y := 432 + i * 25
		var row: Array = [["VT", str(roundi(speed))], ["VI", str(roundi(_indicated()))], ["M", "%.2f" % see.systems.mach]][i]
		print_(pen, Vector2(10, y), row[0], 17)
		_box(pen, Rect2(38, y - 20, 76, 23), row[1], 17)
	print_(pen, Vector2(396, 432), "H", 19)
	_box(pen, Rect2(420, 410, 86, 27), str(roundi(see.position.y)), 19)
	print_(pen, Vector2(396, 460), "HR", 16)
	_box(pen, Rect2(430, 442, 76, 22), str(roundi(see.panel.clearance_ft * .3048)) if see.panel.clearance_ft < 4900 else "----", 16)
	_dial(pen, Vector2(104, 584), 88, 12, 1, _indicated() / 100, -1.0, "VI", 12)
	_dial(pen, Vector2(408, 584), 88, 10, 1, fposmod(see.position.y, 1000) / 100, fposmod(see.position.y, 10000) / 1000, "H", 10)
	_course(pen, Vector2(256, 632), 78)
	print_(pen, Vector2(504, 700), "760.0 MM", 15, 1)
	print_(pen, Vector2(504, 722), "1013.2 MB", 15, 1)
	var point := goal(see)
	if point != Vector2.INF:
		var way := way_to(see, point)
		print_(pen, Vector2(10, 700), "RWY" if see.nav.route.is_empty() else "WPT %d" % see.nav.route.size(), 15)
		print_(pen, Vector2(10, 722), "%s KM" % Look.range_text(way.y), 15)


# Share of the sea level density, for the indicated speed.
# As the head-up display shows it, in km/h.
func _indicated() -> float:
	return see.indicated * 3.6 if see.realistic else see.speed * 3.6 * sqrt(_density())


func _density() -> float:
	return pow(maxf(.1, 1 - 2.2558e-5 * see.position.y), 4.256)


func print_(pen: Look.Stroke, at: Vector2, words: String, height: float, align := 0.0, tone := DARK) -> void:
	pen.text(at, words, height, align)
	pen.flush(_ink, tone, 1, 2.4)


func _box(pen: Look.Stroke, box: Rect2, words: String, height: float) -> void:
	_ink.draw_rect(box, Color("eceeec"))
	_ink.draw_rect(box, DARK, false, 1.6)
	print_(pen, Vector2(box.end.x - 6, box.get_center().y + height * .5), words, height, 1)


# Sky over earth, cut round at the top and the foot.
func _ball(pen: Look.Stroke) -> void:
	var rim := PackedVector2Array()
	for i in 64:
		var way := Vector2.from_angle(i * TAU / 64)
		rim.append(BALL + Vector2(clampf(way.x * 1.22, -1, 1) * HALF.x, way.y * HALF.y))
	var tilt := Vector2.RIGHT.rotated(see.panel.bank)
	var down := Vector2.DOWN.rotated(see.panel.bank)
	var level := BALL + down * clampf(rad_to_deg(see.panel.pitch) * DEGREE_, -900, 900)
	_ink.draw_colored_polygon(rim, SKY)
	for part in Geometry2D.intersect_polygons(rim, PackedVector2Array([level - tilt * 900, level + tilt * 900, level + tilt * 900 + down * 2400, level - tilt * 900 + down * 2400])):
		_ink.draw_colored_polygon(part, EARTH)
	var inner := Rect2(BALL - HALF * Vector2(.80, .74), HALF * Vector2(1.6, 1.36))
	for i in range(-18, 19):
		var at := level - down * i * 5 * DEGREE_
		if not inner.has_point(at):
			continue
		var half := 118.0 if i == 0 else (34.0 if i % 2 == 0 else 16.0)
		_ink.draw_line(at - tilt * half, at + tilt * half, Look.WHITE, 3.4 if i == 0 else 2.6, true)
		if i % 2 == 0 and i:
			pen.text(at + tilt * 54 + Vector2(0, 8), str(absi(i * 5)), 16, .5)
			pen.text(at - tilt * 54 + Vector2(0, 8), str(absi(i * 5)), 16, .5)
	pen.flush(_ink, Look.WHITE, 1, 2.6)
	for mark in [-60, -45, -30, -15, 0, 15, 30, 45, 60]:
		var way := Vector2.DOWN.rotated(deg_to_rad(mark))
		pen.line(BALL + way * 128, BALL + way * (146 if mark % 30 == 0 else 138))
	pen.flush(_ink, Look.WHITE, 1, 2.8)
	var foot := Vector2.DOWN.rotated(clampf(see.panel.bank, -1.15, 1.15))
	_ink.draw_colored_polygon([BALL + foot * 126, BALL + foot * 110 + foot.orthogonal() * 8, BALL + foot * 110 - foot.orthogonal() * 8], YELLOW)
	_ink.draw_polyline(rim + PackedVector2Array([rim[0]]), DARK, 3, true)
	# The jet itself does not move.
	for s in [-1, 1]:
		_ink.draw_polyline([BALL + Vector2(s * 104, 0), BALL + Vector2(s * 44, 0), BALL + Vector2(s * 30, 15), BALL + Vector2(s * 16, 0)], DARK, 8, true)
		_ink.draw_polyline([BALL + Vector2(s * 104, 0), BALL + Vector2(s * 44, 0), BALL + Vector2(s * 30, 15), BALL + Vector2(s * 16, 0)], YELLOW, 5, true)
	_ink.draw_circle(BALL, 5, YELLOW, true, -1, true)
	if see.panel.sink_warning:
		Look.tab(_ink, BALL + Vector2(0, -70), "PULL UP", 26, Look.RED)


# Load at the far left and angle of attack beside it.
func _loads(pen: Look.Stroke) -> void:
	const TOP_ := 62.0
	const FOOT := 392.0
	var column := Rect2(6, TOP_ - 22, 112, FOOT - TOP_ + 44)
	_ink.draw_rect(column, Color("e6e8e6"))
	_ink.draw_rect(column, DARK, false, 1.6)
	var y := func(g: float) -> float: return remap(clampf(g, -1.5, 9.5), 9, -1, TOP_, FOOT)
	_ink.draw_line(Vector2(40, y.call(9.5)), Vector2(40, y.call(8)), Color("c01818"), 5)
	_ink.draw_line(Vector2(40, y.call(-1)), Vector2(40, y.call(-1.5)), Color("c01818"), 5)
	for i in range(-1, 10):
		pen.line(Vector2(40, y.call(i)), Vector2(33, y.call(i)))
		if i % 2 or i == 0:
			pen.text(Vector2(28, y.call(i) + 7), str(i), 14, 1)
	pen.line(Vector2(40, y.call(8)), Vector2(40, y.call(-1)))
	var a := func(angle: float) -> float: return remap(clampf(angle, -11, 31), 30, -10, TOP_, FOOT)
	for i in range(-2, 7):
		pen.line(Vector2(80, a.call(i * 5)), Vector2(72 if i % 2 == 0 else 76, a.call(i * 5)))
		if i % 2 == 0:
			pen.text(Vector2(113, a.call(i * 5) + 7), str(i * 5), 14, 1)
	pen.line(Vector2(80, TOP_), Vector2(80, FOOT))
	print_(pen, Vector2(28, TOP_ - 28), "G", 16, .5)
	print_(pen, Vector2(92, TOP_ - 28), "A", 16, .5)
	for item in [[y.call(see.systems.load), 44.0, 1], [a.call(see.systems.alpha), 70.0, -1]]:
		var tip := Vector2(item[1], item[0])
		_ink.draw_colored_polygon([tip, tip + Vector2(item[2] * 13, -8), tip + Vector2(item[2] * 13, 8)], Color("c01818"))


# Half a dial at the right: metres per second up and down.
func _climb(pen: Look.Stroke) -> void:
	var hub := Vector2(512, BALL.y)
	const R := 84.0
	_ink.draw_circle(hub, R, Color("eceeec"), true, -1, true)
	_ink.draw_arc(hub, R, PI * .5, PI * 1.5, 40, DARK, 2.4, true)
	for i in range(-6, 7):
		var way := Vector2.LEFT.rotated(i * PI * .5 / 7)
		pen.line(hub + way * R, hub + way * (R - (13 if i % 2 == 0 else 8)))
		if i % 3 == 0:
			pen.text(hub + way * (R - 27) + Vector2(0, 6), str(absi(i * 10)), 13, .5)
	pen.flush(_ink, DARK, 1, 2.2)
	var hand := Vector2.LEFT.rotated(clampf(see.panel.climb / 10, -6.4, 6.4) * PI * .5 / 7)
	_ink.draw_line(hub, hub + hand * (R - 10), Color("c01818"), 5, true)
	print_(pen, Vector2(506, BALL.y + R + 24), "VY %d" % roundi(see.panel.climb), 16, 1)


# White dial with `marks` numbers around it and one or two hands.
func _dial(pen: Look.Stroke, hub: Vector2, r: float, marks: int, each: int, long: float, short: float, title: String, whole: float) -> void:
	_ink.draw_circle(hub, r, Color("eceeec"), true, -1, true)
	_ink.draw_arc(hub, r, 0, TAU, 60, DARK, 2.6, true)
	for i in marks * 2:
		var way := Vector2.UP.rotated(i * PI / marks)
		pen.line(hub + way * r, hub + way * (r - (11 if i % 2 == 0 else 6)))
		if i % 2 == 0:
			pen.text(hub + way * (r - 24) + Vector2(0, 7), str(i / 2 * each), 14, .5)
	pen.text(hub + Vector2(0, 34), title, 14, .5)
	pen.flush(_ink, DARK, 1, 2.3)
	if short >= 0:
		_ink.draw_line(hub, hub + Vector2.UP.rotated(short / 10 * TAU) * r * .5, DARK, 7, true)
	_ink.draw_line(hub, hub + Vector2.UP.rotated(minf(long, whole * 1.95) / whole * TAU) * r * .84, DARK, 4, true)
	_ink.draw_circle(hub, 6, DARK, true, -1, true)


func _course(pen: Look.Stroke, hub: Vector2, r: float) -> void:
	_ink.draw_circle(hub, r + 4, Color("eceeec"), true, -1, true)
	_ink.draw_arc(hub, r + 4, 0, TAU, 60, DARK, 2.4, true)
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		pen.line(hub + way * r, hub + way * (r - (10 if i % 3 == 0 else 6)))
		if i % 3 == 0:
			pen.text(hub + way * (r - 21) + Vector2(0, 6), "N" if i == 0 else str(i), 12, .5)
	pen.flush(_ink, DARK, 1, 2.2)
	for item in [[goal(see), YELLOW.darkened(.25)]]:
		if item[0] == Vector2.INF:
			continue
		var way := Vector2.UP.rotated(deg_to_rad(way_to(see, item[0]).x) - see.heading)
		_ink.draw_line(hub - way * r * .5, hub + way * r * .56, item[1], 5, true)
		_ink.draw_colored_polygon([hub + way * r * .74, hub + way * r * .5 + way.orthogonal() * 9, hub + way * r * .5 - way.orthogonal() * 9], item[1])
	Look.aircraft(_ink, hub, 0, 13, DARK)
	_box(pen, Rect2(hub.x - 30, hub.y - r - 38, 60, 28), "%03d" % Look.degrees(see.heading), 20)


# --- TSD --------------------------------------------------------------------------------

func _map(pen: Look.Stroke) -> void:
	for strip in see.nav.runways():
		_ink.draw_line(Chart.project(strip[0], see, HERE, RING), Chart.project(strip[1], see, HERE, RING), Look.WHITE, 5, true)
	for i in [1, 2]:
		pen.arc(HERE, RING * i / 2, 0, TAU, 80)
	pen.line(HERE + Vector2(0, -24), HERE + Vector2(0, -RING))
	pen.flush(_ink, Color(Look.WHITE, .5), 1, 2)
	var last := HERE
	for i in see.nav.route.size():
		var at := Chart.project(see.nav.route[i], see, HERE, RING)
		pen.line(last, at)
		pen.arc(at, 10, 0, TAU, 16)
		last = at
	pen.flush(_ink, YELLOW, 1, 3.2)
	for contact in see.contacts if see.nav.radar else []:
		Chart._contact(_ink, pen, see, contact, HERE, RING)
	Look.aircraft(_ink, HERE, 0, 19, Look.WHITE)
	Look.tab(_ink, Vector2(256, 30), "%03d" % Look.degrees(see.heading), 24, Look.GREEN)
	say(pen, Vector2(500, 38), "%d KM" % see.nav.km, 20, Look.WHITE, 1)
