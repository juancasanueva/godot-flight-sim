extends "res://flight/cockpit/strike_systems.gd"
## Two YF119 turbofans, the auxiliary power unit, the fuel and the surfaces behind the
## displays of the YF-23. Indications only. Its two tails do the work of rudders and elevators.
const TOTAL := 24000.0 # Pounds of fuel, all of it inside.
const LAST := 2400.0
const PSI := 4000.0 / 3000.0 # Its hydraulics work at 4000 PSI.
## Tanks as shares of the fuel, in the order that they run dry.
const CELLS := {"WING L": .19, "WING R": .19, "F1": .16, "AFT L": .13, "AFT R": .13, "F2": .20}
const BALANCE := Vector2(24.5, 28.5) # Centre of gravity with full and with empty tanks, percent of the chord.
## What each fault reads as.
const WORDS := {"SINK": ["PULL UP"], "R ENG": ["R ENGINE", "R BLEED"], "VMS": ["VMS DEGD"], "BBW": ["BBW OFF", "ANTISKID"], "ECS": ["ECS HOT"],
	"L GEN": ["L GEN OUT"], "R GEN": ["R GEN OUT"], "L OIL PRESS": ["L OIL PRES"], "R OIL PRESS": ["R OIL PRES"], "L HYD": ["L HYD PRES"],
	"R HYD": ["R HYD PRES"], "FUEL LOW": ["FUEL LOW"], "BINGO": ["BINGO FUEL"], "SKIN": ["SKIN DAMAGE"]}


func _init() -> void:
	super()
	turbine = {"core": [67, 97, 1.5], "fan": [31, 95, 3], "egt": [430, 950, 130], "supply": [1650, 14800, 39000],
		"nozzle": [64, 12, 86], "oil": [36, 84]}
	full = TOTAL
	fuel = full
	bingo = 5000.0
	lift = 2.8
	on_speed = Vector2(9, 11)


## The angle itself: this jet has no gauge in units.
func units() -> float:
	return alpha


func psi(side: int) -> float:
	return hydraulic[side] * PSI


func balance() -> float:
	return lerpf(BALANCE.y, BALANCE.x, fuel / full)


## How full each tank is, from 0 to 1.
func cells() -> Dictionary:
	var held := {}
	var left := fuel
	var order := CELLS.keys()
	order.reverse()
	for title: String in order:
		var room: float = TOTAL * CELLS[title]
		held[title] = clampf(left / room, 0, 1)
		left -= minf(left, room)
	return held


## Degrees, left and right: trailing edge down is positive, and leading edge down for the flaps in front.
func surfaces() -> Dictionary:
	var front := clampf(alpha * 1.2, 0, 30)
	var pitch := -1.0 - 16 * stick.y
	return {
		"LEF": [front, front], "FLAP": [flaps + 8 * stick.x, flaps - 8 * stick.x], "AIL": [flaps * .5 + 20 * stick.x, flaps * .5 - 20 * stick.x],
		"TAIL": [pitch + 5 * stick.x, pitch - 5 * stick.x]}


func _states() -> Dictionary:
	var states := {
		"FIRE L": false, "FIRE R": burning, "AMAD FIRE": burning and condition <= .3, "R ENG": burning, "VMS": condition <= .6, "BBW": condition <= .45,
		"ECS": condition <= .3, "SKIN": condition < 1, "FUEL LOW": fuel < LAST, "BINGO": fuel < bingo and fuel >= LAST, "MINIMUM": _low, "SINK": _sink}
	for i in 2:
		var side: String = "LR"[i]
		states[side + " GEN"] = core[i] < GENERATOR
		states[side + " OIL PRESS"] = core[i] > GENERATOR and pressure[i] < pressure[1 - i] * .7
		states[side + " HYD"] = hydraulic[i] < 2000
	return states


## Notes for the foot of a display, the newest first.
func advisories() -> Array[String]:
	var titles := faults.keys().filter(func(title: String) -> bool: return WORDS.has(title))
	titles.sort_custom(func(a: String, b: String) -> bool: return faults[a] > faults[b])
	var lines: Array[String] = []
	for title: String in titles:
		lines.append_array(WORDS[title])
	if parked:
		lines.append("HOLD BRAKE")
	return lines
