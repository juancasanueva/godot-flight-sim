extends "res://flight/cockpit/lightning_pages/signs.gd"
## EFI: attitude, speed and height above a compass card. HUD: the symbols of the helmet again.
const LADDER := 5.6 # Pixels a degree.


static func show(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var middle := room.x * .5
	var split := room.y * .56
	var box := Rect2(middle - 126, 50, 252, split - 66)
	ball(on, pen, see, box, LADDER)
	pen.line(Vector2(0, split), Vector2(room.x, split))
	pen.flush(on, PALE, 1, 2.2)
	pen.box(Rect2(middle - 28, 18, 56, 28))
	pen.text(Vector2(middle, 40), "%03d" % degrees(see.heading), 18, .5)
	var hdg := rad_to_deg(see.heading)
	for i in range(-2, 3):
		var mark := (roundi(hdg / 10) + i) * 10
		var x := (mark - hdg) * 7.4
		if absf(x) > 44 and absf(x) < 122:
			pen.text(Vector2(middle + x, 42), "%02d" % (posmod(mark, 360) / 10), 14, .5)
	pen.flush(on, PALE, 1, 2.7)
	_air(on, pen, see, room, box)
	_card(on, pen, see, room, split)
	title(on, pen, see, "EFI")


## A small window: the ball alone, with speed and height.
static func mini(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	ball(on, pen, see, Rect2(2, 2, room.x - 4, room.y - 4), 3.6)
	for item in [[8.0, str(see.panel.speed_kt), 62.0], [room.x - 78, str(see.panel.altitude_ft), 70.0]]:
		var box := Rect2(item[0], room.y * .5 - 14, item[2], 28)
		on.draw_rect(box, Color(NIGHT, .75))
		pen.text(Vector2(box.end.x - 6, box.get_center().y + 8), item[1], 16, 1)
	pen.flush(on, PALE, 1, 2.8)


## Sky and ground inside a window, the ladder in degrees and the path of the jet.
static func ball(on: Control, pen: Stroke, see: Picture, box: Rect2, unit: float) -> void:
	var frame := corners(box)
	var mid := box.get_center()
	var tilt := Vector2.RIGHT.rotated(see.panel.bank)
	var down := Vector2.DOWN.rotated(see.panel.bank)
	var level := mid + down * rad_to_deg(see.panel.pitch) * unit
	on.draw_rect(box, SKY)
	var far := box.size.length() * 2
	var ground := PackedVector2Array([level - tilt * far, level + tilt * far, level + tilt * far + down * far * 4, level - tilt * far + down * far * 4])
	for part in Geometry2D.intersect_polygons(ground, frame):
		on.draw_colored_polygon(part, EARTH)
	inside(pen, level - tilt * far, level + tilt * far, frame)
	pen.flush(on, PALE, 1, 3.4)
	var inner := corners(box.grow(-6))
	var rungs := box.grow_individual(-6, -6, -6, -32) # The lower edge belongs to the bank.
	var ladder := corners(rungs)
	for i in range(-17, 18):
		var at := level - down * i * 5 * unit
		if i == 0 or absf(at.x - mid.x) > box.size.x * .5 or absf(at.y - mid.y) > box.size.y * .5:
			continue
		for side: int in [-1, 1]:
			var from := at + tilt * side * 26
			var to := at + tilt * side * 74
			if i > 0:
				inside(pen, from, to, ladder)
			else:
				for dash in 3:
					inside(pen, from.lerp(to, dash / 3.0), from.lerp(to, (dash + .6) / 3), ladder)
			inside(pen, to, to + down * signi(i) * 7, ladder)
		var spot := at - tilt * 90
		if rungs.grow(-6).has_point(spot):
			pen.text(spot + Vector2(0, 6), str(absi(i * 5)), 12, .5)
	pen.flush(on, PALE, 1, 2.3)
	# The path marker, drawn over the ladder where the jet goes.
	var path := mid + Vector2(atan2(see.path.x, -see.path.z), -asin(clampf(see.path.y, -1, 1))) * rad_to_deg(1) * unit
	path = path.clamp(box.position + Vector2(24, 20), box.end - Vector2(24, 20))
	pen.arc(path, 8, 0, TAU, 22)
	pen.line(path - Vector2(22, 0), path - Vector2(8, 0))
	pen.line(path + Vector2(8, 0), path + Vector2(22, 0))
	pen.line(path - Vector2(0, 8), path - Vector2(0, 17))
	pen.flush(on, PALE, 1, 3)
	# Bank: a pointer at the lower edge.
	var foot := Vector2(mid.x, box.position.y) + Vector2(0, box.size.y * .5)
	var radius := box.size.y * .5 - 16
	for degree: int in [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60]:
		var way := Vector2.DOWN.rotated(deg_to_rad(degree))
		inside(pen, foot + way * radius, foot + way * (radius + (10 if degree % 30 == 0 else 6)), inner)
	var low := Vector2.DOWN.rotated(clampf(see.panel.bank, -1.05, 1.05))
	var tip := foot + low * (radius - 2)
	if box.has_point(tip):
		pen.path([tip, tip - low * 14 + low.orthogonal() * 7, tip - low * 14 - low.orthogonal() * 7], true)
	pen.flush(on, PALE, 1, 2.4)


# Speed at the left and height at the right, each with its dots, and the readings below them.
static func _air(on: Control, pen: Stroke, see: Picture, room: Vector2, box: Rect2) -> void:
	var jet: Systems = see.systems
	var y := box.position.y + box.size.y * .42
	var left := box.position.x - 68
	var right := box.end.x + 68
	dots(on, pen, Vector2(left, y), 48, see.panel.speed_kt / 100.0, str(see.panel.speed_kt), PALE)
	dots(on, pen, Vector2(right, y), 48, see.panel.altitude_ft / 1000.0, str(see.panel.altitude_ft), PALE)
	var rows := [["GS", str(ground_speed(see))], ["M", "%.2f" % jet.mach], ["AOA", "%.1f" % jet.alpha], ["G", "%.1f" % jet.load]]
	for i in rows.size():
		pen.text(Vector2(left - 40, y + 82 + i * 23), rows[i][0], 14)
		pen.text(Vector2(left + 50, y + 82 + i * 23), rows[i][1], 14, 1)
	pen.text(Vector2(right + 42, y + 82), str(roundi(see.panel.climb * 19.685) * 10), 14, 1)
	pen.text(Vector2(right + 42, y + 105), "R%d" % see.panel.clearance_ft, 14, 1)
	pen.flush(on, PALE, 1, 2.6)


# The compass card with the route's pointer in green and the nearest runway's in cyan.
static func _card(on: Control, pen: Stroke, see: Picture, room: Vector2, split: float) -> void:
	var rim := minf(116, (room.y - split) * .5 - 26)
	var mid := Vector2(room.x * .5, split + rim + 30)
	for i in 72:
		var way := Vector2.UP.rotated(i * TAU / 72 - see.heading)
		pen.line(mid + way * rim, mid + way * (rim - (15 if i % 2 == 0 else 9)))
	pen.path([mid + Vector2(-8, -rim - 15), mid + Vector2(0, -rim - 3), mid + Vector2(8, -rim - 15)], true)
	for i in 12:
		var way := Vector2.UP.rotated(i * TAU / 12 - see.heading)
		pen.text(mid + way * (rim - 29) + Vector2(0, 7), "NESW"[i / 3] if i % 3 == 0 else str(i * 3), 15, .5)
	pen.line(mid + Vector2(0, -18), mid + Vector2(0, 16))
	pen.line(mid + Vector2(-14, -2), mid + Vector2(14, -2))
	pen.line(mid + Vector2(-6, 14), mid + Vector2(6, 14))
	pen.flush(on, PALE, 1, 2.8)
	var own := Vector2(see.position.x, see.position.z)
	var home := Rose.nearest(see)
	var goals := [[see.nav.route[0] if not see.nav.route.is_empty() else Vector2.INF, LIME, "STPT", 14.0, 0], [home, AQUA, "TCN", room.x - 14, 1]]
	for goal in goals:
		var to: Vector2 = goal[0]
		var lines: Array[String] = ["---/--", "--:--"]
		if to != Vector2.INF:
			var line := to - own
			var way := Vector2.UP.rotated(atan2(line.x, -line.y) - see.heading)
			var side := way.orthogonal()
			pen.path([mid + way * (rim + 4), mid + way * (rim - 16) + side * 9, mid + way * (rim - 16) - side * 9], true)
			pen.line(mid + way * (rim - 17), mid + way * (rim * .5))
			pen.line(mid - way * (rim * .5), mid - way * rim)
			lines = Rose.steering(see, to)
		legend(pen, Vector2(goal[3], split + 32), [goal[2], lines[0], lines[1]], goal[4], 14)
		pen.flush(on, goal[1], 1, 2.9)
	pen.text(Vector2(14, room.y - 16), clock(see), 14)
	pen.text(Vector2(room.x - 14, room.y - 16), "BRG UP", 14, 1)
	pen.flush(on, PALE, 1, 2.6)


# --- HUD --------------------------------------------------------------------------------------

## The helmet's symbols, for a pilot who looks at the panel.
static func repeat(on: Control, pen: Stroke, see: Picture, room: Vector2, mirror: Texture2D, region: Rect2) -> void:
	if mirror:
		var wide := room.x - 16
		var tall := wide * region.size.y / region.size.x
		if tall > room.y - 90:
			tall = room.y - 90
			wide = tall * region.size.x / region.size.y
		on.draw_texture_rect_region(mirror, Rect2(Vector2(room.x - wide, room.y - tall + 40) * .5, Vector2(wide, tall)), region)
	title(on, pen, see, "HUD")


static func glance(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var mid := room.x * .5
	pen.box(Rect2(mid - 36, 20, 72, 34))
	pen.text(Vector2(mid, 46), "%03d" % degrees(see.heading), 22, .5)
	var hdg := rad_to_deg(see.heading)
	for i in range(-3, 4):
		var mark := (roundi(hdg / 10) + i) * 10
		var x := (mark - hdg) * 3.9
		if absf(x) < 118:
			pen.text(Vector2(mid + x, 82), "%02d" % (posmod(mark, 360) / 10), 13, .5)
			pen.line(Vector2(mid + x, 88), Vector2(mid + x, 94))
	for item in [[10.0, 84.0, str(see.panel.speed_kt)], [room.x - 104, 94.0, str(see.panel.altitude_ft)]]:
		pen.box(Rect2(item[0], 116, item[1], 34))
		pen.text(Vector2(item[0] + item[1] - 8, 142), item[2], 20, 1)
	pen.flush(on, LIME, 1, 3)
