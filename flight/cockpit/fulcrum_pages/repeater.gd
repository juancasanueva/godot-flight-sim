extends "res://flight/cockpit/fulcrum_page.gd"
## The green tube at the upper right: a tactical map, the radar, what the glass shows, or
## the picture of the infrared sight.
const Faces := preload("res://flight/cockpit/glass_faces.gd")
enum { MAP, RADAR, GLASS, SIGHT }
const OWN := Vector2(320, 372)
const RING := 300.0 # Pixels to the selected range.
const SCOPE := Rect2(70, 44, 420, 392)
const KINDS := {"73": "Р-73", "27Р": "Р-27", "29Т": "Х-29", "ВПУ": "ВПУ"}


func _init() -> void:
	titles = ["КАРТА", "РЛС", "ИЛС", "ТП"]
	map_page = MAP
	pod_page = SIGHT
	engine_page = MAP
	area = Vector2(640, 488)
	super()


func _ready() -> void:
	super()
	alarm_frame = Rect2(5, 5, area.x - 10, area.y - 10)
	alarm_tab = Vector2(SCOPE.get_center().x, 70)
	pod.part = area.y / area.x # The picture fills the width, the symbols the height.


func _equipment() -> Array:
	return ["МИГ-29", "СУО", "РЛС", "ОЭПС", "ШЛЕМ", "НАВИГ", "САУ"]


func refresh() -> void:
	super()
	_chart.modulate = Color(.62, .62, .62) * (.7 if see.panel.night else 1.0)
	if _video.visible:
		_video.size = Vector2.ONE * area.x # The tube is wide: the picture loses its top and foot.
		_video.position = Vector2(0, (area.y - area.x) * .5)


func _lay(chart: Control) -> void:
	Chart.place(chart, see, OWN, RING)


func _body(pen: Look.Stroke) -> void:
	match page:
		MAP: _map(pen)
		RADAR: _radar(pen)
		GLASS:
			_ink.draw_set_transform(area * .5 + Vector2(0, 26), 0, Vector2.ONE * 1.22)
			Sight.draw(pen, see, Vector2.ZERO, func(way: Vector3) -> Vector2: return Faces.project(way))
			pen.flush(_ink, Look.GREEN, 1, 2.6)
			_ink.draw_set_transform(Vector2.ZERO)
		SIGHT:
			Optic.show(_ink, pen, see, pod, area * .5, area.y)


func _tabs(pen: Look.Stroke) -> void:
	say(pen, Vector2(14, 34), titles[page], 20, Look.GREEN, 0, 3.2)
	if page in [MAP, RADAR]:
		say(pen, Vector2(area.x - 14, 34), "%d КМ" % see.nav.km, 20, Look.GREEN, 1, 3.2)


func _frame() -> Rect2:
	return Rect2(20, 48, area.x - 40, area.y - 62)


