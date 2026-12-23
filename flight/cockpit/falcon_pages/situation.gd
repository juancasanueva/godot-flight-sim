extends "res://flight/cockpit/viper_pages/map.gd"
## HSD: heading up, the jet low on the glass, range rings, the radar's fan, the route and
## everything in the air, over a dark chart.
const Scope := preload("res://flight/cockpit/falcon_pages/scope.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const OWN_ := Vector2(256, 344)
const FAR := 276.0 # Pixels to the selected range.
const LABELS := ["DEP", "DCPL", "NORM", "MSG", "CNTL"]


static func draw(on: Control, pen: Stroke, see: Picture, traffic := true) -> void:
	on.draw_rect(Rect2(0, 0, SIZE, SIZE), Color(0, .004, .006, .62)) # A dark chart under bright symbols.
	for strip in see.nav.runways():
		on.draw_line(project(strip[0], see, OWN_, FAR), project(strip[1], see, OWN_, FAR), WHITE, 4, true)
	_rings(on, pen, see)
	_names(on, pen, see)
	var last := Vector2.INF
	for point: Vector2 in see.nav.route:
		var at := project(point, see, OWN_, FAR)
		if last != Vector2.INF:
			pen.line(last, at)
		pen.arc(at, 6, 0, TAU, 14)
		last = at
	pen.flush(on, WHITE, 1, 3)
	for contact in see.contacts if traffic else []:
		if contact.kind == Picture.ALLY:
			_friend(on, pen, see, contact)
		else:
			_contact(on, pen, see, contact, OWN_, FAR)
	# The jet itself.
	pen.line(OWN_ + Vector2(0, -16), OWN_ + Vector2(0, 20))
	pen.line(OWN_ + Vector2(-13, -2), OWN_ + Vector2(13, -2))
	pen.line(OWN_ + Vector2(-6, 16), OWN_ + Vector2(6, 16))
	pen.flush(on, Scope.BLUE, 1, 4)
	for i in 5:
		Scope.key(on, pen, Vector2(256 + (i - 2) * KEYS, 32), LABELS[i])
	Scope.distance(on, pen, see)
	_steerpoint(on, pen, see)


static func _rings(on: Control, pen: Stroke, see: Picture) -> void:
	for r: float in [FAR / 3, FAR]:
		pen.arc(OWN_, r, 0, TAU, 80)
	for i in 4:
		var way := Vector2.UP.rotated(i * PI / 2 - see.heading)
		pen.line(OWN_ + way * FAR / 3, OWN_ + way * (FAR / 3 - 12))
		if i == 0:
			var tip := OWN_ + way * (FAR / 3 + 15)
			pen.path([OWN_ + way * FAR / 3 + way.orthogonal() * 8, tip, OWN_ + way * FAR / 3 - way.orthogonal() * 8])
	pen.flush(on, WHITE, 1, 2.8)
	# What the radar scans.
	if see.nav.radar:
		pen.arc(OWN_, FAR * 2 / 3, -PI / 2 - Scope.SCAN, -PI / 2 + Scope.SCAN, 48)
		for s in [-1, 1]:
			pen.line(OWN_, OWN_ + Vector2.UP.rotated(s * Scope.SCAN) * FAR * 2 / 3)
		pen.flush(on, Scope.BLUE, 1, 2.8)


static func _names(on: Control, pen: Stroke, see: Picture) -> void:
	var named := see.nav.places()
	var taken: Array[Rect2] = [Rect2(0, 100, 74, 92), Rect2(0, 380, 130, 90)]
	for title: String in named:
		var at := project(named[title], see, OWN_, FAR)
		var words := Rect2(at + Vector2(10, -18), Vector2(Stroke.width(title, 17), 20))
		if not Rect2(16, 56, 480, 400).encloses(words) or taken.any(func(other: Rect2) -> bool: return other.intersects(words)):
			continue
		taken.append(words)
		on.draw_circle(at, 4, GREEN, true, -1, true)
		pen.text(at + Vector2(10, -2), title, 17)
	pen.flush(on, GREEN, 1, 2.8)


static func _friend(on: Control, pen: Stroke, see: Picture, contact: Picture.Contact) -> void:
	var at := project(Vector2(contact.place.x, contact.place.z), see, OWN_, FAR)
	if at.distance_to(OWN_) > FAR:
		return
	var way := Vector2.UP.rotated(contact.course - see.heading)
	pen.arc(at, 10, 0, TAU, 18)
	pen.line(at + way * 10, at + way * 24)
	pen.flush(on, GREEN, 1, 3.4)


# Bearing and distance of the next point of the route, or of the nearest field.
static func _steerpoint(on: Control, pen: Stroke, see: Picture) -> void:
	var to: Vector2 = see.nav.route[0] if not see.nav.route.is_empty() else Rose.nearest(see)
	if to == Vector2.INF:
		return
	var line := to - Vector2(see.position.x, see.position.z)
	var course := atan2(line.x, -line.y)
	const AT := Vector2(44, 428)
	on.draw_rect(Rect2(8, 372, 122, 92), Color(0, 0, 0, .5))
	pen.arc(AT, 19, 0, TAU, 24)
	var way := Vector2.UP.rotated(course - see.heading)
	pen.path([AT + way.rotated(.45) * 20, AT + way * 31, AT + way.rotated(-.45) * 20])
	pen.text(AT + Vector2(0, 7), "%02d" % (degrees(course) / 10), 14, .5)
	pen.text(Vector2(14, 394), "%03d %s" % [degrees(course), range_text(line.length())], 17)
	pen.flush(on, Scope.BLUE, 1, 3)
	if see.nav.guidance:
		pen.text(Vector2(498, 70), see.nav.guidance.get_slice(" ", 0), 19, 1)
		pen.flush(on, WHITE, 1, 3)
