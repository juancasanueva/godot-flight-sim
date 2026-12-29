extends "res://flight/cockpit/hornet_systems.gd"
## Two M88 turbofans, the fuel, the hydraulics and the captions behind the Rafale's displays, in
## kilograms, bars and degrees Celsius. Indications only. A caption has the name of its lamp in the model.
const INTERNAL := 4700.0 # Kilograms of fuel inside the jet.
const LEVEL := 500.0 # Left when CAUTION FUEL comes on.
const LOWEST := 320.0 # The gauges stay here, because running dry has no effect.
const BAR := 350.0 / 3000.0 # Both hydraulic circuits work at 350 bar,
const WEAK := 240.0 # and their caption comes on below this.
const OIL_BAR := .0689476
## Tanks as shares of the fuel, the first ones dry first. Each pair empties together; the two
## feeders give their fuel to the engines.
const CELLS := {"WING": .28, "FORWARD": .26, "CENTRE": .10, "FEEDER": .36}
const DROP_TANK := 1000.0 # Kilograms in each tank under the wings or the belly; they run dry before all others.
const HANDS_OFF := 1.2 # Seconds without a hand on the stick until the automatic pilot has the jet.
const BRAKES := 343 # Bar in the store of the parking brake.
enum { WARNING, CAUTION, ADVISORY }
## What each caption says in words, and how much it matters.
const WORDS := {"FIRE LEFT": ["L ENG FIRE", WARNING], "FIRE RIGHT": ["R ENG FIRE", WARNING], "FIRE APU": ["APU FIRE", WARNING],
	"SINK": ["PULL UP", WARNING], "CAUTION GAIN": ["FCS FIXED GAIN", WARNING], "ALT LOW": ["LOW HEIGHT", CAUTION],
	"CAUTION FCS": ["FCS CHANNEL", CAUTION], "CAUTION OXY": ["OXYGEN", CAUTION], "CAUTION FUEL": ["FUEL LEVEL", CAUTION],
	"CAUTION BINGO": ["BINGO", CAUTION], "CAUTION HYD": ["HYDR PRESSURE", CAUTION], "CAUTION GEN L": ["GEN LEFT", CAUTION],
	"CAUTION GEN R": ["GEN RIGHT", CAUTION], "OIL L": ["OIL LEFT", CAUTION], "OIL R": ["OIL RIGHT", CAUTION], "SKIN": ["AIRFRAME", ADVISORY]}

var pace := 0.0 # Acceleration in m/s2, smoothed.
## The cockpit fills these in.
var outside := [false, false, false] # Drop tanks: left wing, centreline, right wing.
var carried := false # The wheels hold the jet up, on a runway or a deck.
var held := 0.0 # Seconds since the pilot last moved the stick.
var braking := false
var _seen := Vector2(-1, 0) # Clock and speed of the last step.


func _init() -> void:
	super()
	turbine = {"core": [64, 97, 2], "fan": [33, 95, 3], "egt": [430, 850, 80], "supply": [390, 4000, 8800],
		"nozzle": [62, 14, 70], "oil": [28, 62]}
	full = INTERNAL
	fuel = full
	reserve = LOWEST
	bingo = 1500.0
	lift = 3.05
	on_speed = Vector2(15, 17)


func step(plane: RefCounted, hull: RefCounted, now: float, dt: float, spool := 1.0) -> void:
	super(plane, hull, now, dt, spool)
	var since := now - _seen.x
	if _seen.x < 0 or since < 0 or since > 1:
		pace = 0
	elif since > 0:
		pace = lerpf(pace, (plane.speed - _seen.y) / since, 1 - exp(-since / .4))
	_seen = Vector2(now, plane.speed)
	held = 0.0 if stick.length() > .06 or carried else held + dt


## Wings that carry nothing need no angle: on its wheels the jet meets the air as its nose points.
func _air(plane: RefCounted, share: float) -> void:
	var before := alpha
	super(plane, share)
	if carried:
		alpha = lerpf(before, rad_to_deg(plane.pitch), share)


