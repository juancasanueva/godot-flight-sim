extends "res://flight/cockpit/viper_systems.gd"
## The F135 engine, the power package that starts it, the hydraulics and the fuel behind the F-35's
## display, in pounds and PSI. Indications only. The jet reports what is wrong in words, the most
## urgent first.
const INTERNAL := 18250.0 # Pounds of fuel.
const LOWEST := 900.0 # The gauges stay here, because running dry has no effect.
const RESERVE_FUEL := 2000.0
const JOKER := 5000.0
const BINGO_FUEL := 4000.0
const EMPTY := 29300.0 # Pounds of the jet without fuel and weapons.
const WET := 150.0 # Thrust with the afterburner, in percent of the most without it.
const PRESSURE := 4000.0 # Both hydraulic systems work at this many PSI.
const GENERATOR := 56.0 # Core speed that brings the generator on line.
const FLAPS := 20.0 # Degrees when the gear is down.
## Tanks, as shares of the fuel. The first ones of EMPTIED run dry first.
const CELLS := {"F1": .17, "F2L": .06, "F2R": .06, "F3L": .095, "F3R": .095, "F4L": .08, "F4R": .08, "F5L": .05, "F5R": .05, "LW": .13, "RW": .13}
const EMPTIED := ["LW", "RW", "F5L", "F5R", "F1", "F2L", "F2R", "F4L", "F4R", "F3L", "F3R"]
enum { WARNING, CAUTION, ADVISORY }
## What each fault reads as, and how much it matters.
const WORDS := {"FIRE": ["ENGINE FIRE", WARNING], "SINK": ["PULL UP", WARNING], "FCS FAIL": ["FCS FAIL", WARNING],
	"ALT LOW": ["ALTITUDE", CAUTION], "ENGINE": ["ENGINE STALL", CAUTION], "FCS DEGD": ["FCS DEGD", CAUTION],
	"HYD A": ["HYD A PRESS", CAUTION], "HYD B": ["HYD B PRESS", CAUTION], "GEN": ["GENER LOW", CAUTION],
	"OIL": ["OIL PRESS", CAUTION], "PTMS": ["PTMS HOT", CAUTION], "FUEL LOW": ["FUEL LOW", CAUTION],
	"BINGO": ["BINGO FUEL", ADVISORY], "SKIN": ["LO DEGRADED", ADVISORY], "BRAKE": ["PARKING BRAKE", ADVISORY]}

var thrust := 0.0 # Percent of the most without the afterburner.
var fan := 0.0 # Percent.
var hydraulic := [0.0, 0.0] # PSI.
var package := 0.0 # Speed of the integrated power package, percent.
var wheels := 1.0 # Travel of the landing gear; the cockpit fills it in,
var flaps := 0.0 # as well as these,
var hook := false
var parked := false
var held := false # the parking brake
var stick := Vector2.ZERO # and what the pilot asks for.


func _init() -> void:
	full = INTERNAL
	fuel = full
	reserve = LOWEST
	bingo = BINGO_FUEL
	lift = 3.4
	on_speed = Vector2(11, 14)


func _engine(throttle: float, spool: float, share: float, now: float) -> void:
	var dry := clampf(throttle / MILITARY, 0, 1)
	var wet := clampf((throttle - MILITARY) / (1 - MILITARY), 0, 1)
	var turning := smoothstep(0, 1, spool)
	var rough := .8 * sin(now * 23) + .6 * sin(now * 37) if burning else 0.0
	package = lerpf(package, 100.0 if spool > 0 and spool < 1 else (62.0 if spool >= 1 else 0.0), share)
	rpm = lerpf(rpm, (lerpf(66, 97, pow(dry, .7)) + 3 * wet + rough) * turning, share)
	fan = lerpf(fan, (lerpf(28, 94, pow(dry, .9)) + 4 * wet + 1.5 * rough) * smoothstep(.3, 1, spool), share)
	thrust = lerpf(thrust, (lerpf(5, 100, pow(dry, 1.3)) + (WET - 100) * wet) * smoothstep(.5, 1, spool) * (.7 if burning else 1.0), share)
	ftit = lerpf(ftit, (lerpf(430, 900, dry) + 90 * wet + (210 + 20 * rough if burning else 0.0)) * smoothstep(.15, .8, spool), share)
	nozzle = lerpf(nozzle, lerpf(lerpf(74, 11, smoothstep(0, .85, dry)), 94, wet), share)
	oil = lerpf(oil, lerpf(41, 78, dry) * smoothstep(0, .8, spool) * (lerpf(.25, .6, clampf(condition * 2, 0, 1)) if burning else 1.0), share)
	flow = lerpf(flow, (lerpf(1200, 14800, pow(dry, 1.5)) + 39000 * wet) * smoothstep(.2, .9, spool), share)
	for i in 2:
		var pump := smoothstep(.1 + i * .15, .7 + i * .1, spool)
		hydraulic[i] = lerpf(hydraulic[i], (PRESSURE - 34 * i) * pump * (.5 if i == 1 and burning else 1.0), share)


## How full each tank is, from 0 to 1.
func cells() -> Dictionary:
	var held_ := {}
	var left := fuel
	for i in range(EMPTIED.size() - 1, -1, -1):
		var room: float = INTERNAL * CELLS[EMPTIED[i]]
		held_[EMPTIED[i]] = clampf(left / room, 0, 1)
		left -= minf(left, room)
	return held_


## Thousands of pounds, as the jet counts its weight and its fuel.
static func thousands(pounds: float) -> String:
	return "%.1f" % (pounds / 1000)


func weight() -> float:
	return EMPTY + fuel


## Degrees, left and right; trailing edge down is positive.
func surfaces() -> Dictionary:
	var front := clampf(alpha * 1.2, 0, 35) if wheels == 0 else 15.0
	var pitch := -2.0 - 15 * stick.y
	return {"LEF": [front, front], "FLPN": [flaps + 15 * stick.x, flaps - 15 * stick.x], "RUD": [5 * stick.x, 5 * stick.x],
		"STAB": [pitch + 7 * stick.x, pitch - 7 * stick.x]}


func _states() -> Dictionary:
	return {"FIRE": burning, "ENGINE": burning and condition <= .3, "SINK": _sink, "ALT LOW": _low and wheels == 0,
		"FCS DEGD": condition <= .6 and condition > .45, "FCS FAIL": condition <= .45, "PTMS": condition <= .3, "SKIN": condition < 1,
		"HYD A": hydraulic[0] < PRESSURE * .7, "HYD B": hydraulic[1] < PRESSURE * .7, "GEN": rpm < GENERATOR,
		"OIL": rpm > GENERATOR and oil < 30, "FUEL LOW": fuel <= RESERVE_FUEL, "BINGO": fuel < bingo and fuel > RESERVE_FUEL, "BRAKE": held}


## Every message as [words, level]: warnings, cautions and advisories, the newest of each first.
func messages() -> Array:
	var titles := faults.keys().filter(func(title: String) -> bool: return WORDS.has(title))
	titles.sort_custom(func(a: String, b: String) -> bool:
		return WORDS[a][1] < WORDS[b][1] or WORDS[a][1] == WORDS[b][1] and faults[a] > faults[b])
	return titles.map(func(title: String) -> Array: return WORDS[title])


# The parking brake is a reminder, not a fault.
func caution(now: float) -> bool:
	return faults.keys().any(func(title: String) -> bool: return title != "BRAKE" and now - faults[title] < HOLD)
