extends "res://flight/cockpit/typhoon_pages/signs.gd"
## ACUE: what is left to do before the flight, the state of the jet, and what is wrong with it.
const LINE := 27.0
const FAULTS := 6 # Lines at the foot of the page.


## What still waits for the pilot, the first step on top.
static func pending(see: Picture) -> Array[String]:
	var jet: Systems = see.systems
	var steps: Array[String] = []
	if maxf(jet.core[0], jet.core[1]) < Systems.GENERATOR:
		steps.append("START ENGINES")
	elif minf(jet.core[0], jet.core[1]) < Systems.GENERATOR:
		steps.append("START L ENGINE")
	if not see.nav.radar:
		steps.append("RADAR STBY")
	if jet.parked:
		steps.append("PARK BRAKE")
	if see.gear and see.panel.speed_kt > 260:
		steps.append("GEAR UP")
	if see.weapon and not see.nav.armed:
		steps.append("MASS SAFE")
	if steps.is_empty():
		steps.append("CHECKS COMPLETE")
	return steps


static func show(on: Control, pen: Stroke, see: Picture) -> void:
	var jet: Systems = see.systems
	var steps := pending(see)
	var done := steps[0] == "CHECKS COMPLETE"
	for i in mini(steps.size(), 6):
		caption(on, Vector2(18, 42 + i * (LINE + 3)), steps[i], 17, LIME if done else CAPTION)
	_picture(on, pen)
	pen.line(Vector2(14, 214), Vector2(498, 214))
	pen.line(Vector2(14, 330), Vector2(498, 330))
	pen.line(Vector2(196, 214), Vector2(196, 330))
	pen.line(Vector2(306, 214), Vector2(306, 330))
	pen.flush(on, BLUE, 1, 3)
	# Flight controls, power, and where the jet thinks it is.
	var well := jet.condition > .6
	pen.text(Vector2(20, 242), "FCS", 17)
	pen.text(Vector2(20, 278), "PRE-FLT BIT", 16)
	pen.text(Vector2(20, 306), "AVAILABLE" if see.gear else "INHIBITED", 16)
	pen.text(Vector2(251, 242), "PWR UP", 17, .5)
	pen.text(Vector2(316, 242), "ALIGN 0.8NM/H", 15)
	pen.text(Vector2(316, 270), "READY IN", 15)
	pen.text(Vector2(500, 270), "0S", 15, 1)
	pen.text(Vector2(316, 298), "NORM GPS", 15)
	pen.flush(on, WHITE, 1, 2.8)
	caption(on, Vector2(70, 243), "READY" if well else "REVERT", 16, LIME if well else ALARM)
	var charged := minf(jet.core[0], jet.core[1]) >= Systems.GENERATOR
	caption(on, Vector2(212, 276), "GO" if charged else "NOGO", 16, LIME if charged else ALARM, 74)
	caption(on, Vector2(212, 308), "BIT" if charged else "WARMUP", 14, LIME if charged else CAPTION, 74)
	caption(on, Vector2(434, 299), "FOM 1", 13, LIME)
	_faults(on, pen, jet)


# The canopy in its frame, with the seat that looks at it.
static func _picture(on: Control, pen: Stroke) -> void:
	pen.box(Rect2(286, 22, 76, 66))
	pen.text(Vector2(324, 52), "PIC", 17, .5)
	pen.text(Vector2(324, 78), "FRNT", 17, .5)
	pen.box(Rect2(362, 22, 130, 66))
	pen.flush(on, WHITE, 1, 3)
	caption(on, Vector2(363, 42), "CNPY LOCK", 13, LIME, 128)
	var hinge := Vector2(390, 78)
	pen.line(hinge, hinge + Vector2(80, 0))
	pen.path([hinge, hinge + Vector2(28, -14), hinge + Vector2(60, -14), hinge + Vector2(80, 0)])
	pen.flush(on, WHITE, 1, 3)


static func _faults(on: Control, pen: Stroke, jet: Systems) -> void:
	pen.text(Vector2(20, 358), "GPWS MSD - 200", 16)
	pen.flush(on, WHITE, 1, 2.8)
	var trouble := jet.messages()
	if trouble.is_empty():
		pen.text(Vector2(20, 386), "NO FAILURES", 16)
		pen.flush(on, LIME, 1, 2.8)
		return
	for i in mini(trouble.size(), FAULTS):
		var y := 386 + i * 23
		var level: int = trouble[i][1]
		var wide := caption(on, Vector2(20, y), trouble[i][0], 14, ALARM if level == 0 else CAPTION, 136)
		pen.text(Vector2(26 + wide, y), ["-LAND AT ONCE", "-CHECK", "-HIT RECORDED"][level], 14)
	pen.flush(on, WHITE, 1, 2.6)
