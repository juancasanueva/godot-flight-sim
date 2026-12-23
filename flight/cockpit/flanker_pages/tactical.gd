extends "res://flight/cockpit/flanker_page.gd"
## The left display: the tactical situation (TO), the radar (VSD) or the optical sight (OLS).
enum { TO, VSD, OLS }
enum { MAP, FPL, TCT, GND, AER, VIEW } # Keys of TO that show or hide something.
const RING := 318.0 # Pixels to the selected range.
const AREA := Rect2(96, 66, 600, 600) # Of the radar picture.
const EVEN := Vector2(512, 392)
const AHEAD := Vector2(512, 560) # Place of the jet when the page looks forward.

var shows := {MAP: true, FPL: true, TCT: true, GND: true, AER: true, VIEW: false}


func _init() -> void:
	titles = ["TO", "VSD", "OLS"]
	map_page = TO
	pod_page = OLS
	engine_page = TO
	area = Vector2(1024, 768)
	super()


func here() -> Vector2:
	return AHEAD if shows[VIEW] else EVEN


func legends() -> Array:
	var air := see.nav.armed and see.weapon != "" and not see.weapon.begins_with("AGM")
	var land := see.nav.armed and see.weapon.begins_with("AGM")
	var list := [[TOP, 5, "OLS", to(OLS), page == OLS], [TOP, 6, "VSD", to(VSD), page == VSD], [TOP, 7, "TO", to(TO), page == TO],
		[BOTTOM, 2, "NAV", to(TO), not air and not land], [BOTTOM, 3, "AA", to(VSD), air], [BOTTOM, 4, "AG", to(OLS), land]]
	if page != OLS:
		list += [[LEFT, 6, "+", RANGE_KEY, false], [LEFT, 7, "-", RANGE_KEY, false]]
	if page == TO:
		for i in 6:
			list.append([LEFT, i, ["MAP", "FPL", "TCT", "GND", "AER", "VIEW"][i], PRESS + i, shows[i]])
	return list


func press(key: int) -> void:
	if shows.has(key):
		shows[key] = not shows[key]


func refresh() -> void:
	super()
	_chart.visible = _chart.visible and shows[MAP]
	_chart.modulate = Color(.42, .46, .44) * (.6 if see.panel.night else 1.0) # Muted, so that the symbols stand out.
	if _video.visible:
		_video.size = Vector2.ONE * area.y
		_video.position = Vector2((area.x - area.y) * .5, 0)


func _lay(chart: Control) -> void:
	Chart.place(chart, see, here(), RING)


func _body(pen: Look.Stroke) -> void:
	match page:
		TO: _situation(pen)
		VSD: _radar(pen)
		OLS:
			for edge in [Rect2(0, 0, area.x, 32), Rect2(0, area.y - 34, area.x, 34)]:
				_ink.draw_rect(edge, Look.BACK)
			Optic.show(_ink, pen, see, pod, area * .5, area.y)


# --- TO ---------------------------------------------------------------------------------

func _situation(pen: Look.Stroke) -> void:
	var own := here()
	for edge in [Rect2(0, 0, 34, area.y), Rect2(area.x - 34, 0, 34, area.y), Rect2(0, 0, area.x, 34), Rect2(0, area.y - 36, area.x, 36)]:
		_ink.draw_rect(edge, Look.BACK) # Room for the legends beside the map.
	pen.box(Rect2(34, 34, area.x - 68, area.y - 70))
	pen.flush(_ink, Color(Look.WHITE, .5), 1, 1.8)
	# Dashed rings, each a third of the selected range.
	for i in range(1, 7):
		var r := RING * i / 3
		var dashes := i * 14
		for j in dashes:
			var from := j * TAU / dashes
			var middle := own + Vector2.from_angle(from) * r
			if Rect2(40, 40, area.x - 80, area.y - 82).has_point(middle):
				pen.arc(own, r, from, from + TAU / dashes * .6, 3)
	for way: Vector2 in [Vector2.UP, Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT]:
		for j in range(0, 60):
			var at := own + way * (24 + j * 16)
			if Rect2(36, 36, area.x - 72, area.y - 74).has_point(at + way * 9):
				pen.line(at, at + way * 9)
	pen.flush(_ink, Color(GRAY, .55), 1, 1.8)
	_taken = [Rect2(34, 34, 210, 140), Rect2(730, 34, 264, 170), Rect2(34, 620, 232, 120), Rect2(own + Vector2(-50, -268), Vector2(100, 40))]
	if shows[GND]:
		_ground(pen, own)
	_rose(pen, own)
	for i in [1, 2, 3, 4]:
		if i != 2: # The compass rose stands there.
			pen.text(own + Vector2.from_angle(-PI * .28) * RING * i / 3, _km(i / 3.0), 14, .5)
	pen.flush(_ink, GRAY, 1, 2.2)
	if shows[FPL]:
		var last := own
		for i in see.nav.route.size():
			var at := Chart.project(see.nav.route[i], see, own, RING)
			var way := (at - last).normalized()
			pen.line(last + way * (0 if i == 0 else 10), at - way * 10)
			pen.path([at + Vector2(0, -11), at + Vector2(11, 0), at + Vector2(0, 11), at + Vector2(-11, 0)], true)
			pen.text(at + Vector2(16, -8), str(i + 1), 16)
			last = at
		pen.flush(_ink, YELLOW, 1, 3)
	if shows[AER] and see.nav.radar:
		if see.target:
			_contact(pen, see.target, own) # First, so that its words have room.
		for contact in see.contacts:
			if contact != see.target:
				_contact(pen, contact, own)
	Look.aircraft(_ink, own, 0, 21, Look.BACK)
	Look.aircraft(_ink, own, 0, 17, Look.WHITE)
	_figures(pen)


