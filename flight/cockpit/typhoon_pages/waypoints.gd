extends "res://flight/cockpit/typhoon_pages/signs.gd"
## WYPT: the way ahead as a table, the next point in blue and in full below it.
const COLUMNS := [38.0, 104.0, 222.0, 352.0, 456.0]
const ROWS := 11


## Lines of the table: number, kind, name, distance and time of arrival.
static func rows(see: Picture) -> Array:
	var table := []
	var last := Vector2(see.position.x, see.position.z)
	var named := see.nav.places()
	var away := 0.0
	for i in see.nav.route.size():
		var point: Vector2 = see.nav.route[i]
		away += point.distance_to(last)
		var hours := fposmod(see.hour + away / maxf(see.speed, 60) / 3600, 24)
		table.append(["%02d" % (i + 1), "DP", _name(named, point, i), range_text(point.distance_to(last)) + "KM", "%02d:%02d" % [int(hours), int(hours * 60) % 60]])
		last = point
	# Without a route the table lists what lies around the jet.
	if table.is_empty():
		var titles := named.keys()
		var here := Vector2(see.position.x, see.position.z)
		titles.sort_custom(func(a: String, b: String) -> bool: return here.distance_squared_to(named[a]) < here.distance_squared_to(named[b]))
		for title: String in titles.slice(0, ROWS):
			var lines := Rose.steering(see, named[title])
			table.append(["--", "REF", title.left(9), lines[0].get_slice("/", 1) + "KM", "%s'" % lines[0].get_slice("/", 0)])
	return table


static func _name(named: Dictionary, point: Vector2, index: int) -> String:
	for title: String in named:
		if point.distance_to(named[title]) < 700:
			return title.left(9)
	return "WP%02d" % (index + 1)


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var table := rows(see)
	pen.box(Rect2(12, 22, 488, 360))
	pen.box(Rect2(12, 396, 488, 92))
	pen.flush(on, WHITE, 1, 2.8)
	for i in mini(table.size(), ROWS):
		for k in 5:
			pen.text(Vector2(COLUMNS[k], 54 + i * 32), table[i][k], 17, .5)
		pen.flush(on, AQUA if i == 0 else WHITE, 1, 2.8)
	if see.nav.guidance and not see.nav.route.is_empty():
		var lines := Rose.steering(see, see.nav.route[0])
		pen.text(Vector2(30, 428), "%s  %s" % [table[0][0], table[0][2]], 19)
		pen.text(Vector2(484, 428), "%s'  %s KM" % [lines[0].get_slice("/", 0), lines[0].get_slice("/", 1)], 19, 1)
		pen.text(Vector2(30, 464), "TTG %s" % lines[1], 19)
	else:
		pen.text(Vector2(30, 428), "NO ROUTE", 19)
	pen.text(Vector2(484, 464), "%02d:%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60, int(see.hour * 3600) % 60], 19, 1)
	pen.flush(on, AQUA, 1, 3)
