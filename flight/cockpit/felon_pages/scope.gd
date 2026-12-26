extends "res://flight/cockpit/flanker_pages/tactical.gd"
## The left half of the wide display: the round picture of the N036 radars (RDR) with the echoes of the
## ground, the moving map (MAP) or the optical sight (OLS).
const Signs := preload("res://flight/cockpit/felon_pages/signs.gd")
const Echo := preload("res://flight/cockpit/felon_echo.gdshader")
const HUB := Vector2(440, 387)
const RIM := 342.0
const RINGS := 6
const PERIOD := 3.2 # Seconds of a turn of the beam.
const COLUMN := 806.0 # Where the lists at the right begin.
const EDGE := 1040.0
const RANGE_BOX := Rect2(COLUMN, 704, EDGE - COLUMN, 40)
const MENU_BOX := Rect2(742, 136, 58, 26)
const BLUE_ := Color("86d6e2")

var _returns := ColorRect.new()


func _init() -> void:
	super()
	titles = ["MAP", "RDR", "OLS"]
	area = Vector2(1046.4, 768)
	page = VSD
	back = Signs.NIGHT


func _ready() -> void:
	super()
	Signs.border(self)
	var ground := ShaderMaterial.new()
	ground.shader = Echo
	_returns.material = ground
	_returns.mouse_filter = MOUSE_FILTER_IGNORE
	_returns.position = HUB - Vector2.ONE * RIM
	_returns.size = Vector2.ONE * RIM * 2
	add_child(_returns)
	move_child(_returns, 0)


func here() -> Vector2:
	return Vector2(area.x * .5, super().y)


func legends() -> Array:
	var list := [[TOP, 8, "RDR", to(VSD), page == VSD], [TOP, 9, "MAP", to(TO), page == TO], [TOP, 10, "OLS", to(OLS), page == OLS]]
	if page != OLS:
		list += [[LEFT, 6, "+", RANGE_KEY, false], [LEFT, 7, "-", RANGE_KEY, false]]
	if page == TO:
		for i in 6:
			list.append([LEFT, i, ["MAP", "FPL", "TCT", "GND", "AER", "VIEW"][i], PRESS + i, shows[i]])
	return list


func spot(edge: int, i: int) -> Vector2:
	match edge:
		TOP: return Vector2(79 + i * 87.33, 0)
		BOTTOM: return Vector2(85.9 + i * 87.33, area.y)
		LEFT: return Vector2(0, 67.7 + i * 90.35)
	return Vector2(area.x, 67.7 + i * 90.35)


## The glass takes touches too: the range at the foot and the key beside the scope.
func answer(at: Vector2) -> int:
	if page == VSD:
		if RANGE_BOX.has_point(at):
			return RANGE_KEY
		if MENU_BOX.grow(8).has_point(at):
			return to(TO)
	return super(at)


func refresh() -> void:
	super()
	_returns.visible = shown() and page == VSD and see.nav.radar
	if not _returns.visible:
		return
	var charts: ShaderMaterial = see.nav.surface.material
	var ground: ShaderMaterial = _returns.material
	for title in ["bay", "peninsula", "north_height", "south_height", "bounds"]:
		ground.set_shader_parameter(title, charts.get_shader_parameter(title))
	var land := see.nav.bounds
	ground.set_shader_parameter("world", Vector4(land.position.x, land.position.y, land.size.x, land.size.y))
	ground.set_shader_parameter("own", Vector3(see.position.x, see.position.z, see.position.y))
	ground.set_shader_parameter("span", see.nav.km * 1000.0)
	ground.set_shader_parameter("turn", see.heading)
	ground.set_shader_parameter("beam", fposmod(see.now / PERIOD, 1) * TAU)


# --- RDR --------------------------------------------------------------------------------

func _radar(pen: Look.Stroke) -> void:
	_rings(pen)
	_track(pen)
	if see.nav.radar:
		_zone(pen)
		_taken.clear()
		if see.target:
			_return(pen, see.target) # First, so that its name has room.
		for contact in see.contacts:
			if contact != see.target:
				_return(pen, contact)
	else:
		Look.tab(_ink, HUB + Vector2(0, -70), "N036 STANDBY", 30, Signs.ORANGE)
	_ink.draw_circle(HUB, 3.6, Signs.LIME, true, -1, true)
	var seconds := see.impact()
	if seconds >= 0:
		Look.tab(_ink, HUB + Vector2(0, 250), "IMPACT %02d" % ceili(seconds), 28, Signs.ORANGE)
	elif see.shoot and Signs.flash(see):
		Look.tab(_ink, HUB + Vector2(0, 250), "LAUNCH", 34, Look.RED)
	_modes(pen)
	_measures(pen)
	_tuning(pen)
	_motion(pen)
	_waypoint(pen)
	_targets(pen)
	_state(pen)