func _km(share: float) -> String:
	var km := see.nav.km * share
	return str(roundi(km)) if km >= 10 else "%.1f" % km


func _ground(pen: Look.Stroke, own: Vector2) -> void:
	for strip in see.nav.runways():
		_ink.draw_line(Chart.project(strip[0], see, own, RING), Chart.project(strip[1], see, own, RING), Look.WHITE, 5, true)
	var named := see.nav.places()
	for title: String in named:
		var at := Chart.project(named[title], see, own, RING)
		if not Rect2(60, 60, area.x - 120, area.y - 130).has_point(at):
			continue
		pen.box(Rect2(at - Vector2.ONE * 5, Vector2.ONE * 10))
		if claim(at + Vector2(14, -3), title, 15):
			pen.text(at + Vector2(14, -3), title, 15)
	pen.flush(_ink, Color("d9c79a"), 1, 2.4)


func _rose(pen: Look.Stroke, own: Vector2) -> void:
	const R := RING * 2 / 3
	for i in 72:
		var way := Vector2.UP.rotated(i * TAU / 72 - see.heading)
		if (own + way * R).y < area.y - 58:
			pen.line(own + way * R, own + way * (R + (13 if i % 6 == 0 else (9 if i % 2 == 0 else 5))))
	pen.flush(_ink, Look.WHITE, 1, 2.6)
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12 - see.heading)
		if absf(way.x) < .22 and way.y < 0 or (own + way * (R + 32)).y > area.y - 58:
			continue # The heading box is there, or the end of the glass.
		pen.text(own + way * (R + 32) + Vector2(0, 9), "N" if i == 0 else str(i * 3), 18, .5)
	pen.flush(_ink, Look.WHITE, 1, 3)
	var top := own + Vector2(0, -R - 34)
	_ink.draw_rect(Rect2(top - Vector2(36, 17), Vector2(72, 34)), Look.BACK)
	pen.text(top + Vector2(0, 11), "%03d" % Look.degrees(see.heading), 22, .5)
	pen.flush(_ink, Look.WHITE, 1, 3.4)
	pen.box(Rect2(top - Vector2(36, 17), Vector2(72, 34)))
	pen.path([top + Vector2(-8, 19), top + Vector2(0, 32), top + Vector2(8, 19)])
	pen.flush(_ink, Look.GREEN, 1, 2.8)


# Friends and traffic in blue, the enemy in amber, and red for the one that is locked.
func _contact(pen: Look.Stroke, contact: Picture.Contact, own: Vector2) -> void:
	var at := Chart.project(Vector2(contact.place.x, contact.place.z), see, own, RING)
	var frame := Rect2(48, 48, area.x - 96, area.y - 100)
	var color := Look.RED if contact.locked else ([BLUE, Look.GREEN, Look.AMBER, Look.AMBER, Look.RED][contact.kind] as Color)
	if not frame.has_point(at):
		if contact.kind == Picture.HOSTILE:
			var rim := at.clamp(frame.position, frame.end)
			Look.aircraft(_ink, rim, (at - own).angle() + PI / 2, 14, Color(color, .85))
		return
	var way := Vector2.UP.rotated(contact.course - see.heading)
	match contact.kind:
		Picture.MISSILE:
			if fposmod(see.now, .3) < .2:
				_ink.draw_line(at, own, Color(Look.RED, .5), 3, true)
				Look.aircraft(_ink, at, contact.course - see.heading, 14, Look.RED)
			return
		Picture.SURFACE:
			pen.box(Rect2(at - Vector2.ONE * 9, Vector2.ONE * 18))
		_:
			pen.arc(at, 9, 0, TAU, 16)
			pen.line(at + way * 9, at + way * 26)
			pen.line(at - way.orthogonal() * 9, at - way.orthogonal() * 15)
			pen.line(at + way.orthogonal() * 9, at + way.orthogonal() * 15)
	pen.flush(_ink, color, 1, 3)
	if contact.locked:
		pen.box(Rect2(at - Vector2.ONE * 21, Vector2.ONE * 42))
		pen.flush(_ink, Look.RED, 1, 3.2)
	if shows[TCT]:
		var words := "%02d" % roundi(contact.place.y / 100) # Hundreds of metres.
		if contact.kind == Picture.HOSTILE:
			words = contact.label.get_slice(" ", 0) + " " + words
		var side := at + (Vector2(28, 8) if contact.locked else Vector2(20, 24))
		if claim(side, words, 14):
			pen.text(side, words, 14)
		pen.flush(_ink, color if contact.kind == Picture.HOSTILE else Look.GREEN, 1, 2.6)


