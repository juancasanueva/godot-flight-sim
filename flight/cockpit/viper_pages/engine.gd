extends "res://flight/cockpit/viper_pages/look.gd"
## ENG: engine dials, fuel and the state of the airframe.
const Jet := preload("res://flight/gunnery/combat_hud.gd")
const Systems := preload("res://flight/cockpit/viper_systems.gd")
const MIDDLE := Vector2(396, 176)
const LENGTH := 236.0


static func draw(on: Control, pen: Stroke, see: Picture) -> void:
	var jet := see.systems
	dial(on, pen, Vector2(84, 104), 58, "RPM", str(roundi(jet.rpm)), jet.rpm / 110, .955)
	dial(on, pen, Vector2(222, 104), 58, "FTIT", str(roundi(jet.ftit)), jet.ftit / 1200, .80)
	dial(on, pen, Vector2(84, 246), 58, "NOZ", str(roundi(jet.nozzle)), jet.nozzle / 100, 1)
	dial(on, pen, Vector2(222, 246), 58, "OIL", str(roundi(jet.oil)), jet.oil / 80, 1)
	_tank(on, pen, jet)
	_airframe(on, pen, see)
	var lines := jet.faults.keys().filter(func(name: String) -> bool: return name not in ["LOW", "SINK", "FAULT"])
	if lines.is_empty():
		pen.text(Vector2(396, 420), "SYSTEMS OK" if jet.condition == 1 else "DAMAGED", 21, .5)
		pen.flush(on, GREEN if jet.condition == 1 else AMBER, 1, 3)
		return
	var y := 350.0
	for name: String in lines.slice(0, 4):
		if name == "ENG FIRE" and fposmod(see.now, .6) < .4:
			tab(on, Vector2(396, y - 10), "ENGINE FIRE", 21, RED)
		elif name != "ENG FIRE":
			pen.text(Vector2(396, y), name, 21, .5)
			pen.flush(on, AMBER, 1, 3)
		y += 35


static func _tank(on: Control, pen: Stroke, jet: Systems) -> void:
	var rail := Rect2(28, 376, 250, 26)
	var color := AMBER if jet.lit("FUEL LOW") else CYAN
	on.draw_rect(Rect2(rail.position, Vector2(rail.size.x * jet.fuel / jet.full, rail.size.y)), Color(color, .8))
	pen.box(rail)
	pen.text(Vector2(28, 364), "FUEL", 21)
	pen.text(Vector2(278, 364), "%d" % (roundi(jet.fuel / 10) * 10), 26, 1)
	pen.flush(on, color, 1, 3)
	pen.text(Vector2(28, 436), "FLOW", 18)
	pen.text(Vector2(278, 436), "%d PPH" % (roundi(jet.flow / 100) * 100), 20, 1)
	pen.flush(on, GREEN, 1, 2.6)


static func _airframe(on: Control, pen: Stroke, see: Picture) -> void:
	var left := see.systems.condition
	var color := GREEN if left > .7 else (AMBER if left > .4 else RED)
	var skin := PackedVector2Array()
	for point in Jet.JET:
		skin.append(MIDDLE + point * LENGTH)
	for i in range(Jet.JET.size() - 1, 0, -1):
		skin.append(MIDDLE + Jet.JET[i] * Vector2(-1, 1) * LENGTH)
	on.draw_colored_polygon(skin, Color(color, .2))
	# The engine glows with its temperature, and flashes when it burns.
	var heat := clampf((see.systems.ftit - 400) / 550, 0, 1)
	var glow := RED if see.systems.burning else AMBER
	if not see.systems.burning or fposmod(see.now, .4) < .27:
		on.draw_circle(MIDDLE + Vector2(0, .37) * LENGTH, 13, Color(glow, .25 + .6 * heat), true, -1, true)
	if see.throttle > Systems.MILITARY:
		on.draw_colored_polygon([MIDDLE + Vector2(-.04, .47) * LENGTH, MIDDLE + Vector2(.04, .47) * LENGTH,
			MIDDLE + Vector2(0, .56 + .03 * sin(see.now * 31)) * LENGTH], Color(AMBER, .9))
	pen.path(skin, true)
	pen.flush(on, color, 1, 3)
	pen.text(Vector2(484, 46), "%d%%" % roundi(left * 100), 26, 1)
	pen.flush(on, color, 1, 3.4)
