extends "res://flight/cockpit/viper_pages/look.gd"
## ENG and FCS: a legend in the middle, with the left side of the jet on its left.
const Systems := preload("res://flight/cockpit/hornet_systems.gd")
const CHANNELS := {"LEF": 2, "TEF": 4, "AIL": 2, "RUD": 2, "STAB": 4}


static func engines(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	pen.text(Vector2(116, 38), "LEFT", 21, .5)
	pen.text(Vector2(396, 38), "RIGHT", 21, .5)
	pen.flush(on, CYAN, 1, 3)
	var rows := [
		["N1 RPM", jet.fan, "%d", 103.0], ["N2 RPM", jet.core, "%d", 102.0], ["EGT", jet.egt, "%d", 952.0],
		["FF", jet.supply, "%d", INF], ["NOZ POS", jet.nozzles, "%d", INF], ["OIL PSI", jet.pressure, "%d", INF],
		["HYD PSI", jet.hydraulic, "%d", INF]]
	for i in rows.size():
		var y := 86.0 + i * 41
		pen.text(Vector2(256, y), rows[i][0], 19, .5)
		pen.flush(on, GREEN, 1, 2.8)
		for side in 2:
			var value: float = rows[i][1][side]
			var bad: bool = value > rows[i][3] or jet.lit("LR"[side] + (" OIL PR" if i == 5 else " HYD")) and i > 4
			var step := 10 if value > 1000 else 1
			pen.text(Vector2(156 if side == 0 else 436, y + 3), rows[i][2] % (roundi(value / step) * step), 27, 1)
			pen.flush(on, RED if bad else WHITE, 1, 3.3)
	var y := 386.0
	if jet.apu > 5:
		pen.text(Vector2(256, y), "APU %d%%" % roundi(jet.apu), 24, .5)
		pen.flush(on, CYAN, 1, 3)
	elif jet.burning:
		if fposmod(see.now, .6) < .4:
			tab(on, Vector2(256, y - 10), "R ENG FIRE", 24, RED)
	elif jet.condition < 1:
		pen.text(Vector2(256, y), "AIRFRAME %d%%" % roundi(jet.condition * 100), 21, .5)
		pen.flush(on, AMBER if jet.condition > .4 else RED, 1, 3)
	pen.text(Vector2(256, 436), "FUEL %d" % (roundi(jet.fuel / 10) * 10), 26, .5)
	pen.flush(on, AMBER if jet.lit("BINGO") else GREEN, 1, 3.4)


## Where the surfaces stand, and which channels of the computers have dropped out.
static func controls(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	var angles := jet.surfaces()
	var row := 0
	for title: String in angles:
		var y := 52.0 + row * 60
		pen.text(Vector2(256, y + 10), title, 22, .5)
		pen.flush(on, GREEN, 1, 3)
		for side in 2:
			var out := side * 2 - 1
			var value := roundi(angles[title][side])
			var x := 256.0 + out * 186
			pen.text(Vector2(x, y + 12), str(absi(value)), 27, .5)
			if value:
				# The arrow shows which way the edge has moved.
				var tip := Vector2(x + out * 46, y + 11 * signf(value))
				pen.line(tip - Vector2(0, 22 * signf(value)), tip)
				pen.path([tip + Vector2(-6, -8 * signf(value)), tip, tip + Vector2(6, -8 * signf(value))])
			pen.flush(on, WHITE, 1, 3.2)
			_grid(on, pen, Vector2(256 + out * 96, y), CHANNELS[title], jet.condition < 1 - .1 * (row + side * 2) - .15)
		row += 1
	pen.text(Vector2(28, 384), "AOA %.1f" % jet.alpha, 20)
	pen.text(Vector2(484, 384), "G-LIM 7.5", 20, 1)
	pen.text(Vector2(28, 416), "FLAPS " + ("AUTO" if jet.flaps < 5 else ("HALF" if jet.flaps < 35 else "FULL")), 20)
	pen.text(Vector2(484, 416), "%.1f G" % jet.load, 20, 1)
	pen.flush(on, GREEN, 1, 3)
	pen.text(Vector2(256, 450), "CAS OK" if jet.condition > .6 else "FCS DEGD", 24, .5)
	pen.flush(on, GREEN if jet.condition > .6 else AMBER, 1, 3.3)


static func _grid(on: Control, pen: Stroke, at: Vector2, channels: int, failed: bool) -> void:
	const CELL := 19.0
	var corner := at - Vector2(channels, 1) * CELL * .5
	for i in channels:
		pen.box(Rect2(corner + Vector2(i * CELL, 0), Vector2.ONE * CELL))
	pen.flush(on, Color(GREEN, .7), 1, 2.2)
	if failed:
		for i in range(channels / 2, channels):
			var cell := Rect2(corner + Vector2(i * CELL, 0), Vector2.ONE * CELL).grow(-4)
			pen.line(cell.position, cell.end)
			pen.line(Vector2(cell.end.x, cell.position.y), Vector2(cell.position.x, cell.end.y))
		pen.flush(on, AMBER, 1, 3)