func _figures(pen: Look.Stroke) -> void:
	_ink.draw_rect(Rect2(36, 36, 210, 118), Color(Look.BACK, .8))
	for i in 4:
		var row: Array = [["H", "%d m" % roundi(see.position.y)], ["Hr", "%d m" % roundi(see.panel.clearance_ft * .3048)],
			["Vt", "%d km/h" % roundi(see.speed * 3.6)], ["M", "%.2f" % see.systems.mach]][i]
		field(pen, Vector2(46, 62 + i * 27), row[0].to_upper(), row[1].to_upper(), 192)
	var goal_ := goal(see)
	_ink.draw_rect(Rect2(738, 70, 250, 118), Color(Look.BACK, .8))
	var rows := [["DEST", "NONE"], ["TLOC", clock(see.hour * 3600)], ["TFLY", clock(see.now)], ["", "SNS"]]
	if goal_ != Vector2.INF:
		var way := way_to(see, goal_)
		rows[0] = ["C %03d'" % int(way.x), "R %s" % Look.range_text(way.y)]
		rows[3] = ["ETE", clock(way.y / maxf(see.speed, 30))]
	for i in 4:
		field(pen, Vector2(748, 96 + i * 27), rows[i][0], rows[i][1], 232)
	var jet := see.systems
	var low := jet.lit("BINGO")
	_ink.draw_rect(Rect2(36, 640, 226, 90), Color(Look.BACK, .85))
	pen.box(Rect2(36, 640, 226, 90))
	pen.flush(_ink, Color(Look.WHITE, .6), 1, 2)
	field(pen, Vector2(48, 672), "GT", "%d KG" % (roundi(jet.fuel / 10) * 10), 206, 20, Look.AMBER if low else Look.WHITE)
	say(pen, Vector2(48, 698), "AUTO", 15, Look.GREEN)
	say(pen, Vector2(48, 720), "%d KM" % see.nav.km, 15, Look.GREEN)
	if not see.nav.radar:
		Look.tab(_ink, Vector2(512, 690), "RADAR OFF", 20, Look.AMBER)


# --- VSD --------------------------------------------------------------------------------

func _radar(pen: Look.Stroke) -> void:
	if not see.nav.radar:
		pen.text(area * .5, "N035", 40, .5)
		pen.text(area * .5 + Vector2(0, 52), "STANDBY", 30, .5)
		pen.flush(_ink, Look.AMBER, 1, 3.4)
		return
	var reach := see.nav.km * 1000.0
	pen.box(AREA)
	for i in range(1, 4):
		var at := AREA.position + AREA.size * i / 4
		pen.line(Vector2(at.x, AREA.position.y), Vector2(at.x, AREA.end.y))
		pen.line(Vector2(AREA.position.x, at.y), Vector2(AREA.end.x, at.y))
	pen.flush(_ink, Color(Look.GREEN, .4), 1, 1.8)
	for i in 5:
		pen.text(Vector2(AREA.position.x + 8, AREA.end.y - AREA.size.y * i / 4 + (-6 if i == 0 else 20)), _km(i / 4.0), 15)
		pen.text(Vector2(AREA.position.x + AREA.size.x * i / 4, AREA.end.y + 24), str(absi(-60 + i * 30)), 15, .5)
	pen.flush(_ink, Look.GREEN, 1, 2.4)
	# The beam sweeps, and the horizon rolls with the jet.
	var swing := AREA.position.x + AREA.size.x * pingpong(see.now / Scope.PERIOD, 1)
	_ink.draw_line(Vector2(swing, AREA.position.y), Vector2(swing, AREA.end.y), Color(Look.GREEN, .2), 9)
	pen.path([Vector2(swing - 9, AREA.end.y + 42), Vector2(swing, AREA.end.y + 29), Vector2(swing + 9, AREA.end.y + 42)], true)
	var middle := AREA.get_center() + Vector2(0, clampf(see.panel.pitch * 300, -220, 220))
	for side in [-1, 1]:
		var way := Vector2(side, 0).rotated(see.panel.bank)
		pen.line(middle + way * 50, middle + way * 170)
		pen.line(middle + way * 50, middle + way * 50 + way.orthogonal() * -side * 11)
	pen.flush(_ink, Look.CYAN, 1, 2.8)
	for contact in see.contacts:
		var at := Scope.plot(contact.bearing, contact.distance, reach, AREA)
		if at != Vector2.INF:
			_echo(pen, contact, at)
	_reach(pen, reach)
	_list(pen)


