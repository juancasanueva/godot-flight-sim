extends SceneTree
## Both engines, the fuel, the hydraulics and the caution lights behind the F-15E displays.
const Systems := preload("res://flight/cockpit/strike_systems.gd")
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
		check(absf(idle.core[side] - 72) < 1.5 and absf(dry.core[side] - 97) < 1.5 and wet.core[side] <= 98, "Speed of idle, full dry power and afterburner")
		check(absf(idle.egt[side] - 480) < 15 and dry.egt[side] > 880 and wet.egt[side] <= 1070, "Turbine inside its limits")
		check(absf(idle.supply[side] - 1800) < 60 and dry.supply[side] > 9000 and wet.supply[side] > 25000, "Fuel flow")
		check(idle.nozzles[side] > 60 and dry.nozzles[side] < 30 and wet.nozzles[side] > 70, "The nozzle closes for dry power and opens for the afterburner")
		check(absf(idle.pressure[side] - 30) < 3 and dry.pressure[side] > 50 and wet.pressure[side] <= 80, "Oil pressure inside its limits")
		check(absf(idle.hydraulic[side] - 3000) < 100, "Flight control circuits")
	check(absf(idle.utility - 3000) < 100, "Utility circuit")
	check(dry.apu < 1 and idle.faults.is_empty() and not wet.caution(12) and wet.advisories().is_empty(), "Healthy flight without lights: %s" % idle.faults)

	# Fuel: the conformal tanks go first, the feed tanks last.
	check(wet.full > 22000, "Internal and conformal tanks")
	for pounds in [22200.0, 15000.0, 9000.0, 2000.0]:
		wet.fuel = pounds
		check(absf(wet.internal() + wet.conformal() - pounds) < 1, "The parts hold the total at %d" % pounds)
		check(wet.conformal() == 0 or wet.internal() == Systems.INTERNAL, "Conformal tanks empty first")
		var feed := wet.feed()
		check(feed[0] + feed[1] <= wet.internal() + 1 and feed[0] > 0 and feed[1] > 0, "Feed tanks run dry last: %s" % [feed])
	var low := settle(plane, 1)
	low.fuel = 1500
	low.step(plane, null, 1.1, .05)
	check(low.lit("FUEL LOW") and low.caution(1.1), "Low fuel")

	# The start: the jet fuel starter turns the right engine first, then the left one.
	plane.throttle = 0
	var dark := settle(plane, 5, null, 0)
	check(dark.core[0] < 1 and dark.core[1] < 1 and dark.apu < 1 and dark.utility < 1, "Everything off reads zero")
	check(dark.lit("L GEN") and dark.lit("R GEN") and dark.lit("HYD") and dark.lit("EMER BST ON"), "Dead engines light the caution panel")
	var first := settle(plane, 9, null, .5)
	check(first.apu > 95 and first.core[1] > 60 and first.core[0] < 5, "Right engine first: %s" % [first.core])
	check(first.lit("L GEN") and not first.lit("R GEN") and not first.lit("EMER BST ON"), "Generators come on one after the other")

	# Damage: the right engine burns, the left one brings the crew home.
	plane.speed = 150
	plane.throttle = .6
	var hull := Hull.new()
	hull.hit(30, 1)
	check(settle(plane, 3, hull).lit("AV BIT"), "A hit leaves a light on")
	hull.hit(45, 2)
	var hurt := settle(plane, 4, hull)
	check(hurt.lit("FIRE R") and hurt.lit("ENGINE") and hurt.lit("FLT CONTR") and not hurt.lit("FIRE L"), "Only the right engine burns")
	check(hurt.pressure[1] < hurt.pressure[0] * .7 and hurt.egt[1] > hurt.egt[0] + 100, "The sick engine runs hot and loses oil pressure")
	check("R OIL PRESS" in hurt.advisories() and "CAS YAW" in hurt.advisories() and not "L OIL PRESS" in hurt.advisories(),
		"The display names what failed: %s" % [hurt.advisories()])

	# The approach is flown at 20 to 22 units, which read ten above the angle.
	plane.throttle = .3
	plane.speed = 77
	var slow := settle(plane, 3)
	check(slow.units() > 20 and slow.units() < 22 and slow.indexer() == 0, "On speed at 21 units: %s" % slow.units())
	print("Strike systems: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
