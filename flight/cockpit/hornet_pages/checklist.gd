extends "res://flight/cockpit/viper_pages/look.gd"
## CHKLST: take-off on the ground and landing in the air. A line ticks itself when it is done.
const Systems := preload("res://flight/cockpit/hornet_systems.gd")
const EMPTY := 33700.0 # Pounds of the jet with its crew and pylons.
const HEAVIEST := 44000 # Pounds for an arrested landing.


## Lines of the list: legend, state and whether it is as it should be.
static func lines(see: Picture) -> Array:
	var jet: Systems = see.systems
	var flaps := "AUTO" if jet.flaps < 5 else ("HALF" if jet.flaps < 35 else "FULL")
	if see.panel.clearance_ft < 30:
		return [
			["GEN", "ON" if not (jet.lit("L GEN") or jet.lit("R GEN")) else "OFF", not (jet.lit("L GEN") or jet.lit("R GEN"))],
			["FLAPS", flaps, flaps == "HALF"], ["T.O. TRIM", "12", true], ["HOOK", "DOWN" if jet.hook else "UP", not jet.hook],
			["MASTER ARM", "ARM" if see.nav.armed else "SAFE", not see.nav.armed],
			["PARK BRK", "SET" if jet.parked else "OFF", not jet.parked],
			["RADAR", "ON" if see.nav.radar else "STBY", see.nav.radar], ["HARNESS", "LOCK", true]]
	var ship: bool = not String(see.panel.deck_status).is_empty()
	return [
		["GEAR", "DOWN" if jet.wheels >= 1 else ("UP" if jet.wheels <= 0 else "- -"), jet.wheels >= 1],
		["FLAPS", flaps, flaps == "FULL"], ["HOOK", "DOWN" if jet.hook else "UP", jet.hook == ship],
		["ANTI SKID", "OFF" if ship else "ON", true], ["MASTER ARM", "ARM" if see.nav.armed else "SAFE", not see.nav.armed],
		["AOA", "%.1f" % jet.alpha, jet.indexer() == 0], ["ALT SET", "2992", true], ["HARNESS", "LOCK", true]]


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var grounded: bool = see.panel.clearance_ft < 30
	tab(on, Vector2(256, 32), "TAKE OFF" if grounded else "LANDING", 24, GREEN)
	var y := 90.0
	for line in lines(see):
		var color := GREEN if line[2] else AMBER
		var box := Rect2(28, y - 20, 20, 20)
		pen.box(box)
		if line[2]:
			pen.path([box.position + Vector2(3, 10), box.position + Vector2(8, 16), box.position + Vector2(20, -4)])
		pen.text(Vector2(66, y), line[0], 22)
		pen.text(Vector2(484, y), line[1], 24, 1)
		pen.flush(on, color, 1, 3)
		y += 39
	var weight: int = roundi((EMPTY + see.systems.fuel) / 100) * 100
	pen.text(Vector2(28, 416), "GROSS WT", 20)
	pen.text(Vector2(484, 416), str(weight), 24, 1)
	pen.text(Vector2(28, 448), "MAX TRAP", 20)
	pen.text(Vector2(484, 448), str(HEAVIEST), 24, 1)
	pen.flush(on, WHITE, 1, 3)
