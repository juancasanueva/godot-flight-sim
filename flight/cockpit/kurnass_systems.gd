extends "res://flight/cockpit/hornet_systems.gd"
## Two J79 turbojets, the fuel and the slats behind the F-4E gauges. Indications only.
const INTERNAL := 12050.0 # Pounds,
const FUSELAGE := 8200.0 # of them in the fuselage, which the sector of the gauge shows.
const SHORT := 1650.0 # Left when the fuel light comes on.
const UNITS := 8.2 # The angle of attack gauge reads this much above the angle.
const FLAPS := 30.0 # Degrees when down.
const SLATS := 10.0 # Degrees of angle of attack that bring the slats out.

var brake := false # Speed brake out.
var slats := 0.0 # 0 in, 1 out.


func _init() -> void:
	super()
	turbine = {"core": [65, 99.5, .5], "fan": [65, 99.5, .5], "egt": [390, 635, 25], "supply": [1050, 9400, 1600],
		"nozzle": [88, 18, 62], "oil": [22, 48]} # The gauges leave the fuel of the afterburner out.
	full = INTERNAL
	fuel = full
	bingo = 3000.0
	lift = 2.9
	on_speed = Vector2(10.4, 11.7)


func step(plane: RefCounted, hull: RefCounted, now: float, dt: float, spool := 1.0) -> void:
	super(plane, hull, now, dt, spool)
	var out := flaps > 1 or alpha > SLATS
	slats = move_toward(slats, float(out), dt * .7) if dt > 0 else float(out)


## What the angle of attack gauge shows.
func units() -> float:
	return clampf(alpha + UNITS, 0, 30) if alpha != 0 else 0.0


## Pounds that are left in the fuselage: the wings empty first.
func body() -> float:
	return minf(fuel, FUSELAGE)


## Pounds per square inch of the utility system and of the two that move the controls.
func circuits() -> Array:
	return [minf(hydraulic[0], hydraulic[1]), maxf(hydraulic[0], hydraulic[1])]


## The indexer only works with the wheels down.
func indexer() -> int:
	return super() if wheels >= 1 else 9


func _states() -> Dictionary:
	var states := {
		"L FIRE": false, "R FIRE": burning, "L OVERHT": false, "R OVERHT": burning or condition <= .45,
		"FUEL LEVEL LOW": fuel < SHORT, "PITCH AUG OFF": condition <= .6, "STATIC CORR OFF": condition <= .3,
		"DUCT TEMP HIGH": burning, "AUTOPILOT PITCH TRIM": condition < 1, "INERTIAL NAV SYS OUT": condition <= .45,
		"FIRE SYS": condition <= .3, "ALT LOW": _low, "SINK": _sink, "CHECK HYD GAUGES": false, "DC BUS": true}
	for i in 2:
		states[["L", "R"][i] + " GEN"] = core[i] < GENERATOR
		states["DC BUS"] = states["DC BUS"] and core[i] < GENERATOR
		states["CHECK HYD GAUGES"] = states["CHECK HYD GAUGES"] or hydraulic[i] < 1500
	return states
