extends "res://flight/cockpit/viper_systems.gd"
## The single RM12 turbofan, the auxiliary power unit and the fuel behind the Gripen's displays, in
## kilograms and bars. Indications only. The jet reports what is wrong in words, the most urgent first.
const INTERNAL := 2270.0 # Kilograms of fuel.
const RESERVE_FUEL := 320.0
const LOWEST := 160.0 # The gauges stay here, because running dry has no effect.
const GENERATOR := 55.0 # Engine speed that brings the generator on line.
const PRESSURE := 207.0 # Both hydraulic systems work at this many bar.
## Tanks, as shares of the fuel. The first ones of EMPTIED run dry first.
const CELLS := {"WING": .24, "FWD": .20, "AFT": .22, "FEED": .34}
const EMPTIED := ["WING", "FWD", "AFT", "FEED"]
enum { WARNING, CAUTION, ADVISORY }
## What each fault reads as, how much it matters, and what the pilot does about it.
const WORDS := {"FIRE": ["FIRE", WARNING, "LAND AT ONCE"], "SINK": ["PULL UP", WARNING, "CLIMB"], "DFCS": ["DFCS", WARNING, "SPEED BELOW 450"],
	"ENGINE": ["ENGINE", WARNING, "THROTTLE IDLE"], "ALT LOW": ["LOW HEIGHT", CAUTION, "CHECK GEAR"], "FLT CTRL": ["FLT CTRL", CAUTION, "NO HARD TURNS"],
	"HYDR 1": ["HYDR 1", CAUTION, "CHECK PRESSURE"], "HYDR 2": ["HYDR 2", CAUTION, "CHECK PRESSURE"], "GEN": ["GEN", CAUTION, "ENGINE ABOVE 55"],
	"OIL": ["OIL PRESS", CAUTION, "THROTTLE IDLE"], "ECS": ["ECS", CAUTION, "DESCEND"], "FUEL LOW": ["FUEL LOW", CAUTION, "LAND SOON"],
	"BINGO": ["BINGO", ADVISORY, "RETURN TO BASE"], "SKIN": ["AIRFRAME", ADVISORY, "HIT RECORDED"]}

var hydraulic := [0.0, 0.0] # Bar.
var apu := 0.0 # Percent.
var wheels := 1.0 # Travel of the landing gear; the cockpit fills it in,
var brake := false # as well as this: the air brakes are out.
var parked := false


func _init() -> void:
	full = INTERNAL
	fuel = full
	reserve = LOWEST
	bingo = 700.0
	lift = 3.0
	on_speed = Vector2(11, 13)


func _engine(throttle: float, spool: float, share: float, now: float) -> void:
	var dry := clampf(throttle / MILITARY, 0, 1)
	var wet := clampf((throttle - MILITARY) / (1 - MILITARY), 0, 1)
	var turning := smoothstep(0, 1, spool)
	var rough := .8 * sin(now * 23) + .6 * sin(now * 37) if burning else 0.0
	apu = lerpf(apu, 100.0 if spool > 0 and spool < 1 else 0.0, share)
	rpm = lerpf(rpm, (lerpf(62, 99, pow(dry, .7)) + 3 * wet + rough) * turning, share)
	ftit = lerpf(ftit, (lerpf(420, 830, dry) + 70 * wet + (210 + 20 * rough if burning else 0.0)) * smoothstep(.15, .8, spool), share)
	nozzle = lerpf(nozzle, lerpf(lerpf(70, 12, smoothstep(0, .85, dry)), 95, wet), share)
	oil = lerpf(oil, lerpf(2.2, 4.3, dry) * smoothstep(0, .8, spool) * (lerpf(.3, .6, clampf(condition * 2, 0, 1)) if burning else 1.0), share)
	flow = lerpf(flow, (lerpf(360, 4300, pow(dry, 1.5)) + 10200 * wet) * smoothstep(.2, .9, spool), share)
	for i in 2:
		var pump := smoothstep(.1 + i * .15, .7 + i * .1, spool)
		hydraulic[i] = lerpf(hydraulic[i], PRESSURE * pump * (.55 if i == 1 and burning else 1.0), share)


## Kilograms in each tank.
func cells() -> Dictionary:
	var held := {}
	var left := fuel
	for i in range(EMPTIED.size() - 1, -1, -1):
		held[EMPTIED[i]] = minf(left, INTERNAL * CELLS[EMPTIED[i]])
		left -= held[EMPTIED[i]]
	return held


## The Gripen counts its fuel in percent of full tanks.
func percent() -> int:
	return roundi(fuel / INTERNAL * 100)


func _states() -> Dictionary:
	return {"FIRE": burning, "ENGINE": burning and condition <= .3, "SINK": _sink, "ALT LOW": _low and wheels == 0,
		"FLT CTRL": condition <= .6 and condition > .45, "DFCS": condition <= .45, "ECS": condition <= .3, "SKIN": condition < 1,
		"HYDR 1": hydraulic[0] < PRESSURE * .7, "HYDR 2": hydraulic[1] < PRESSURE * .7, "GEN": rpm < GENERATOR,
		"OIL": rpm > GENERATOR and oil < 1.8, "FUEL LOW": fuel <= RESERVE_FUEL, "BINGO": fuel < bingo and fuel > RESERVE_FUEL}


## Every message as [words, level, what to do]: warnings, cautions and advisories, the newest of each first.
func messages() -> Array:
	var titles := faults.keys().filter(func(title: String) -> bool: return WORDS.has(title))
	titles.sort_custom(func(a: String, b: String) -> bool:
		return WORDS[a][1] < WORDS[b][1] or WORDS[a][1] == WORDS[b][1] and faults[a] > faults[b])
	return titles.map(func(title: String) -> Array: return WORDS[title])