func _rings(pen: Look.Stroke) -> void:
	for i in range(1, RINGS + 1):
		_ink.draw_arc(HUB, RIM * i / RINGS, 0, TAU, 40 + i * 16, Color(Signs.LIME, .82), 2.6 if i == RINGS else 2.0, true)
	for i in 180:
		var way := Vector2.UP.rotated(i * TAU / 180 - see.heading)
		pen.line(HUB + way * RIM, HUB + way * (RIM + (10 if i % 5 == 0 else 5)))
	pen.flush(_ink, BLUE_, 1, 1.5)
	for i in 36:
		var way := Vector2.UP.rotated(i * TAU / 36 - see.heading)
		var at := HUB + way * (RIM + 25)
		if at.y > 28 and at.x < COLUMN - 14:
			pen.text(at + Vector2(0, 5), "%03d" % (i * 10), 11, .5)
	pen.flush(_ink, BLUE_, 1, 2)


# The nose, and the way to go in dots.
func _track(pen: Look.Stroke) -> void:
	pen.line(HUB + Vector2(0, RIM), HUB + Vector2(0, -RIM))
	pen.line(HUB + Vector2(-8, -36), HUB + Vector2(8, -36))
	pen.flush(_ink, Color(BLUE_, .9), 1, 1.8)
	var point := goal(see)
	if point == Vector2.INF:
		return
	var way := Vector2.UP.rotated(deg_to_rad(way_to(see, point).x) - see.heading)
	for i in 42:
		_ink.draw_circle(HUB + way * RIM * (i + .5) / 42, 1.7, Color(BLUE_, .95), true, -1, true)
	if way_to(see, point).y < see.nav.km * 1000:
		var at := Chart.project(point, see, HUB, RIM)
		pen.path([at + Vector2(0, -12), at + Vector2(12, 0), at + Vector2(0, 12), at + Vector2(-12, 0)], true)
		pen.flush(_ink, BLUE_, 1, 2.8)


# Where the chosen missile reaches, across the sector of the nose.
func _zone(pen: Look.Stroke) -> void:
	if see.reach <= 0:
		return
	var share := see.reach / (see.nav.km * 1000)
	if share < 1:
		pen.arc(HUB, RIM * share, -PI * .5 - 1.05, -PI * .5 + 1.05, 60)
	for s in [-1, 1]:
		var way := Vector2.UP.rotated(s * 1.05)
		for k in 9:
			if (k + .5) / 9 < share:
				pen.line(HUB + way * RIM * k / 9, HUB + way * RIM * (k + .5) / 9)
	pen.flush(_ink, Color(Signs.ORANGE, .85), 1, 2.4)


# An echo of its own for everything that flies or sails, with the mark of the computer around it.
func _return(pen: Look.Stroke, contact: Picture.Contact) -> void:
	var at := Chart.project(Vector2(contact.place.x, contact.place.z), see, HUB, RIM)
	var away := at - HUB
	var hostile := contact.kind == Picture.HOSTILE
	if away.length() > RIM:
		if hostile:
			Look.aircraft(_ink, HUB + away.normalized() * (RIM - 10), away.angle() + PI / 2, 12, Signs.ORANGE)
		return
	if contact.kind == Picture.MISSILE:
		if Signs.flash(see, .3):
			_ink.draw_line(at, HUB, Color(Look.RED, .55), 3, true)
			Look.aircraft(_ink, at, contact.course - see.heading, 15, Look.RED)
		return
	var across := away.normalized().orthogonal() if away.length() > 1 else Vector2.RIGHT
	for i in 5: # The blip is wider than deep, as the beam is.
		_ink.draw_circle(at + across * (i - 2) * 2.6, 4.4 - absf(i - 2) * .8, Signs.YELLOW, true, -1, true)
	var tone := Look.RED if contact.locked else ([BLUE_, Signs.LIME, Signs.ORANGE, Signs.ORANGE][contact.kind] as Color)
	var way := Vector2.UP.rotated(contact.course - see.heading)
	if contact.kind == Picture.SURFACE:
		pen.box(Rect2(at - Vector2.ONE * 12, Vector2.ONE * 24))
	else:
		if contact.kind != Picture.TRAFFIC:
			pen.arc(at, 14, 0, TAU, 20)
		pen.line(at + way * 14, at + way * (44 if contact.locked else 30))
	pen.flush(_ink, tone, 1, 3)
	if contact.locked:
		pen.box(Rect2(at - Vector2.ONE * 23, Vector2.ONE * 46))
		pen.flush(_ink, Look.RED, 1, 3.4)
	if hostile:
		var name_: String = contact.label.get_slice(" ", 0)
		at += Vector2(30 if contact.locked else 22, 6)
		if claim(at, name_, 15):
			say(pen, at, name_, 15, tone)


