extends "res://flight/cockpit/hornet_systems.gd"
## Two F119 turbofans, the auxiliary power unit and the fuel behind the F-22's displays.
## Indications only. The jet reports what is wrong in words, the most urgent first.
const INTERNAL := 18000.0 # Pounds of fuel.
const RESERVE_FUEL := 2200.0
const PSI := 4000.0 / 3000.0 # Its hydraulics work at 4000 PSI.
const DRY := 100.0 # Thrust without the afterburner, percent,
const WET := 148.0 # and with it.
## Tanks, as shares of the fuel: two behind the seat, one amidships, wings, and two at the tail.
const CELLS := {"F1A": .09, "F1B": .12, "F2": .17, "WING L": .155, "WING R": .155, "A1 L": .155, "A1 R": .155}
const EMPTIED := ["F1A", "F1B", "WING L", "WING R", "A1 L", "A1 R", "F2"] # The first one runs dry first.
enum { WARNING, CAUTION, ADVISORY }
## What each fault reads as, and how much it matters.
const WORDS := {"FIRE R": ["R ENG FIRE", WARNING], "AMAD FIRE": ["APU FIRE", WARNING], "SINK": ["PULL UP", WARNING], "ALT LOW": ["ALTITUDE", CAUTION],
	"R ENG": ["R ENGINE", CAUTION], "FCS FAIL": ["FLCS FAIL", CAUTION], "FCS DEGD": ["FLCS DEGD", CAUTION], "ECS": ["ECS HOT", CAUTION],
	"L GEN": ["L GEN OFF", CAUTION], "R GEN": ["R GEN OFF", CAUTION], "L OIL": ["L OIL PRES", CAUTION], "R OIL": ["R OIL PRES", CAUTION],
	"L HYD": ["L HYD PRES", CAUTION], "R HYD": ["R HYD PRES", CAUTION], "FUEL LOW": ["FUEL LOW", CAUTION], "BINGO": ["BINGO FUEL", CAUTION],
	"SKIN": ["LO DEGRADED", ADVISORY]}

var thrust := [0.0, 0.0] # Percent of the dry maximum.


func _init() -> void:
	super()
	turbine = {"core": [66, 97, 1.5], "fan": [30, 95, 3], "egt": [420, 960, 130], "supply": [1700, 15200, 41000],
		"nozzle": [62, 12, 84], "oil": [38, 88]}
	full = INTERNAL
	fuel = full
	bingo = 5000.0
	lift = 2.9
	on_speed = Vector2(9.5, 11.5)


func _engine(throttle: float, spool: float, share: float, now: float) -> void:
	super(throttle, spool, share, now)
	var push := lerpf(4, DRY, pow(clampf(throttle / MILITARY, 0, 1), 1.3)) + (WET - DRY) * clampf((throttle - MILITARY) / (1 - MILITARY), 0, 1)
	for i in 2:
		thrust[i] = lerpf(thrust[i], push * smoothstep(55, 66, core[i]) * TRIM[i] * (.7 if burning and i == 1 else 1.0), share)


func psi(side: int) -> float:
	return hydraulic[side] * PSI


## How full each tank is, from 0 to 1.
func cells() -> Dictionary:
	var held := {}
	var left := fuel
	for i in range(EMPTIED.size() - 1, -1, -1):
		var room: float = INTERNAL * CELLS[EMPTIED[i]]
		held[EMPTIED[i]] = clampf(left / room, 0, 1)
		left -= minf(left, room)
	return held


## Degrees, left and right: trailing edge down is positive, and the nozzles point up when positive.
func surfaces() -> Dictionary:
	var front := clampf(alpha * 1.2, 0, 35)
	var pitch := -1.0 - 16 * stick.y
	var steer := -18 * stick.y * smoothstep(14, 24, alpha)
	return {
		"LEF": [front, front], "FLPN": [flaps + 16 * stick.x, flaps - 16 * stick.x], "AIL": [flaps * .5 + 20 * stick.x, flaps * .5 - 20 * stick.x],
		"RUD": [5 * stick.x, 5 * stick.x], "STAB": [pitch + 6 * stick.x, pitch - 6 * stick.x], "NOZ": [-steer, -steer]}


func _states() -> Dictionary:
	var states := {
		"FIRE L": false, "FIRE R": burning, "AMAD FIRE": burning and condition <= .3, "R ENG": burning,
		"FCS DEGD": condition <= .6 and condition > .45, "FCS FAIL": condition <= .45, "ECS": condition <= .3, "SKIN": condition < 1,
		"FUEL LOW": fuel <= RESERVE_FUEL, "BINGO": fuel < bingo and fuel > RESERVE_FUEL, "ALT LOW": _low and wheels == 0, "SINK": _sink}
	for i in 2:
		var side: String = "LR"[i]
		states[side + " GEN"] = core[i] < GENERATOR
		states[side + " OIL"] = core[i] > GENERATOR and pressure[i] < pressure[1 - i] * .7
		states[side + " HYD"] = hydraulic[i] < 2000
	return states


## Every message as [words, level]: warnings, cautions and advisories, the newest of each first.
func messages() -> Array:
	var titles := faults.keys().filter(func(title: String) -> bool: return WORDS.has(title))
	titles.sort_custom(func(a: String, b: String) -> bool:
		return WORDS[a][1] < WORDS[b][1] or WORDS[a][1] == WORDS[b][1] and faults[a] > faults[b])
	return titles.map(func(title: String) -> Array: return WORDS[title])
