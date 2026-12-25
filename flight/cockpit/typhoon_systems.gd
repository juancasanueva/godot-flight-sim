extends "res://flight/cockpit/hornet_systems.gd"
## Two EJ200 turbofans, the auxiliary power unit and the fuel behind the Typhoon's displays, in
## kilograms and bars. Indications only. The jet reports what is wrong in words, the most urgent first.
const INTERNAL := 5000.0 # Kilograms of fuel.
const RESERVE_FUEL := 700.0
const LOWEST := 400.0 # The gauges stay here, because running dry has no effect.
const BAR := 280.0 / 3000.0 # Both hydraulic systems work at 280 bar.
## Tanks, as shares of the fuel: two ahead of the engines, one behind the seat, and the wings.
const CELLS := {"FWD UPPER": .20, "FWD": .26, "REAR": .26, "WING L": .14, "WING R": .14}
const EMPTIED := ["WING L", "WING R", "FWD UPPER", "REAR", "FWD"] # The first one runs dry first.
const FORWARD := ["FWD UPPER", "FWD"] # What the gauge calls the front group; the wings feed the rear one.
enum { WARNING, CAUTION, ADVISORY }
## What each fault reads as, and how much it matters.
const WORDS := {"FIRE R": ["R FIRE", WARNING], "AMAD FIRE": ["APU FIRE", WARNING], "SINK": ["PULL UP", WARNING], "ALT LOW": ["LOW HT", CAUTION],
	"R ENG": ["R ENG", CAUTION], "FCS FAIL": ["FCS REV", WARNING], "FCS DEGD": ["FCS", CAUTION], "ECS": ["ECS", CAUTION],
	"L GEN": ["L GEN", CAUTION], "R GEN": ["R GEN", CAUTION], "L OIL": ["L OIL P", CAUTION], "R OIL": ["R OIL P", CAUTION],
	"L HYD": ["L UTIL P", CAUTION], "R HYD": ["R UTIL P", CAUTION], "FUEL LOW": ["FUEL LOW", CAUTION], "BINGO": ["BINGO", CAUTION],
	"SKIN": ["AIRFRAME", ADVISORY]}


func _init() -> void:
	super()
	turbine = {"core": [61, 97, 2], "fan": [28, 96, 3], "egt": [425, 880, 90], "supply": [420, 4300, 12600],
		"nozzle": [80, 22, 70], "oil": [30, 62]}
	full = INTERNAL
	fuel = full
	reserve = LOWEST
	bingo = 1500.0
	lift = 2.7
	on_speed = Vector2(11, 13)


func bar(side: int) -> float:
	return hydraulic[side] * BAR


## Kilograms in each tank.
func cells() -> Dictionary:
	var held := {}
	var left := fuel
	for i in range(EMPTIED.size() - 1, -1, -1):
		held[EMPTIED[i]] = minf(left, INTERNAL * CELLS[EMPTIED[i]])
		left -= held[EMPTIED[i]]
	return held


## The front group of tanks and the rear one.
func groups() -> Vector2:
	var front := 0.0
	var held := cells()
	for title: String in FORWARD:
		front += held[title]
	return Vector2(front, fuel - front)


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