# --- The words around the scope --------------------------------------------------------------

func _modes(pen: Look.Stroke) -> void:
	Signs.framed(_ink, pen, Rect2(8, 8, 150, 42), "%d KM" % see.nav.km, 27, Signs.YELLOW, 0, 4)
	Signs.framed(_ink, pen, Rect2(8, 56, 168, 28), "HEAD UP", 16, Signs.LIME, 0)
	Signs.framed(_ink, pen, Rect2(8, 90, 168, 24), "N036 X-BAND", 13, Signs.LIME, 0)
	Signs.framed(_ink, pen, Rect2(8, 118, 118, 24), "PULSE M", 13, Signs.LIME, 0)
	Signs.framed(_ink, pen, Rect2(8, 146, 118, 24), "TRACK" if see.target else "SCAN", 13, Signs.YELLOW if see.target else Signs.LIME, 0)
	var rows := ["IR 2", "ES 1", "PRF AUTO"]
	for i in rows.size():
		say(pen, Vector2(10, 192 + i * 20), rows[i], 12, Signs.LIME, 0, 2.2)
	Signs.framed(_ink, pen, Rect2(168, 8, 128, 24), "DISPLAY RDR", 11, Signs.LIME, 0)


# Bearing and distance: the first pair belongs to the target and the second to the waypoint.
func _measures(pen: Look.Stroke) -> void:
	Signs.framed(_ink, pen, Rect2(36, 594, 76, 48), "MARK", 13, Signs.LIME)
	var rows := [["EBL1", "---.-'", "VRM1", "--.- KM"], ["EBL2", "---.-'", "VRM2", "--.- KM"]]
	if see.target:
		rows[0][1] = "%05.1f'" % fposmod(rad_to_deg(see.target.bearing + see.heading), 360)
		rows[0][3] = "%s KM" % Look.range_text(see.target.distance)
	var point := goal(see)
	if point != Vector2.INF:
		rows[1][1] = "%05.1f'" % way_to(see, point).x
		rows[1][3] = "%s KM" % Look.range_text(way_to(see, point).y)
	for i in 2:
		var y := 688.0 + i * 38
		for side in 2:
			var box := Rect2([36.0, 662.0][side], y, [172, 138][side], 34)
			pen.box(box)
			pen.text(box.position + Vector2(5, 25), rows[i][side * 2], 10)
			pen.flush(_ink, Signs.LIME, 1, 1.9)
			say(pen, Vector2(box.end.x - 6, y + [27, 25][side]), rows[i][side * 2 + 1], [18, 13][side], Signs.YELLOW if i == 0 and see.target else Signs.LIME, 1, [2.9, 2.5][side])


# Gain and filters of the receiver.
func _tuning(pen: Look.Stroke) -> void:
	var on := see.nav.radar
	var rows := [["GAIN", .55], ["SEA", .18], ["TUNE", .86 + .03 * sin(see.now)]]
	for i in 3:
		var y := 36.0 + i * 22
		pen.box(Rect2(692, y, 108, 20))
		pen.text(Vector2(697, y + 15), rows[i][0], 10)
		_ink.draw_rect(Rect2(742, y + 4, 54 * rows[i][1] * float(on), 12), Color("b9d8c4"))
	pen.flush(_ink, Signs.LIME, 1, 1.9)
	var pointer := see.target.bearing if see.target else 0.0
	Signs.framed(_ink, pen, Rect2(722, 104, 78, 24), "%+04d'" % roundi(rad_to_deg(pointer)), 12, Signs.LIME)
	Signs.framed(_ink, pen, MENU_BOX, "MENU", 12, Signs.LIME)


func _motion(pen: Look.Stroke) -> void:
	var rows := [["HDG", "%03d'" % Look.degrees(see.heading)], ["SPD", "%d" % roundi(see.speed * 3.6)], ["ALT", "%d" % roundi(see.position.y)],
		["RALT", "%d" % roundi(see.panel.clearance_ft * .3048)], ["M", "%.2f" % see.systems.mach]]
	pen.box(Rect2(COLUMN, 36, EDGE - COLUMN, 180))
	pen.flush(_ink, Signs.LIME, 1, 1.9)
	for i in 5:
		var y := 64.0 + i * 34
		say(pen, Vector2(COLUMN + 8, y), rows[i][0], 15, Signs.LIME, 0, 2.4)
		say(pen, Vector2(EDGE - 8, y), rows[i][1], 25, Look.WHITE, 1, 3.4)


