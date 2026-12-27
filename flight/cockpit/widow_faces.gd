extends "res://flight/cockpit/strike_faces.gd"
## One transparent texture for the YF-23's wide combiner, the amber lines of the up-front
## controller, the tall engine display and the radio.
const WidowSystems := preload("res://flight/cockpit/widow_systems.gd")
## As SPOT of strike_faces.gd: where the symbols stand upright behind the glass.
const PLACE := Vector3(0, -.030, -.684)
const SHEET := Vector2i(1240, 940)
const ROW := Rect2(0, 616, 600, 49) # The first line of six, one below the other.
const ROW_STEP := 54
const MONITOR := Rect2(904, 0, 328, 728)
const RADIO := Rect2(904, 736, 238, 70)
const EMBER := Color("ffb04c") # The letters of the controller.


## As through() of strike_faces.gd, for this glass.
static func pierce(way: Vector3, eye := Vector3.ZERO) -> Vector2:
	if way.z > -.05:
		return Vector2.INF
	var spot := eye + way * ((PLACE.z - eye.z) / way.z) - PLACE
	return Vector2(spot.x, -spot.y) * SCALE


static func row_of(i: int) -> Rect2:
	return Rect2(ROW.position + Vector2(0, i * ROW_STEP), ROW.size)


func _on_glass(way: Vector3) -> Vector2:
	return pierce(way, see.eye)


func _draw() -> void:
	ink = Color("b8ebd9") if panel.night else Color("eaeadf")
	draw_set_transform(Vector2.ZERO)
	for i in 6:
		draw_rect(row_of(i), Color("110a05"))
	draw_rect(MONITOR, Color("05070a"))
	draw_rect(RADIO, Color("0c0703"))
	if not panel.powered:
		return
	_combiner()
	_upfront()
	_engines()
	_radio()


# --- Up-front controller ---------------------------------------------------------------

## Six lines of two fields. With a route to fly the first four give steering data.
func upfront() -> Array:
	var nav := panel.avionics
	var time := "%02d:%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60, int(see.hour * 3600) % 60]
	var rows := [["B %d LB" % see.systems.bingo, "STR 0"], ["TCN 23X", "R %d'" % mini(panel.clearance_ft, 9990)], ["IFF3-1200", time], ["QNH 29.92", "ENVELOPE"]]
	if nav.guidance and not nav.route.is_empty():
		var lines := Rose.steering(see, nav.route[0])
		var ground := roundi(see.speed * Vector2(see.path.x, see.path.z).length() * 1.94384)
		rows = [[lines[0], "STR " + nav.guidance.get_slice(" ", 0)], ["ETE " + lines[1], "R %d'" % mini(panel.clearance_ft, 9990)],
			["T %d" % panel.speed_kt, time], ["G %d" % ground, "FL %d" % (panel.altitude_ft / 100)]]
	return rows + [["C 132550", "C 124850"], ["CA 12", "15 CB"]]


func _upfront() -> void:
	var rows := upfront()
	for i in rows.size():
		draw_set_transform(row_of(i).position)
		_symbols(12, ROW.size.y * .5, rows[i][0], 29, 0)
		_symbols(ROW.size.x - 12, ROW.size.y * .5, rows[i][1], 29, 1)
		_pen.flush(self, EMBER, 1, 3.6)


# --- Engine display --------------------------------------------------------------------

func _engines() -> void:
	draw_set_transform(MONITOR.position)
	var jet: WidowSystems = see.systems
	var tone := Color("ffe08a") if panel.night else PALE
	const SIDES := [66.0, 262.0]
	const MIDDLE := 164.0
	var rows := [["RPM %", jet.core, 1, 88.0, 99.5], ["EGT C", jet.egt, 10, 138.0, 1080.0], ["FF", jet.supply, 100, 188.0, INF], ["OIL PSI", jet.pressure, 1, 238.0, INF]]
	_symbols(MIDDLE, 34, "ENGINE", 20)
	_symbols(SIDES[0], 34, "L", 24)
	_symbols(SIDES[1], 34, "R", 24)
	for row in rows:
		_symbols(MIDDLE, row[3], row[0], 14)
	_symbols(MIDDLE, 318, "NOZ %", 14)
	_symbols(MIDDLE, 424, "HYD", 14)
	for y in [394, 454]:
		_pen.line(Vector2(16, y), Vector2(312, y))
	_pen.flush(self, tone, 1, 2.5)
	for side in 2:
		var x: float = SIDES[side]
		for row in rows:
			var value: float = row[1][side]
			var bad: bool = value > row[4] or row[0] == "OIL PSI" and jet.lit("LR"[side] + " OIL PRESS")
			_symbols(x, row[3], str(roundi(value / row[2]) * int(row[2])), 25)
			_pen.flush(self, RED if bad else tone, 1, 3.4)
		# The flat nozzle from the side: two flaps that open away from each other.
		var gape := deg_to_rad(4 + 26 * clampf(jet.nozzles[side] / 100, 0, 1))
		for way in [-1, 1]:
			var root := Vector2(x - 34, 306 + way * 17)
			_pen.path([root + Vector2(-14, 0), root, root + Vector2(62, 0).rotated(way * (gape - .22))])
		_pen.flush(self, tone, 1, 3.4)
		_symbols(x, 366, str(roundi(jet.nozzles[side])), 21)
		_symbols(x, 424, str(roundi(jet.psi(side) / 50) * 50), 21)
		_pen.flush(self, tone, 1, 3)
	var low := jet.lit("BINGO") or jet.lit("FUEL LOW")
	for row in [["FUEL LB", str(roundi(jet.fuel / 10) * 10), 494.0, low], ["BINGO", str(roundi(jet.bingo)), 542.0, false],
			["F TEMP", "%d" % roundi(24 + .02 * jet.egt[0]), 590.0, false]]:
		_symbols(22, row[2], row[0], 15, 0)
		_pen.flush(self, tone, 1, 2.6)
		_symbols(306, row[2], row[1], 25, 1)
		_pen.flush(self, GOLD if row[3] else tone, 1, 3.4)
	# Centre of gravity on its scale.
	_symbols(22, 640, "CG", 15, 0)
	for mark in range(20, 34):
		var x := remap(mark, 20, 33, 26, 302)
		_pen.line(Vector2(x, 694), Vector2(x, 694 - (14 if mark % 5 == 0 else 7)))
		if mark % 5 == 0:
			_symbols(x, 712, str(mark), 12)
	_pen.line(Vector2(26, 694), Vector2(302, 694))
	_symbols(306, 640, "%.1f" % jet.balance(), 21, 1)
	_pen.flush(self, tone, 1, 2.6)
	var at := remap(jet.balance(), 20, 33, 26, 302)
	draw_colored_polygon([Vector2(at, 678), Vector2(at + 9, 662), Vector2(at - 9, 662)], GOLD)


func _radio() -> void:
	draw_set_transform(RADIO.position)
	_symbols(RADIO.size.x * .5, RADIO.size.y * .5, "251.000", 32)
	_pen.flush(self, EMBER, 1, 4)
