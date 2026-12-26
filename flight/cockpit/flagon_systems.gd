extends "res://flight/cockpit/fulcrum_systems.gd"
## Two R13F-300 turbojets, the fuel and the inlets behind the Su-15TM's gauges. Indications only.
## Fuel is in kilograms and pressures are in kgf/cm2.
const CONTENTS := 5550.0 # Kilograms of internal fuel.
const LEFT_LAST := 1000.0 # Left when ОСТАЛОСЬ 1000 КГ comes on.
const BAYS := {"3": .22, "2": .30, "1": .30} # They empty in this order; what is left feeds the engines.
const RUNNING := 40.0 # An engine turns by itself from this speed.
const HOTTEST := 760.0 # Degrees behind the turbine that light ПЕРЕГРЕВ.
const HEAVY := 5.0 # Load that lights ПЕРЕГРУЗКА.
const ATMOSPHERES := .0703 # kgf/cm2 in a pound per square inch.
const BRAKING := 14.0 # In the wheel brakes with the parking brake on.

var idle_stick := 0.0 # Seconds since the pilot last moved the stick.
var braked := false # The parking brake holds.
var brakes := false # Air brakes out.


func _init() -> void:
	super()
	turbine = {"core": [58, 99, 1.5], "fan": [36, 97, 2], "egt": [420, 640, 50], "supply": [420, 3750, 10200],
		"nozzle": [82, 16, 84], "oil": [40, 60]}
	full = CONTENTS
	fuel = full
	bingo = LEFT_LAST
	lift = 4.4
	on_speed = Vector2(9, 12)


func step(plane: RefCounted, hull: RefCounted, now: float, dt: float, spool := 1.0) -> void:
	super(plane, hull, now, dt, spool)
	idle_stick = 0.0 if stick.length() > .06 else idle_stick + dt


func empty(tank: String) -> bool:
	var used := 0.0
	for title: String in BAYS:
		used += BAYS[title]
		if title == tank:
			return fuel <= CONTENTS * (1 - used)
	return false


## Pressure of a hydraulic system, or of the oil of an engine.
func squeezed(psi: float) -> float:
	return psi * ATMOSPHERES


## The afterburner of an engine burns.
func reheat(throttle: float, side: int) -> bool:
	return throttle > MILITARY + .01 and core[side] > 80


func _states() -> Dictionary:
	var states := super()
	states["FUEL LOW"] = fuel < LEFT_LAST
	states["OVERLOAD"] = load > HEAVY
	states["SURGE"] = burning and condition <= .45
	states["CABIN"] = condition <= .3
	states["INVERTER"] = condition <= .45
	for i in 2:
		var side: String = " " + "LR"[i]
		for title in [" GEN", " OIL"]: # The words of the Su-35.
			states.erase("LR"[i] + title)
		states["HOT" + side] = egt[i] > HOTTEST
		states["OIL" + side] = pressure[i] < 25
		states["GEN" + side] = core[i] < GENERATOR - 8
		states["HYD %d" % (i + 1)] = hydraulic[i] < 1500
	return states