## The jet takes off with the fuel of the tanks that it carries.
func hang(tanks: Array) -> void:
	outside = tanks
	full = INTERNAL + DROP_TANK * tanks.count(true)


## How much each drop tank still holds, as a share.
func spare() -> float:
	var count := outside.count(true)
	return clampf((fuel - INTERNAL) / (DROP_TANK * count), 0, 1) if count else 0.0


## The jet flies itself: nobody holds the stick.
func alone() -> bool:
	return held > HANDS_OFF and not parked


func bar(circuit: int) -> float:
	return hydraulic[circuit] * BAR


## Kilograms in one tank of each kind, LEFT or RIGHT where there are two.
func cells() -> Dictionary:
	var held_ := {}
	var left := minf(fuel, INTERNAL)
	var titles := CELLS.keys()
	titles.reverse()
	for title: String in titles:
		var part := minf(left, INTERNAL * CELLS[title])
		left -= part
		if title == "CENTRE":
			held_[title] = part
		else:
			held_[title + " L"] = part * .502 # No two tanks are quite alike.
			held_[title + " R"] = part * .498
	return held_


## What a full tank holds.
static func room(title: String) -> float:
	return INTERNAL * (CELLS.CENTRE if title == "CENTRE" else CELLS[title.get_slice(" ", 0)] * .502)


## The fuel inside the jet, on each side with half of the tank in the middle.
func sides() -> Vector2:
	var held_ := cells()
	var left := 0.0
	for title: String in held_:
		left += held_[title] * (.5 if title == "CENTRE" else float(title.ends_with(" L")))
	return Vector2(left, minf(fuel, INTERNAL) - left)


## Degrees of the canards, the slats, both elevons of each wing and the rudder, left and right.
## Positive is trailing edge down, and leading edge down for the slats.
func surfaces() -> Dictionary:
	var pull := stick.y
	var droop := 6.0 * wheels if not carried else 0.0
	var pitch := droop - 1.5 - 17 * pull
	var front := -2.0 - clampf(alpha * .5, -2, 9) + 16 * pull - (14.0 if braking and carried else 0.0)
	return {
		"CANARD": [front, front],
		"SLAT": [clampf(alpha * 1.1, 0, 17), clampf(alpha * 1.1, 0, 17)],
		"INNER": [pitch + 7 * stick.x, pitch - 7 * stick.x], "OUTER": [pitch + 14 * stick.x, pitch - 14 * stick.x],
		"RUDDER": [5 * stick.x, 5 * stick.x]}


func _states() -> Dictionary:
	var states := {
		"FIRE LEFT": false, "FIRE RIGHT": burning, "FIRE APU": burning and condition <= .3,
		"CAUTION FCS": condition <= .6, "CAUTION GAIN": condition <= .45, "CAUTION OXY": condition <= .3, "SKIN": condition < 1,
		"CAUTION FUEL": fuel <= LEVEL, "CAUTION BINGO": fuel < bingo, "CAUTION HYD": minf(bar(0), bar(1)) < WEAK,
		"ALT LOW": _low and wheels == 0, "SINK": _sink}
	for i in 2:
		var side: String = "LR"[i]
		states["CAUTION GEN " + side] = core[i] < GENERATOR
		states["OIL " + side] = core[i] > GENERATOR and pressure[i] < pressure[1 - i] * .7
	return states


## Every message as [words, level]: warnings, cautions and advisories, the newest of each first.
func messages() -> Array:
	var titles := faults.keys().filter(func(title: String) -> bool: return WORDS.has(title))
	titles.sort_custom(func(a: String, b: String) -> bool:
		return WORDS[a][1] < WORDS[b][1] or WORDS[a][1] == WORDS[b][1] and faults[a] > faults[b])
	return titles.map(func(title: String) -> Array: return WORDS[title])


## No lamps show the angle of attack, but the head-up display does.
func indexer() -> int:
	return super() if wheels >= 1 else 0
