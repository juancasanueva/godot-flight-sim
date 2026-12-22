extends SceneTree
## Engine, fuel and warning state behind the F-16 gauges, without a cockpit or a city.
const Systems := preload("res://flight/cockpit/viper_systems.gd")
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
	plane.throttle = .8
	var military := settle(plane)
	plane.throttle = 1
	var burner := settle(plane)
	check(idle.rpm > 60 and idle.rpm < military.rpm and military.rpm <= burner.rpm and burner.rpm <= 105, "RPM follows the throttle")
	check(idle.ftit < military.ftit and military.ftit < burner.ftit, "Turbine heats up")
	check(military.nozzle < 20 and idle.nozzle > 40 and burner.nozzle > 80, "Nozzle closes at military power and opens at idle and in afterburner")
	check(burner.flow > 3 * military.flow and military.flow > 3 * idle.flow, "Afterburner drinks fuel")
	check(idle.fuel > burner.fuel and burner.fuel < Systems.FULL, "Fuel burns with the flow")
	check(burner.oil > idle.oil and not burner.caution(12), "Healthy engine without cautions")

	# A long time outside the cockpit is one big step, and the tank never runs dry.
	burner.step(plane, null, 5000, 1.0 / 60, 1.0)
	check(is_equal_approx(burner.fuel, Systems.RESERVE) and burner.lit("FUEL LOW"), "Fuel counts the time outside and stops at the reserve")
	burner.step(plane, null, 1, 1.0 / 60, 1.0)
	check(burner.fuel > Systems.FULL - 100, "A new sortie refuels")

	# Parked with the engine off, then spooling up.
	plane.throttle = 0
	check(settle(plane, 5, null, 0).rpm < 1, "Dead engine reads zero")
	var half := settle(plane, 9, null, .5).rpm
	check(half > 20 and half < idle.rpm, "Starter spools the gauges")

	# Load and angle of attack.
	check(is_equal_approx(snappedf(idle.load, .01), 1), "One g in level flight")
	plane.roll = PI / 3
	check(absf(settle(plane, 3).load - 2) < .1, "Two g in a 60 degree turn")
	plane.roll = 0
	plane.speed = 90
	var slow := settle(plane, 3)
	plane.speed = 300
	var fast := settle(plane, 3)
	check(slow.alpha > 11 and slow.alpha < 16 and fast.alpha < 3, "Slow flight needs angle of attack: %s %s" % [slow.alpha, fast.alpha])
	check(slow.indexer() == 0 and fast.indexer() < 0, "Indexer: on speed, fast")
	plane.speed = 72
	check(settle(plane, 3).indexer() > 0, "Indexer: slow")
	plane.speed = 0
	check(absf(settle(plane, 3).alpha) < .1, "No angle of attack while parked")
	check(fast.mach > .8 and fast.mach < 1.05, "Mach number")

	# Battle damage reaches the gauges and the lamps.
	plane.speed = 200
	plane.throttle = .6
	var hull := Hull.new()
	hull.hit(30, 1)
	var scratched := settle(plane, 3, hull)
	check(scratched.lit("FAULT") and not scratched.lit("ENG FIRE"), "A hit lights the fault lamp only")
	check(scratched.caution(3), "New fault raises the master caution")
	hull.hit(45, 2)
	var hurt := settle(plane, 4, hull)
	check(hurt.lit("ENG FIRE") and hurt.lit("ENGINE") and hurt.lit("FLCS") and hurt.lit("HYD OIL"), "Engine fire lamps")
	check(hurt.oil < scratched.oil * .75 and hurt.ftit > scratched.ftit + 100, "Fire heats the turbine, oil pressure drops")
	check(hurt.condition < .3, "Hull state")

	# The caution goes out by itself; a new fault lights it again.
	var steady := Hull.new()
	steady.hit(20, .1)
	var jet := Systems.new()
	for i in 400:
		jet.step(plane, steady, .2 + i * .05, .05, 1.0)
	check(jet.lit("FAULT") and not jet.caution(20.2), "Old faults do not hold the master caution")
	jet.warn(true, false)
	jet.step(plane, steady, 20.3, .05, 1.0)
	check(jet.lit("LOW") and jet.caution(20.3), "Terrain raises it again")
	print("Viper systems: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
