extends SceneTree
## Both engines, their nozzles, the fuel and the caution lights behind the F/A-18F displays.
const Systems := preload("res://flight/cockpit/hornet_systems.gd")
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
	plane.throttle = Systems.MILITARY
	var dry := settle(plane)
	plane.throttle = 1
	var wet := settle(plane)
	for side in 2:
		check(idle.core[side] > 58 and idle.core[side] < 63 and dry.core[side] > 92 and wet.core[side] <= 100, "Core speed follows the throttle")
		check(idle.egt[side] > 250 and idle.egt[side] < 500 and dry.egt[side] < 930 and wet.egt[side] < 950, "Exhaust inside its limits")
		check(idle.supply[side] > 600 and idle.supply[side] < 900 and absf(dry.supply[side] - 10900) < 300 and wet.supply[side] > 35000, "Fuel flow of idle, full dry power and afterburner")
		check(idle.nozzles[side] > 74 and dry.nozzles[side] < 35 and wet.nozzles[side] > 50, "The nozzle closes for dry power and opens for the afterburner")
		check(idle.pressure[side] > 35 and dry.pressure[side] > 80 and wet.pressure[side] < 150, "Oil pressure inside its limits")
		check(idle.hydraulic[side] > 2800 and idle.hydraulic[side] < 3200, "Hydraulic pressure")
	check(absf(wet.core[0] - wet.core[1]) > .05, "Two engines are never exactly equal")
	check(dry.apu < 1 and idle.faults.is_empty() and not wet.caution(12), "Healthy flight without lights: %s" % idle.faults)

	# Fuel: the tanks always add up to the total, and the feed tanks run dry last.
	for pounds in [13760.0, 9000.0, 4100.0, 900.0]:
		wet.fuel = pounds
		var tanks := wet.tanks()
		var sum := 0.0
		for amount in tanks:
			sum += amount
			check(amount >= 0, "No tank below empty")
		check(tanks.size() == 6 and absf(sum - pounds) < 3, "Six tanks hold the total at %d: %s" % [pounds, tanks])
	check(wet.tanks()[1] > 0 and wet.tanks()[4] == 0, "Wings empty first")
	var low := settle(plane, 1)
	low.fuel = 3900
	low.step(plane, null, 1.1, .05)
	check(low.lit("BINGO") and not low.lit("FUEL LO") and low.caution(1.1), "Bingo before low fuel")

	# The start: APU first, then the right engine, then the left one.
	plane.throttle = 0
	var dark := settle(plane, 5, null, 0)
	check(dark.core[0] < 1 and dark.core[1] < 1 and dark.apu < 1 and dark.nozzles[0] < 1, "Everything off reads zero")
	check(dark.lit("L GEN") and dark.lit("R GEN") and dark.lit("L HYD") and not dark.lit("GEN TIE"), "Dead engines light the caution panel")
	var first := settle(plane, 9, null, .5)
	check(first.apu > 95 and first.core[1] > 50 and first.core[0] < 5, "Right engine first: %s" % [first.core])
	check(first.lit("L GEN") and not first.lit("R GEN") and first.lit("GEN TIE"), "Generators come on one after the other")
	check(not idle.lit("L GEN") and not idle.lit("GEN TIE"), "Lights out after the start")

	# Damage: the right engine burns, the left one brings the pilot home.
	plane.speed = 150
	plane.throttle = .6
	var hull := Hull.new()
	hull.hit(30, 1)
	check(settle(plane, 3, hull).lit("AV AIR HOT"), "A hit leaves a light on")
	hull.hit(45, 2)
	var hurt := settle(plane, 4, hull)
	check(hurt.lit("FIRE R") and hurt.lit("R BLEED") and hurt.lit("R ENG") and not hurt.lit("FIRE L") and not hurt.lit("L ENG"), "Only the right engine burns")
	check(hurt.lit("ENG FIRE") and hurt.lit("FCS") and hurt.caution(4), "Fire raises the master caution")
	check(hurt.pressure[1] < hurt.pressure[0] * .7 and hurt.egt[1] > hurt.egt[0] + 100, "The sick engine runs hot and loses oil pressure")

	# Surfaces answer the stick and the flap lever.
	var hands := settle(plane, 1)
	hands.stick = Vector2(1, 0)
	var right := hands.surfaces()
	check(right.AIL[0] > 10 and right.AIL[1] < -10 and right.STAB[0] > right.STAB[1], "Stick to the right lowers the left aileron")
	hands.stick = Vector2(0, 1)
	check(hands.surfaces().STAB[0] < -10 and is_equal_approx(hands.surfaces().AIL[0], hands.surfaces().AIL[1]), "Pulling raises both stabilators")
	hands.stick = Vector2.ZERO
	hands.flaps = 40
	check(is_equal_approx(hands.surfaces().TEF[0], 40) and hands.surfaces().AIL[0] > 20, "Full flaps droop the ailerons too")

	# The approach is flown at 8.1 degrees.
	plane.throttle = .3
	plane.speed = 90.6
	check(absf(settle(plane, 3).alpha - 8.1) < .4 and settle(plane, 3).indexer() == 0, "On speed at 8.1 degrees: %s" % settle(plane, 3).alpha)
	plane.speed = 110
	check(settle(plane, 3).indexer() < 0, "Too fast")
	plane.speed = 78
	check(settle(plane, 3).indexer() > 0, "Too slow")
	print("Hornet systems: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
