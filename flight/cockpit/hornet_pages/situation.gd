extends "res://flight/cockpit/viper_pages/map.gd"
## HSI: the moving map under a compass rose, with the jet in the middle.
const OWN_ := Vector2(256, 262)
const ROSE := 166.0 # Pixels to the selected range.


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	on.draw_rect(Rect2(0, 0, SIZE, SIZE), Color(.01, .03, .07, .30)) # Mute the chart under the symbols.
	for strip in see.nav.runways():
		on.draw_line(project(strip[0], see, OWN_, ROSE), project(strip[1], see, OWN_, ROSE), WHITE, 4, true)
	_names(on, pen, see)
	_compass(on, pen, see)
	var last := OWN_
	for point in see.nav.route:
		var at := project(point, see, OWN_, ROSE)
		pen.line(last, at)
		pen.arc(at, 9, 0, TAU, 14)
		on.draw_circle(at, 3, PINK, true, -1, true)
		last = at
	pen.flush(on, PINK, 1, 3.4)
	for contact in see.contacts if see.nav.radar else []:
		_contact(on, pen, see, contact, OWN_, ROSE)
	# The jet from above.
	for run in [[Vector2(0, -20), Vector2(0, 18)], [Vector2(-17, 3), Vector2(17, 3)], [Vector2(-8, 16), Vector2(8, 16)]]:
		pen.line(OWN_ + run[0], OWN_ + run[1])
	pen.flush(on, WHITE, 1, 4)
	pen.text(OWN_ + Vector2(-34, 9), "%dT" % see.panel.speed_kt, 20, 1)
	pen.text(OWN_ + Vector2(34, 9), "%dG" % roundi(see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384), 20)
	pen.flush(on, WHITE, 1, 3)
	tab(on, Vector2(176, 24), "SCL/%d" % see.nav.km, 20, GREEN)
	_field(on, pen, see)
	_waypoint(on, pen, see)
	if not see.nav.radar:
		pen.text(Vector2(484, 446), "LINK OFF", 20, 1)
		pen.flush(on, AMBER, 1, 3)


static func _names(on: Control, pen: Stroke, see: Picture) -> void:
	var named := see.nav.places()
	var taken: Array[Rect2] = []
	for title: String in named:
		var at := project(named[title], see, OWN_, ROSE)
		if not Rect2(20, 100, 440, 330).has_point(at):
			continue
		on.draw_circle(at, 5, CYAN, true, -1, true)
		var words := Rect2(at + Vector2(10, -20), Vector2(Stroke.width(title, 17), 22))
		if taken.any(func(other: Rect2) -> bool: return other.intersects(words)):
			continue
		taken.append(words)
		pen.text(at + Vector2(10, -4), title, 17)
	pen.flush(on, CYAN, 1, 2.6)


static func _compass(on: Control, pen: Stroke, see: Picture) -> void:
	for i in 72:
		var way := Vector2.UP.rotated(i * TAU / 72 - see.heading)
		pen.line(OWN_ + way * ROSE, OWN_ + way * (ROSE + (12 if i % 2 == 0 else 7)))
	pen.arc(OWN_, ROSE, 0, TAU, 80)
	pen.flush(on, Color(GREEN, .85), 1, 2.4)
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12 - see.heading)
		pen.text(OWN_ + way * (ROSE + 27) + Vector2(0, 9), "NESW"[i / 3] if i % 3 == 0 else str(i * 3), 23 if i % 3 == 0 else 17, .5)
	pen.flush(on, GREEN, 1, 3)
	var top := OWN_ + Vector2(0, -ROSE)
	on.draw_colored_polygon([top + Vector2(-9, 18), top + Vector2(9, 18), top + Vector2(0, 2)], WHITE)
	# Where the wind and the slip carry the jet.
	var track := Vector2.UP.rotated(atan2(see.path.x, -see.path.z)) * ROSE
	pen.arc(OWN_ + track, 7, 0, TAU, 14)
	pen.flush(on, WHITE, 1, 2.8)
	pen.text(Vector2(22, 456), "%03d'" % degrees(see.heading), 24)
	pen.flush(on, GREEN, 1, 3.2)


static func _bearing(see: Picture, to: Vector2) -> float:
	var line := to - Vector2(see.position.x, see.position.z)
	return atan2(line.x, -line.y)


# A pointer on the rose, with its tail on the far side.
static func _pointer(on: Control, see: Picture, to: Vector2, color: Color) -> void:
	var way := Vector2.UP.rotated(_bearing(see, to) - see.heading)
	var tip := OWN_ + way * (ROSE - 2)
	on.draw_colored_polygon([tip, tip - way * 18 + way.orthogonal() * 9, tip - way * 18 - way.orthogonal() * 9], color)
	on.draw_line(OWN_ - way * (ROSE - 18), OWN_ - way * (ROSE - 2), color, 5, true)


# The nearest airfield stands in for the TACAN station.
static func _field(on: Control, pen: Stroke, see: Picture) -> void:
	var own := Vector2(see.position.x, see.position.z)
	var home := Vector2.INF
	for strip in see.nav.runways():
		var middle: Vector2 = (strip[0] + strip[1]) * .5
		if home == Vector2.INF or middle.distance_to(own) < home.distance_to(own):
			home = middle
	if home == Vector2.INF:
		return
	_pointer(on, see, home, GREEN)
	pen.text(Vector2(22, 34), "TCN", 18)
	pen.text(Vector2(22, 60), "%03d'" % degrees(_bearing(see, home)), 18)
	pen.text(Vector2(22, 86), range_text(home.distance_to(own)) + " KM", 18)
	pen.flush(on, GREEN, 1, 3)


static func _waypoint(on: Control, pen: Stroke, see: Picture) -> void:
	if not see.nav.guidance or see.nav.route.is_empty():
		return
	var next := see.nav.route[0]
	var away := next.distance_to(Vector2(see.position.x, see.position.z))
	_pointer(on, see, next, PINK)
	pen.text(Vector2(490, 38), see.nav.guidance.get_slice(" ", 0), 26, 1)
	pen.text(Vector2(490, 62), "%03d'" % degrees(_bearing(see, next)), 20, 1)
	pen.text(Vector2(490, 86), range_text(away) + " KM", 20, 1)
	var seconds := roundi(away / maxf(see.speed, 30))
	pen.text(Vector2(490, 110), "%d:%02d" % [seconds / 60, seconds % 60], 20, 1)
	pen.flush(on, PINK, 1, 3.1)
