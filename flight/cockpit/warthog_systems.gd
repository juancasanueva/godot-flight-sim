extends "res://flight/cockpit/viper_systems.gd"
## Two turbofans, the auxiliary power unit and two fuel and hydraulic systems behind the
## A-10 gauges. Indications only, like those of the F-16. Pairs hold left and right.
const CAPACITY := 10700.0
const HOT := 865.0 # Degrees Celsius where the green arc ends.
const GENERATOR := 50.0 # Core speed that brings a generator on line.
const TRIM := [1.0, .994] # No two engines are alike.

var core := [0.0, 0.0] # Percent.
var fan := [0.0, 0.0]
var itt := [0.0, 0.0] # Between the turbines, degrees Celsius.
var supply := [0.0, 0.0] # Pounds of fuel per hour.
var pressure := [0.0, 0.0] # Oil, PSI.
var hydraulic := [0.0, 0.0] # PSI.
var tanks := [CAPACITY * .5, CAPACITY * .5]
var apu := 0.0 # Percent.
var apu_heat := 0.0
var _starting := false


func _init() -> void:
	full = CAPACITY
	bingo = 2000.0
	fuel = CAPACITY


func _engine(throttle: float, spool: float, share: float, now: float) -> void:
	_starting = spool > 0 and spool < 1
	apu = lerpf(apu, 100.0 if _starting else 0.0, share)
	apu_heat = lerpf(apu_heat, 430.0 if _starting else 0.0, share)
	for i in 2:
		var turning := clampf(spool * 2 - i, 0, 1)
		var lit_ := smoothstep(.2, .8, turning)
		var push: float = clampf(throttle, 0, 1) * TRIM[i]
		var fire := burning and i == 1
		var rough := .8 * sin(now * 23) + .6 * sin(now * 37) if fire else 0.0
		core[i] = lerpf(core[i], (lerpf(60, 97, pow(push, .7)) + rough) * smoothstep(0, 1, turning) * TRIM[i], share)
		fan[i] = lerpf(fan[i], (lerpf(29, 83, push) + rough) * smoothstep(.1, 1, turning), share)
		itt[i] = lerpf(itt[i], (lerpf(455, 800, push) + (260 + 20 * rough if fire else 0.0)) * lit_, share)
		supply[i] = lerpf(supply[i], lerpf(620, 4150, pow(push, 1.4)) * lit_, share)
		pressure[i] = lerpf(pressure[i], lerpf(64, 84, push) * smoothstep(0, .8, turning)
			* (lerpf(.45, .7, clampf(condition * 2, 0, 1)) if fire else 1.0), share)
		hydraulic[i] = lerpf(hydraulic[i], 3080 * TRIM[i] * smoothstep(.1, .7, turning) * (.72 if fire else 1.0), share)
	rpm = maxf(core[0], core[1])
	ftit = maxf(itt[0], itt[1])
	oil = minf(pressure[0], pressure[1])
	flow = supply[0] + supply[1]


func step(plane: RefCounted, hull: RefCounted, now: float, dt: float, spool := 1.0) -> void:
	super(plane, hull, now, dt, spool)
	tanks[0] = fuel * .503
	tanks[1] = fuel - tanks[0]


func _states() -> Dictionary:
	var states := {
		"FIRE L": false, "FIRE R": burning, "FIRE APU": false, "ENG FIRE": burning,
		"ENG START CYCLE": _starting, "BLEED AIR LEAK": burning,
		"PITCH SAS": condition <= .6, "YAW SAS": condition <= .6, "LASTE": condition <= .45,
		"R-AIL TAB": condition <= .45, "ELEV DISENG": condition <= .3,
		"CADC": condition < 1, "GCAS": _sink, "LOW": _low}
	for i in 2:
		var side: String = "LR"[i]
		states[side + "-GEN"] = core[i] < GENERATOR
		states[side + "-ENG HOT"] = itt[i] > HOT
		states[side + "-ENG OIL PRESS"] = pressure[i] < 27.5
		states[side + "-HYD PRESS"] = hydraulic[i] < 900
		states[side + "-MAIN PUMP"] = core[i] < 20
		states[side + "-FUEL PRESS"] = core[i] < 12
		states[side + "-CONV"] = core[i] < GENERATOR
		states[side + "-MAIN FUEL LOW"] = tanks[i] < bingo * .5
	states["HYD OIL"] = states["R-HYD PRESS"]
	return states
