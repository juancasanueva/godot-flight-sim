extends SceneTree
## Both engines, the auxiliary power unit, fuel and caution lights behind the A-10 gauges.
const Systems := preload("res://flight/cockpit/warthog_systems.gd")
const Motion := preload("res://flight/motion.gd")
const Hull := preload("res://flight/dogfight/hull.gd")
var failed := false

func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)

func settle(plane, seconds := 12.0, hull = null, spool := 1.0) -> Systems:
	var jet := Systems.new()
	for i in roundi(seconds * 20):
		jet.step(plane, hull, i * .05, .05, spool)
	return jet

func _initialize() -> void:
	var plane := Motion.new()
	plane.spawn(Vector3(0, 1500, 0), 0)
	plane.throttle = 0
	var idle := settle(plane)
	plane.throttle = 1
	var full := settle(plane)
	for side in 2:
		check(idle.core[side] > 55 and idle.core[side] < full.core[side] and full.core[side] < 102, "Core speed follows the throttle")
		check(idle.fan[side] < 40 and full.fan[side] > 75 and full.fan[side] < 90, "Fan speed follows the throttle")
		check(idle.itt[side] > 275 and idle.itt[side] < full.itt[side] and full.itt[side] < 865, "Turbine stays inside the green arc")
		check(full.supply[side] > 4 * idle.supply[side] and full.supply[side] < 5000, "Fuel flow of a turbofan without afterburner")
		check(idle.pressure[side] > 55 and full.pressure[side] < 95, "Oil pressure in the green arc")
		check(idle.hydraulic[side] > 2800 and idle.hydraulic[side] < 3350, "Hydraulic pressure in the green arc")
	check(absf(full.core[0] - full.core[1]) > .05, "Two engines are never exactly equal")
	check(full.apu < 1 and idle.faults.is_empty() and not full.caution(12), "Healthy flight without lights")
	check(is_equal_approx(full.tanks[0] + full.tanks[1], full.fuel) and full.fuel < Systems.CAPACITY, "Both fuel systems feed the total")
	check(full.fuel > Systems.CAPACITY - 60, "A minute of flight barely dents the tanks: %s" % full.fuel)

	# The start: APU first, then the left engine, then the right one.
	plane.throttle = 0
	var dark := settle(plane, 5, null, 0)
	check(dark.core[0] < 1 and dark.core[1] < 1 and dark.apu < 1, "Everything off reads zero")
	check(dark.lit("L-GEN") and dark.lit("R-HYD PRESS") and dark.lit("L-ENG OIL PRESS"), "Dead engines light the caution panel")
	var first := settle(plane, 9, null, .5)
	check(first.apu > 95 and first.apu < 105 and first.lit("ENG START CYCLE"), "The APU turns during the start")
	check(first.core[0] > 50 and first.core[1] < 5, "Left engine first: %s" % [first.core])
	check(not first.lit("L-GEN") and first.lit("R-GEN"), "Generators come on one after the other")
	check(not idle.lit("L-GEN") and not idle.lit("R-GEN") and not idle.lit("ENG START CYCLE"), "Lights out after the start")

	# Damage: the right engine burns, the left one brings the pilot home.
	plane.speed = 150
	plane.throttle = .6
	var hull := Hull.new()
	hull.hit(30, 1)
	check(settle(plane, 3, hull).lit("CADC"), "A hit leaves a light on")
	hull.hit(45, 2)
	var hurt := settle(plane, 4, hull)
	check(hurt.lit("FIRE R") and hurt.lit("R-ENG HOT") and not hurt.lit("FIRE L") and not hurt.lit("L-ENG HOT"), "Only the right engine burns")
	check(hurt.lit("ENG FIRE") and hurt.lit("PITCH SAS") and hurt.caution(4), "Fire raises the master caution")
	check(hurt.itt[1] > 865 and hurt.itt[0] < 865, "The hot turbine shows on its own gauge")
	check(hurt.pressure[1] < hurt.pressure[0] * .75, "And it loses oil pressure")
	var jet := settle(plane, 3)
	jet.warn(false, true)
	jet.step(plane, null, 3.1, .05, 1.0)
	check(jet.lit("GCAS") and jet.caution(3.1), "Sinking toward the ground")
	print("Warthog systems: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
