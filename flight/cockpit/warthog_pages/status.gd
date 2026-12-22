extends "res://flight/cockpit/viper_pages/look.gd"
## STAT: both engines on either side of the airframe, the two fuel systems and the faults.
const Systems := preload("res://flight/cockpit/warthog_systems.gd")
const MIDDLE := Vector2(256, 196)
const LENGTH := 292.0
## Right half of the outline from above, in lengths of the jet.
const SKIN := [Vector2(0, -.5), Vector2(.03, -.46), Vector2(.042, -.34), Vector2(.045, -.1), Vector2(.47, -.075),
	Vector2(.5, -.05), Vector2(.49, .02), Vector2(.05, .055), Vector2(.036, .34), Vector2(.17, .35),
	Vector2(.18, .37), Vector2(.17, .44), Vector2(.03, .44), Vector2(0, .5)]
const POD := Rect2(.058, .1, .062, .19) # One engine.
## Faults that say nothing new, or that the pilot sees outside.
const QUIET := ["LOW", "ENG FIRE", "HYD OIL", "GCAS"]


static func draw(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	for i in 2:
		var x := 62.0 if i == 0 else 450.0
		dial(on, pen, Vector2(x, 92), 46, "CORE", str(roundi(jet.core[i])), jet.core[i] / 110, .93)
		dial(on, pen, Vector2(x, 206), 46, "ITT", str(roundi(jet.itt[i])), jet.itt[i] / 1000, .865)
		_tank(on, pen, jet, i)
	_airframe(on, pen, see, jet)
	pen.text(Vector2(256, 34), "%d%%" % roundi(jet.condition * 100), 24, .5)
	pen.flush(on, GREEN if jet.condition > .7 else (AMBER if jet.condition > .4 else RED), 1, 3.4)
	var y := 384.0
	if jet.apu > 5:
		pen.text(Vector2(256, y), "APU %d%%" % roundi(jet.apu), 22, .5)
		pen.flush(on, CYAN, 1, 3)
		y += 30
	if jet.burning and fposmod(see.now, .6) < .4:
		tab(on, Vector2(256, y - 8), "R ENG FIRE", 22, RED)
	if jet.burning:
		y += 34
	var lines := jet.faults.keys().filter(func(title: String) -> bool: return title not in QUIET and not title.begins_with("FIRE"))
	for title: String in lines.slice(0, 3 if y < 390 else 2):
		pen.text(Vector2(256, y), title, 19, .5)
		y += 28
	pen.flush(on, AMBER, 1, 2.8)
	if lines.is_empty() and jet.apu <= 5:
		pen.text(Vector2(256, 394), "SYSTEMS OK", 22, .5)
		pen.flush(on, GREEN, 1, 3)


static func _tank(on: Control, pen: Stroke, jet: Systems, side: int) -> void:
	var rail := Rect2(24 if side == 0 else SIZE - 100, 300, 76, 96)
	var share: float = jet.tanks[side] / (jet.full * .5)
	var color := AMBER if jet.lit("LR"[side] + "-MAIN FUEL LOW") else CYAN
	on.draw_rect(Rect2(rail.position + Vector2(0, rail.size.y * (1 - share)), Vector2(rail.size.x, rail.size.y * share)), Color(color, .35))
	pen.box(rail)
	pen.text(rail.get_center() + Vector2(0, -6), "LR"[side], 22, .5)
	pen.text(rail.get_center() + Vector2(0, 30), str(roundi(jet.tanks[side] / 10) * 10), 21, .5)
	pen.flush(on, color, 1, 3)
	pen.text(Vector2(rail.get_center().x, 424), "%d PPH" % (roundi(jet.supply[side] / 50) * 50), 15, .5)
	pen.flush(on, GREEN, 1, 2.4)


static func _airframe(on: Control, pen: Stroke, see: Picture, jet: Systems) -> void:
	var color := GREEN if jet.condition > .7 else (AMBER if jet.condition > .4 else RED)
	var skin := PackedVector2Array()
	for point in SKIN:
		skin.append(MIDDLE + point * LENGTH * Vector2(.62, 1))
	for i in range(SKIN.size() - 2, 0, -1):
		skin.append(MIDDLE + SKIN[i] * Vector2(-.62, 1) * LENGTH)
	on.draw_colored_polygon(skin, Color(color, .16))
	pen.path(skin, true)
	for i in 2:
		var pod := Rect2(MIDDLE + Vector2(POD.position.x if i else -POD.end.x, POD.position.y) * LENGTH, POD.size * LENGTH)
		var fire := jet.burning and i == 1
		if not fire or fposmod(see.now, .4) < .27:
			on.draw_rect(pod, Color(RED if fire else AMBER, .2 + .6 * clampf((jet.itt[i] - 300) / 600, 0, 1)))
		pen.box(pod)
	pen.flush(on, color, 1, 2.8)