func _map(pen: Look.Stroke) -> void:
	_ink.draw_rect(Rect2(Vector2.ZERO, area), Color(0, 0, 0, .3)) # Mute the chart under the symbols.
	var frame := _frame()
	# A square grid that turns with the map, half the range from line to line.
	var gap := see.nav.km * 500.0
	var base := Vector2(snappedf(see.position.x, gap), snappedf(see.position.z, gap))
	for i in range(-4, 5):
		for along: Vector2 in [Vector2.RIGHT, Vector2.DOWN]:
			var middle := base + along.orthogonal() * i * gap
			var a := Chart.project(middle - along * gap * 5, see, OWN, RING)
			var b := Chart.project(middle + along * gap * 5, see, OWN, RING)
			var cut := Geometry2D.intersect_polyline_with_polygon([a, b], [frame.position, Vector2(frame.end.x, frame.position.y), frame.end, Vector2(frame.position.x, frame.end.y)])
			for part in cut:
				pen.path(part)
	pen.flush(_ink, Color(Look.GREEN, .34), 1, 1.6)
	for i in [1, 2]:
		pen.arc(OWN, RING * i / 2, -PI * .94, -PI * .06, 48)
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		if way.y < .1:
			pen.line(OWN + way * RING, OWN + way * (RING - (14 if i % 3 == 0 else 8)))
	pen.flush(_ink, Color(Look.GREEN, .8), 1, 2.2)
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12 - see.heading)
		if way.y < -.1:
			pen.text(OWN + way * (RING - 30) + Vector2(0, 8), "СВЮЗ"[i / 3] if i % 3 == 0 else str(i * 3), 17, .5)
	pen.flush(_ink, Look.GREEN, 1, 2.8)
	_taken = [Rect2(0, 0, area.x, 50), Rect2(OWN - Vector2(26, 26), Vector2(52, 52)), Rect2(0, 420, 240, 68), Rect2(400, 420, 240, 68)]
	for strip in see.nav.runways():
		_ink.draw_line(Chart.project(strip[0], see, OWN, RING), Chart.project(strip[1], see, OWN, RING), Look.WHITE, 5, true)
	var last := OWN
	for i in see.nav.route.size():
		var at := Chart.project(see.nav.route[i], see, OWN, RING)
		pen.line(last, at)
		pen.arc(at, 10, 0, TAU, 14)
		pen.text(at + Vector2(14, -8), str(i + 1), 16)
		last = at
	pen.flush(_ink, Look.WHITE, 1, 2.8)
	if see.nav.radar:
		if see.target:
			_contact(pen, see.target, frame) # First, so that its words have room.
		for contact in see.contacts:
			if contact != see.target:
				_contact(pen, contact, frame)
	var named := see.nav.places()
	for title: String in named:
		var at := Chart.project(named[title], see, OWN, RING)
		if not frame.grow(-20).has_point(at):
			continue
		pen.box(Rect2(at - Vector2.ONE * 4, Vector2.ONE * 8))
		if claim(at + Vector2(11, 5), title, 13):
			pen.text(at + Vector2(11, 5), title, 13)
	pen.flush(_ink, Color(Look.GREEN, .9), 1, 2.2)
	Look.aircraft(_ink, OWN, 0, 22, Look.BACK)
	Look.aircraft(_ink, OWN, 0, 17, Look.WHITE)
	var goal := goal(see)
	if goal != Vector2.INF:
		var way := way_to(see, goal)
		say(pen, Vector2(16, 446), "ЗПУ %03d" % int(way.x), 17, Look.GREEN)
		say(pen, Vector2(16, 472), "Д %s КМ" % Look.range_text(way.y), 17, Look.GREEN)
	say(pen, Vector2(area.x - 16, 446), "Н %d" % roundi(see.position.y), 17, Look.GREEN, 1)
	say(pen, Vector2(area.x - 16, 472), "К %03d" % Look.degrees(see.heading), 17, Look.GREEN, 1)
	if not see.nav.radar:
		say(pen, Vector2(area.x * .5, 80), "РЛС ОТКЛ", 22, Look.WHITE, .5, 3.4)


# Friends are rings, fighters wear wings, and the locked one stands in a box.
func _contact(pen: Look.Stroke, contact: Picture.Contact, frame: Rect2) -> void:
	var at := Chart.project(Vector2(contact.place.x, contact.place.z), see, OWN, RING)
	var turn := contact.course - see.heading
	if not frame.has_point(at):
		if contact.kind == Picture.HOSTILE:
			Look.aircraft(_ink, at.clamp(frame.position, frame.end), (at - OWN).angle() + PI / 2, 14, Look.WHITE)
		return
	match contact.kind:
		Picture.MISSILE:
			if fposmod(see.now, .3) < .2:
				_ink.draw_line(at, OWN, Color(Look.WHITE, .5), 3, true)
				Look.aircraft(_ink, at, turn, 14, Look.WHITE)
			return
		Picture.TRAFFIC:
			_ink.draw_circle(at, 4, Look.GREEN, true, -1, true)
			return
		Picture.ALLY:
			pen.arc(at, 9, 0, TAU, 18)
			pen.line(at + Vector2.UP.rotated(turn) * 9, at + Vector2.UP.rotated(turn) * 22)
		Picture.SURFACE:
			pen.box(Rect2(at - Vector2.ONE * 9, Vector2.ONE * 18))
		_:
			Look.aircraft(_ink, at, turn, 16, Look.WHITE)
			if contact.hunting:
				pen.arc(at, 22, 0, TAU, 28)
	if contact.locked:
		pen.box(Rect2(at - Vector2.ONE * 23, Vector2.ONE * 46))
	pen.flush(_ink, Look.WHITE, 1, 3)
	if contact.kind == Picture.HOSTILE:
		var words := "%.1f" % (contact.place.y * .001)
		if claim(at + Vector2(27, 6), words, 15):
			say(pen, at + Vector2(27, 6), words, 15, Look.WHITE)


