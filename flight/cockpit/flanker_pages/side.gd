extends "res://flight/cockpit/flanker_page.gd"
## The small display on the left console: navigation data, weapons for either kind of target,
## the list of targets, and who is looking at the jet.
const Faces := preload("res://flight/cockpit/viper_faces.gd")
enum { NAV, AA, AG, TCT, ECM }


func _init() -> void:
	titles = ["NAV", "AA", "AG", "TCT", "ECM"]
	map_page = -1
	pod_page = -1
	engine_page = NAV
	area = Vector2(412, 512)
	first = Vector2(18, 46)
	step = Vector2(75, 83.3)
	print = 15
	foot = 0
	super()
	alarm_tab = Vector2(206, 480)


func legends() -> Array:
	var list := []
	for i in 5:
		list.append([TOP, i, titles[i], to(i), page == i])
	return list


func _body(pen: Look.Stroke) -> void:
	say(pen, Vector2(206, 60), ["NAVIGATION", "AIR", "GROUND", "TARGETS", "WARNING"][page], 17, Look.WHITE, .5)
	match page:
		NAV: _navigation(pen)
		AA: _arms(pen, false)
		AG: _arms(pen, true)
		TCT: _targets(pen)
		ECM: _warning(pen)


func _navigation(pen: Look.Stroke) -> void:
	var home := goal(see)
	var way := way_to(see, home) if home != Vector2.INF else Vector2.ZERO
	var rows := [["DATA", clock(see.hour * 3600), "ALT WRN", "100 M"], ["CHRONO", clock(see.now).right(5), "WP MODE", "AUTO"],
		["HDG", "%03d'" % Look.degrees(see.heading), "GPS", "OK"], ["COURSE", "%03d'" % int(way.x), "DEST", Look.range_text(way.y)], ["QNH", "760", "QNF", "760"]]
	for i in rows.size():
		var y := 72 + i * 86
		pen.line(Vector2(10, y), Vector2(402, y))
		for side in 2:
			var x := 16 if side == 0 else 396
			pen.text(Vector2(x, y + 28), rows[i][side * 2], 17, side)
	pen.line(Vector2(206, 72), Vector2(206, 502))
	pen.flush(_ink, Look.GREEN, 1, 2.4)
	for i in rows.size():
		for side in 2:
			pen.text(Vector2(16 if side == 0 else 396, 72 + i * 86 + 64), rows[i][side * 2 + 1], 21, side)
	pen.flush(_ink, YELLOW, 1, 3)


func _arms(pen: Look.Stroke, ground: bool) -> void:
	var y := 104
	for item in see.weapons:
		if item.name != "GUN" and item.name.begins_with("AGM") != ground:
			continue
		var tone: Color = Look.AMBER if item.selected else (Look.GREEN if item.carried else GRAY)
		say(pen, Vector2(30, y), item.name, 24, tone, 0, 3.2)
		say(pen, Vector2(386, y), str(item.count) if item.count >= 0 else "RDY", 24, tone, 1, 3.2)
		if item.selected:
			pen.box(Rect2(18, y - 34, 378, 46))
			pen.flush(_ink, tone, 1, 2.6)
		y += 62
	if see.weapon.begins_with("AGM") != ground:
		return
	field(pen, Vector2(30, 330), "R MAX", "%s KM" % Look.range_text(see.reach) if see.reach > 0 else "----", 356, 20, Look.WHITE)
	field(pen, Vector2(30, 368), "TARGET", "%s KM" % Look.range_text(see.target.distance) if see.target else "NONE", 356, 20, Look.WHITE)
	var words := "LAUNCH" if see.shoot else ("ARMED" if see.nav.armed else "SAFE")
	Look.tab(_ink, Vector2(206, 440), words, 28, Look.RED if see.shoot else (Look.AMBER if see.nav.armed else Look.GREEN))


func _targets(pen: Look.Stroke) -> void:
	var foes := see.contacts.filter(func(contact) -> bool: return contact.kind in [Picture.HOSTILE, Picture.SURFACE])
	foes.sort_custom(func(a, b) -> bool: return a.distance < b.distance)
	for i in mini(foes.size(), 6):
		var foe: Picture.Contact = foes[i]
		var y := 96 + i * 66
		var tone := Look.RED if foe.locked else Look.AMBER
		say(pen, Vector2(18, y), "%d %s" % [i + 1, foe.label.get_slice(" ", 0)], 20, tone)
		say(pen, Vector2(394, y), "%s KM" % Look.range_text(foe.distance), 20, tone, 1)
		say(pen, Vector2(18, y + 26), "%03d'" % Look.degrees(foe.bearing + see.heading), 16, Look.GREEN)
		say(pen, Vector2(394, y + 26), "H %d M" % roundi(foe.place.y), 16, Look.GREEN, 1)
	if foes.is_empty():
		say(pen, Vector2(206, 260), "NO TARGETS", 24, GRAY, .5)


func _warning(pen: Look.Stroke) -> void:
	var middle := Vector2(206, 236)
	const R := 158.0
	pen.arc(middle, R, 0, TAU, 60)
	pen.arc(middle, R * .5, 0, TAU, 40)
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12)
		pen.line(middle + way * R, middle + way * (R - 12))
	pen.flush(_ink, Color(Look.GREEN, .8), 1, 2.4)
	Look.aircraft(_ink, middle, 0, 15, Look.WHITE)
	for contact in see.contacts:
		var at := middle + Faces.threat(contact) * R
		if contact.kind == Picture.MISSILE and fposmod(see.now, .3) < .2:
			_ink.draw_circle(at, 13, Color(Look.RED, .8), true, -1, true)
			say(pen, at + Vector2(0, 8), "M", 16, Look.WHITE, .5)
		elif contact.kind == Picture.HOSTILE and contact.speed > 0:
			pen.box(Rect2(at - Vector2(17, 14), Vector2(34, 28)))
			say(pen, at + Vector2(0, 8), Faces.CODES.get(contact.label.get_slice(" ", 0), "U"), 16, Look.RED if contact.hunting else Look.AMBER, .5)
	var stocked := see.flares >= 0
	var chaff := see.chaff if stocked else 120
	var flares := see.flares if stocked else 60
	field(pen, Vector2(18, 440), "CHAFF", str(chaff), 170, 18, Look.AMBER if chaff < 4 else Look.WHITE)
	field(pen, Vector2(224, 440), "FLARE", str(flares), 170, 18, Look.AMBER if flares < 4 else Look.WHITE)
	Look.tab(_ink, Vector2(206, 480), ["QUIET", "LOCK", "LAUNCH"][see.warning], 22, [Look.GREEN, Look.AMBER, Look.RED][see.warning])
