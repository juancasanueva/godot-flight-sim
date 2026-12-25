extends "res://flight/cockpit/gripen_pages/signs.gd"
## CHKL: the list for the take-off or the landing, whose lines tick themselves, and EMGY: what is wrong
## with the jet and what to do about it.
const LEVELS := ["WARNING", "CAUTION", "ADVISORY"]


## Lines of the list: what, how it stands, and whether that is as it should be.
static func lines(see: Picture) -> Array:
	var jet: Systems = see.systems
	if see.panel.clearance_ft < 30:
		return [["GEN", "OFF" if jet.lit("GEN") else "ON", not jet.lit("GEN")], ["HYDR 1", "%d" % jet.hydraulic[0], not jet.lit("HYDR 1")],
			["HYDR 2", "%d" % jet.hydraulic[1], not jet.lit("HYDR 2")], ["RADAR", "ON" if see.nav.radar else "STBY", see.nav.radar],
			["WEAPONS", "LIVE" if see.nav.armed else "SAFE", not see.nav.armed], ["AIR BRAKE", "OUT" if jet.brake else "IN", not jet.brake],
			["PARK BRAKE", "SET" if jet.parked else "OFF", not jet.parked], ["CANOPY", "LOCKED", true], ["SEAT", "ARMED", true]]
	return [["GEAR", "DOWN" if jet.wheels >= 1 else ("UP" if jet.wheels <= 0 else "MOVES"), jet.wheels >= 1],
		["SPEED", "%d KT" % see.panel.speed_kt, see.panel.speed_kt < 180], ["ALPHA", "%.1f" % jet.alpha, jet.indexer() == 0],
		["WEAPONS", "LIVE" if see.nav.armed else "SAFE", not see.nav.armed], ["FUEL", "%d%%" % jet.percent(), not jet.lit("FUEL LOW")],
		["HYDR 1", "%d" % jet.hydraulic[0], not jet.lit("HYDR 1")], ["HYDR 2", "%d" % jet.hydraulic[1], not jet.lit("HYDR 2")], ["SEAT", "ARMED", true]]


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	_title(on, pen, "TAKE-OFF" if see.panel.clearance_ft < 30 else "LANDING")
	var y := 122.0
	for line in lines(see):
		var ink := LIME if line[2] else CAPTION
		var box := Rect2(42, y - 19, 20, 20)
		pen.box(box)
		if line[2]:
			pen.path([box.position + Vector2(3, 10), box.position + Vector2(9, 17), box.position + Vector2(20, -3)])
		pen.text(Vector2(80, y), line[0], 19)
		pen.text(Vector2(470, y), line[1], 19, 1)
		pen.flush(on, ink, 1, 3)
		y += 46
	pen.text(Vector2(42, 640), clock(see), 15)
	pen.flush(on, WHITE, 1, 2.7)


static func trouble(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	_title(on, pen, "EMERGENCY")
	var found := jet.messages()
	if found.is_empty():
		pen.text(Vector2(256, 200), "NO FAILURES", 22, .5)
		pen.flush(on, LIME, 1, 3)
	for i in mini(found.size(), 8):
		var y := 122 + i * 58.0
		var level: int = found[i][1]
		Marks.caption(on, Vector2(42, y), found[i][0], 18, ALARM if level == 0 else (CAPTION if level == 1 else SUN), 200)
		pen.text(Vector2(470, y), LEVELS[level], 14, 1)
		pen.text(Vector2(56, y + 27), "- " + found[i][2], 15)
		pen.flush(on, WHITE, 1, 2.7)
	pen.text(Vector2(42, 640), "AIRFRAME %d%%" % roundi(jet.condition * 100), 16)
	pen.flush(on, WHITE if jet.condition >= 1 else CAPTION, 1, 2.8)


static func _title(on: Control, pen: Stroke, words: String) -> void:
	pen.text(Vector2(256, 52), words, 24, .5)
	pen.line(Vector2(34, 72), Vector2(478, 72))
	pen.flush(on, WHITE, 1, 3.2)