# Bearing across and range up, as on the glass.
func _radar(pen: Look.Stroke) -> void:
	if not see.nav.radar:
		say(pen, area * .5, "РЛС ОТКЛ", 34, Look.WHITE, .5, 4)
		return
	var reach := see.nav.km * 1000.0
	pen.box(SCOPE)
	for i in range(1, 6):
		var at := SCOPE.position + SCOPE.size * i / 6
		pen.line(Vector2(at.x, SCOPE.position.y), Vector2(at.x, SCOPE.end.y))
		pen.line(Vector2(SCOPE.position.x, at.y), Vector2(SCOPE.end.x, at.y))
	pen.flush(_ink, Color(Look.GREEN, .45), 1, 1.8)
	for i in 4:
		say(pen, Vector2(SCOPE.position.x - 10, SCOPE.end.y - SCOPE.size.y * i / 3 + (16 if i == 3 else 5)), str(roundi(see.nav.km * i / 3.0)), 14, Look.GREEN, 1)
	for i in 5:
		say(pen, Vector2(SCOPE.position.x + SCOPE.size.x * i / 4, SCOPE.end.y + 26), str(absi(-60 + i * 30)), 14, Look.GREEN, .5)
	var swing := SCOPE.position.x + SCOPE.size.x * pingpong(see.now / Scope.PERIOD, 1)
	_ink.draw_line(Vector2(swing, SCOPE.position.y), Vector2(swing, SCOPE.end.y), Color(Look.GREEN, .3), 9)
	var middle := SCOPE.get_center() + Vector2(0, clampf(see.panel.pitch * 260, -160, 160))
	for side in [-1, 1]:
		var way := Vector2(side, 0).rotated(see.panel.bank)
		pen.line(middle + way * 40, middle + way * 130)
	pen.flush(_ink, Look.GREEN, 1, 2.8)
	for contact in see.contacts:
		var at := Scope.plot(contact.bearing, contact.distance, reach, SCOPE)
		if at == Vector2.INF:
			continue
		if contact.kind == Picture.MISSILE:
			_ink.draw_circle(at, 7 + 3 * sin(see.now * 18), Look.WHITE, true, -1, true)
			continue
		pen.line(at - Vector2(13, 0), at + Vector2(13, 0))
		if contact.kind == Picture.ALLY: # The friendly answer: a second line above.
			pen.line(at + Vector2(-13, -8), at + Vector2(13, -8))
		pen.line(at, at + Vector2.UP.rotated(contact.course - see.heading) * (38 if contact.locked else 22))
		if contact.locked:
			pen.arc(at, 23, 0, TAU, 28)
		pen.flush(_ink, Color(Look.GREEN, .7) if contact.kind == Picture.TRAFFIC else Look.WHITE, 1, 4)
	const X := 508.0
	if see.weapon:
		say(pen, Vector2(X, 80), KINDS.get(Sight.CODES.get(see.weapon, ""), see.weapon), 24, Look.WHITE, 0, 3.4)
		for item in see.weapons:
			if item.selected and item.count >= 0:
				say(pen, Vector2(X, 112), "%d ШТ" % item.count, 18, Look.GREEN)
	if see.reach > 0:
		var top := SCOPE.end.y - minf(see.reach / reach, 1) * SCOPE.size.y
		pen.path([Vector2(X - 4, top), Vector2(X - 12, top), Vector2(X - 12, SCOPE.end.y - 12)])
		pen.flush(_ink, Look.WHITE, 1, 3)
	if see.target:
		for i in 4:
			var row: String = ["Д %s" % Look.range_text(see.target.distance), "Н %.1f" % (see.target.place.y * .001),
				"А %03d" % Look.degrees(see.target.bearing + see.heading), "V %+d" % roundi(see.closure(see.target) * 1.852)][i]
			say(pen, Vector2(X, 200 + i * 34), row, 18, Look.WHITE)
	if see.impact() >= 0:
		say(pen, Vector2(X, 380), "%02d" % ceili(see.impact()), 34, Look.WHITE, 0, 4)
	elif see.shoot and fposmod(see.now, .4) < .26:
		say(pen, Vector2(X, 380), "ПР", 40, Look.WHITE, 0, 5)