func _waypoint(pen: Look.Stroke) -> void:
	pen.box(Rect2(COLUMN, 222, EDGE - COLUMN, 104))
	pen.flush(_ink, Signs.LIME, 1, 1.9)
	var point := goal(see)
	var name_ := "RWY" if see.nav.route.is_empty() else "WPT"
	var way := way_to(see, point) if point != Vector2.INF else Vector2.ZERO
	say(pen, Vector2(COLUMN + 8, 250), "%s %03d'" % [name_, int(way.x)] if point != Vector2.INF else "WPT ---", 15, Signs.LIME, 0, 2.5)
	say(pen, Vector2(EDGE - 8, 250), "%s KM" % Look.range_text(way.y) if point != Vector2.INF else "--.-", 15, Signs.LIME, 1, 2.5)
	say(pen, Vector2(COLUMN + 8, 282), "TTG %s" % (clock(way.y / maxf(see.speed, 30)) if point != Vector2.INF else "--:--:--"), 14, Signs.LIME, 0, 2.3)
	say(pen, Vector2(COLUMN + 8, 312), "LOCAL %s" % clock(see.hour * 3600), 14, Signs.LIME, 0, 2.3)


# The nearest enemies: name, distance, bearing and height.
func _targets(pen: Look.Stroke) -> void:
	pen.box(Rect2(COLUMN, 332, EDGE - COLUMN, 238))
	pen.flush(_ink, Signs.LIME, 1, 1.9)
	say(pen, Vector2(COLUMN + 8, 354), "TARGET LIST", 13, Signs.LIME, 0, 2.3)
	var foes := see.contacts.filter(func(contact) -> bool: return contact.kind in [Picture.HOSTILE, Picture.SURFACE])
	if not see.nav.radar:
		foes = []
	foes.sort_custom(func(a, b) -> bool: return a.distance < b.distance)
	for i in mini(foes.size(), 4):
		var foe: Picture.Contact = foes[i]
		var y := 384.0 + i * 50
		var tone := Look.RED if foe.locked else Signs.YELLOW
		say(pen, Vector2(COLUMN + 8, y), foe.label.get_slice(" ", 0).left(8), 18, tone, 0, 3)
		say(pen, Vector2(EDGE - 8, y), Look.range_text(foe.distance), 18, tone, 1, 3)
		say(pen, Vector2(COLUMN + 8, y + 20), "%03d'" % Look.degrees(foe.bearing + see.heading), 12, Signs.LIME, 0, 2.2)
		say(pen, Vector2(EDGE - 8, y + 20), "H%d V%d" % [roundi(foe.place.y), roundi(foe.speed * 3.6)], 12, Signs.LIME, 1, 2.2)
	if foes.is_empty():
		say(pen, Vector2((COLUMN + EDGE) * .5, 456), "NO TARGETS", 16, Signs.GRAY, .5)


func _state(pen: Look.Stroke) -> void:
	var hurt := see.systems.condition
	var rows := [["N036B", see.nav.radar and hurt > .3], ["L402", hurt > .45], ["101KS", hurt > .6]]
	for i in 3:
		var fit: bool = rows[i][1]
		Signs.framed(_ink, pen, Rect2(COLUMN + i * 78, 578, 74, 26), rows[i][0], 12, Signs.LIME if fit else Signs.ORANGE)
	var words: String = ["NO THREAT", "RADAR LOCK", "MISSILE"][see.warning]
	if see.warning < 2 or Signs.flash(see, .36):
		Signs.framed(_ink, pen, Rect2(COLUMN, 610, EDGE - COLUMN, 38), words, 21, [Signs.LIME, Signs.ORANGE, Look.RED][see.warning], .5, 3.4)
	var chaff := see.chaff if see.chaff >= 0 else 120
	var flares := see.flares if see.flares >= 0 else 60
	say(pen, Vector2(COLUMN + 8, 676), "CH %d" % chaff, 16, Signs.LIME if chaff > 3 else Signs.ORANGE)
	say(pen, Vector2(EDGE - 8, 676), "FL %d" % flares, 16, Signs.LIME if flares > 3 else Signs.ORANGE, 1)
	pen.box(RANGE_BOX)
	pen.flush(_ink, Signs.LIME, 1, 2.2)
	say(pen, RANGE_BOX.get_center() + Vector2(0, 7), "RANGE DOWN / UP", 14, Signs.LIME, .5, 2.4)
