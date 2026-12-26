extends "res://flight/cockpit/lightning_pages/signs.gd"
## ICAWS: what is wrong, the most urgent first. CKLST: the list for the take-off or the landing, whose
## lines tick themselves.
const LEVELS := ["WARNING", "CAUTION", "ADVISORY"]
const TONES := [RED, YELLOW, LIME]


static func alerts(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var jet: Systems = see.systems
	var found := jet.messages()
	var y := 92.0
	for i in mini(found.size(), int((room.y - 150) / 46)):
		var level: int = found[i][1]
		if level < 2:
			block(on, pen, Rect2(40, y, 250, 36), found[i][0], TONES[level], NIGHT, 19, 0)
		else:
			pen.text(Vector2(48, y + 27), found[i][0], 19)
		pen.text(Vector2(room.x - 34, y + 25), LEVELS[level], 14, 1)
		pen.flush(on, TONES[level], 1, 2.8)
		y += 46
	if found.is_empty():
		pen.text(Vector2(room.x * .5, room.y * .42), "NO ALERTS", 24, .5)
		pen.flush(on, LIME, 1, 3.1)
	pen.text(Vector2(40, room.y - 28), "AIRFRAME %d%%" % roundi(jet.condition * 100), 16)
	pen.flush(on, LIME if jet.condition >= 1 else YELLOW, 1, 2.8)
	title(on, pen, see, "ICAWS")


## Rows of alerts, as many as fit; true when there was one.
static func rows(on: Control, pen: Stroke, see: Picture, area: Rect2, lines: int, height: float) -> bool:
	var found: Array = (see.systems as Systems).messages()
	for i in mini(found.size(), lines):
		var level: int = found[i][1]
		if level == Systems.WARNING and not flash(see):
			continue
		var tall := area.size.y / lines
		block(on, pen, Rect2(area.position + Vector2(0, i * tall), Vector2(area.size.x, tall - 2)), found[i][0], TONES[level] if level < 2 else NIGHT, NIGHT if level < 2 else LIME, height, 0)
	return not found.is_empty()


static func glance(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	if not rows(on, pen, see, Rect2(room.x * .5 - 100, 12, 200, room.y - 54), 5, 15):
		pen.text(Vector2(room.x * .5, room.y * .45), "NO ALERTS", 17, .5)
		pen.flush(on, LIME, 1, 2.8)


# --- CKLST ------------------------------------------------------------------------------------

## At a glance: how many steps are done, and the next one.
static func progress(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	var steps := lines(see)
	var left := steps.filter(func(line: Array) -> bool: return not line[2])
	pen.text(Vector2(room.x * .5, 58), "%d / %d" % [steps.size() - left.size(), steps.size()], 26, .5)
	pen.flush(on, YELLOW if left else LIME, 1, 3)
	pen.text(Vector2(room.x * .5, 104), left[0][0] if left else "COMPLETE", 16, .5)
	pen.flush(on, YELLOW if left else LIME, 1, 2.8)

## Lines of the list: what, how it stands, and whether that is as it should be.
static func lines(see: Picture) -> Array:
	var jet: Systems = see.systems
	var ship: bool = not String(see.panel.deck_status).is_empty()
	if see.panel.clearance_ft < 30:
		return [["GENERATOR", "OFF" if jet.lit("GEN") else "ON", not jet.lit("GEN")], ["HYD A", str(roundi(jet.hydraulic[0])), not jet.lit("HYD A")],
			["HYD B", str(roundi(jet.hydraulic[1])), not jet.lit("HYD B")], ["FCS", "PASS" if jet.condition >= 1 else "DEGD", jet.condition >= 1],
			["SENSORS", "ON" if see.nav.radar else "STBY", see.nav.radar], ["MASTER ARM", "ARM" if see.nav.armed else "OFF", not see.nav.armed],
			["PARKING BRAKE", "SET" if jet.held else "OFF", not jet.held], ["CANOPY", "LOCKED", true], ["SEAT", "ARMED", true]]
	return [["GEAR", "DOWN" if jet.wheels >= 1 else ("UP" if jet.wheels <= 0 else "MOVING"), jet.wheels >= 1], ["SPEED", str(see.panel.speed_kt), see.panel.speed_kt < 180],
		["AOA", "%.1f" % jet.alpha, jet.indexer() == 0], ["HOOK", "DOWN" if jet.hook else "UP", jet.hook == ship], ["MASTER ARM", "ARM" if see.nav.armed else "OFF", not see.nav.armed],
		["FUEL", Systems.thousands(jet.fuel), not jet.lit("FUEL LOW")], ["HYD A", str(roundi(jet.hydraulic[0])), not jet.lit("HYD A")],
		["HYD B", str(roundi(jet.hydraulic[1])), not jet.lit("HYD B")], ["SEAT", "ARMED", true]]


static func checks(on: Control, pen: Stroke, see: Picture, room: Vector2) -> void:
	pen.text(Vector2(room.x * .5, 40), "TAKEOFF" if see.panel.clearance_ft < 30 else "LANDING", 20, .5)
	pen.flush(on, PALE, 1, 3)
	var y := 104.0
	for line in lines(see):
		var box := Rect2(40, y - 19, 20, 20)
		pen.box(box)
		if line[2]:
			pen.path([box.position + Vector2(3, 10), box.position + Vector2(9, 17), box.position + Vector2(20, -3)])
		pen.text(Vector2(80, y), line[0], 18)
		pen.text(Vector2(room.x - 40, y), line[1], 18, 1)
		pen.flush(on, LIME if line[2] else YELLOW, 1, 2.9)
		y += minf(52, (room.y - 130) / 9)
	title(on, pen, see, "CKLST")
