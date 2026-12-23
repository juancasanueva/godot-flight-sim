extends "res://flight/cockpit/hornet_systems.gd"
## Two TF30 turbofans, the swinging wings and the fuel behind the F-14A gauges.
## Indications only. The left engine drives the flight circuit, the right one the combined one.
const INTERNAL := 16200.0 # Pounds.
const WINGS := 4000.0 # Of them in the wings, which run dry first.
const FEED := 1700.0 # In the tank beside each engine.
const SHORT := 1000.0 # Left on one side when its fuel light comes on.
const UNITS := 6.9 # The angle of attack gauge reads this much above the angle.
const SWEPT := Vector2(20, 68) # Degrees, wings forward and wings back.
const FLAPS := 35.0 # Degrees when down.

var sweep := SWEPT.x # Degrees.
var program := SWEPT.x # Where the air data computer wants the wings.


func _init() -> void:
	super()
	turbine = {"core": [70, 98, 1], "fan": [34, 94, 3], "egt": [480, 1130, 30], "supply": [1100, 8200, 25000],
		"nozzle": [92, 6, 88], "oil": [32, 46]}
	full = INTERNAL
	fuel = full
	bingo = 4000.0


## The wings of the model follow the speed in the same way; see trim.gd.
func step(plane: RefCounted, hull: RefCounted, now: float, dt: float, spool := 1.0) -> void:
	super(plane, hull, now, dt, spool)
	program = lerpf(SWEPT.x, SWEPT.y, smoothstep(170, 310, plane.speed))
	sweep = program


func units() -> float:
	return clampf(alpha + UNITS, 0, 30) if alpha != 0 else 0.0


## Fuel flow of an engine without its afterburner, as the gauge has it.
func dry(i: int) -> float:
	return minf(supply[i], turbine.supply[1])


## Pounds in the fuselage: aft and left, then forward and right.
func body() -> Array:
	var held := fuel - clampf(fuel - (INTERNAL - WINGS), 0, WINGS)
	return [held * .49, held * .51]


func feed() -> Array:
	return body().map(func(side: float) -> float: return minf(side, FEED))


## The indexer only works with the wheels down.
func indexer() -> int:
	return super() if wheels >= 1 else 9


func _states() -> Dictionary:
	var states := {
		"L FIRE": false, "R FIRE": burning, "L STALL": false, "R STALL": burning and condition <= .45,
		"BLEED DUCT": burning, "R OIL HOT": burning, "R ENG SEC": burning and condition <= .3,
		"INTER TRIM": condition < 1, "PITCH STAB 1": condition <= .6, "ROLL STAB 1": condition <= .6,
		"PITCH STAB 2": condition <= .45, "SPOILERS": condition <= .45, "HZ TAIL AUTH": condition <= .45,
		"YAW STAB OUT": condition <= .3, "RUDDER AUTH": condition <= .3, "CADC": condition <= .3,
		"BINGO": fuel < bingo, "ALT LOW": _low, "SINK": _sink, "HYD PRESS": false, "OIL PRESS": false}
	var sides := body()
	for i in 2:
		var side: String = "LR"[i]
		states[side + " GEN"] = core[i] < GENERATOR
		states[side + " FUEL PRESS"] = core[i] < GENERATOR
		states[side + " FUEL LOW"] = sides[i] < SHORT
		states["OIL PRESS"] = states["OIL PRESS"] or pressure[i] < 25
		states["HYD PRESS"] = states["HYD PRESS"] or hydraulic[i] < 2000
	return states