func _echo(pen: Look.Stroke, contact: Picture.Contact, at: Vector2) -> void:
	var color := Look.RED if contact.locked else ([BLUE, Look.GREEN, Look.AMBER, Look.AMBER, Look.RED][contact.kind] as Color)
	if contact.kind == Picture.MISSILE:
		_ink.draw_circle(at, 7 + 3 * sin(see.now * 18), Look.RED, true, -1, true)
		return
	var way := Vector2.UP.rotated(contact.course - see.heading)
	pen.line(at - Vector2(13, 0), at + Vector2(13, 0))
	pen.line(at, at + way * (40 if contact.locked else 24))
	if contact.locked:
		pen.arc(at, 23, 0, TAU, 28)
	pen.flush(_ink, color, 1, 4)


# How far the chosen missile flies, beside the picture.
func _reach(pen: Look.Stroke, reach: float) -> void:
	if see.reach <= 0:
		return
	var x := AREA.end.x + 12
	var y := func(metres: float) -> float: return AREA.end.y - minf(metres / reach, 1) * AREA.size.y
	pen.path([Vector2(x + 14, y.call(see.reach)), Vector2(x, y.call(see.reach)), Vector2(x, y.call(see.reach * .08)), Vector2(x + 14, y.call(see.reach * .08))])
	pen.line(Vector2(x, y.call(see.reach * .62)), Vector2(x + 10, y.call(see.reach * .62)))
	pen.flush(_ink, Look.AMBER, 1, 3.2)
	if see.target:
		var at: float = y.call(see.target.distance)
		pen.path([Vector2(x + 18, at - 9), Vector2(x + 4, at), Vector2(x + 18, at + 9)], true)
		pen.flush(_ink, Look.WHITE, 1, 3)
	var seconds := see.impact()
	if seconds >= 0:
		Look.tab(_ink, Vector2(AREA.get_center().x, AREA.position.y + 30), "IMPACT %02d" % ceili(seconds), 26, Look.RED)
	elif see.shoot and fposmod(see.now, .4) < .26:
		Look.tab(_ink, Vector2(AREA.get_center().x, AREA.end.y - 40), "LAUNCH", 32, Look.RED)


# The enemy by distance, with height in metres and speed in km/h.
func _list(pen: Look.Stroke) -> void:
	const X := 742.0
	const END := 996.0
	say(pen, Vector2(X, 92), "SCAN" if not see.target else "TRACK", 22, Look.CYAN)
	say(pen, Vector2(END, 92), "%d KM" % see.nav.km, 22, Look.CYAN, 1)
	var foes := see.contacts.filter(func(contact) -> bool: return contact.kind in [Picture.HOSTILE, Picture.SURFACE])
	foes.sort_custom(func(a, b) -> bool: return a.distance < b.distance)
	for i in mini(foes.size(), 5):
		var foe: Picture.Contact = foes[i]
		var y := 140 + i * 78
		var tone := Look.RED if foe.locked else Look.AMBER
		say(pen, Vector2(X, y), foe.label.get_slice(" ", 0), 20, tone)
		say(pen, Vector2(END, y), "%s KM" % Look.range_text(foe.distance), 20, tone, 1)
		say(pen, Vector2(X, y + 26), "%03d'" % Look.degrees(foe.bearing + see.heading), 16, Look.GREEN)
		say(pen, Vector2(END, y + 26), "H %d V %d" % [roundi(foe.place.y), roundi(foe.speed * 3.6)], 15, Look.GREEN, 1)
		pen.line(Vector2(X, y + 40), Vector2(END, y + 40))
		pen.flush(_ink, Color(Look.GREEN, .3), 1, 1.6)
	if foes.is_empty():
		say(pen, Vector2(X, 140), "NO TARGETS", 20, GRAY)
	if see.weapon:
		say(pen, Vector2(X, 590), see.weapon, 24, Look.AMBER, 0, 3.2)
		if see.reach > 0:
			say(pen, Vector2(X, 622), "R MAX %s KM" % Look.range_text(see.reach), 17, Look.GREEN)
	if see.target:
		say(pen, Vector2(X, 652), "VC %d KM/H" % roundi(see.closure(see.target) * 1.852), 17, Look.WHITE)
