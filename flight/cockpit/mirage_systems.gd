extends "res://flight/cockpit/viper_systems.gd"
## The single M53 turbofan, the fuel and the captions behind the Mirage 2000's gauges, in kilograms,
## bars and degrees Celsius. Indications only.
const INTERNAL := 3160.0 # Kilograms of fuel.
const SIDE_TANK := 700.0 # What each of the two tapes shows: the last tank on its side.
const NOSE_TANKS := 860.0 # They empty before those two, and the wings before them.
const LOWEST := 160.0 # The gauges stay here, because running dry has no effect.
const LEVEL := 450.0 # Left when NIVEAU comes on.
const PRESSURE := 280.0 # Both hydraulic circuits work at this many bar,
const WEAK := 195.0 # and their captions come on below this.
const GENERATOR := 50.0 # Engine speed that brings the alternators on line.
const HOTTEST := 930.0 # Turbine temperature that lights T7.
const SAGGING := 1.5 # Oil pressure that lights HUILE, bar.
## The captions with red glass: any of them lights the red half of the PANNE key.
const GRAVE := ["HUILE", "T7", "B.P", "HYD.S", "P.CAB", "REG.O2", "DSV", "CONDIT", "PA", "DOM", "U.S.EL", "GAIN", "RPM", "DECOL", "SINK"]

var hydraulic := [0.0, 0.0] # Bar.
var pace := 0.0 # Acceleration in m/s2, smoothed.
## The cockpit fills these in.
var wheels := 1.0 # Travel of the landing gear.
var parked := false
var braked := false # The parking brake holds.
var carried := false # The wheels hold the jet up, on a runway or a deck.
var stick := Vector2.ZERO
var held := 0.0 # Seconds since the pilot last moved the stick.
var _seen := Vector2(-1, 0) # Clock and speed of the last step.


func _init() -> void:
	full = INTERNAL
	fuel = full
	reserve = LOWEST
	bingo = 500.0 # As the counter beside the flow meter says.
	lift = 3.3
	on_speed = Vector2(12.5, 14.5)


func step(plane: RefCounted, hull: RefCounted, now: float, dt: float, spool := 1.0) -> void:
	super(plane, hull, now, dt, spool)
	var since := now - _seen.x
	if _seen.x < 0 or since < 0 or since > 1:
		pace = 0
	elif since > 0:
		pace = lerpf(pace, (plane.speed - _seen.y) / since, 1 - exp(-since / .4))
	_seen = Vector2(now, plane.speed)
	held = 0.0 if stick.length() > .06 else held + dt


## Wings that carry nothing need no angle: on its wheels the jet meets the air as its nose points.
func _air(plane: RefCounted, share: float) -> void:
	var before := alpha
	super(plane, share)
	if carried:
		alpha = lerpf(before, rad_to_deg(plane.pitch), share)


func _engine(throttle: float, spool: float, share: float, now: float) -> void:
	var dry := clampf(throttle / MILITARY, 0, 1)
	var wet := clampf((throttle - MILITARY) / (1 - MILITARY), 0, 1)
	var turning := smoothstep(0, 1, spool)
	var rough := .8 * sin(now * 23) + .6 * sin(now * 37) if burning else 0.0
	rpm = lerpf(rpm, (lerpf(54, 98, pow(dry, .7)) + 2 * wet + rough) * turning, share)
	ftit = lerpf(ftit, (lerpf(410, 860, dry) + 35 * wet + (130 + 20 * rough if burning else 0.0)) * smoothstep(.15, .8, spool), share)
	nozzle = lerpf(nozzle, lerpf(lerpf(70, 12, smoothstep(0, .85, dry)), 95, wet), share)
	oil = lerpf(oil, lerpf(2.2, 4.0, dry) * smoothstep(0, .8, spool) * (.4 if burning else 1.0), share)
	flow = lerpf(flow, (lerpf(620, 5700, pow(dry, 1.5)) + 13800 * wet) * smoothstep(.2, .9, spool), share)
	for i in 2:
		var pump := smoothstep(.1 + i * .15, .7 + i * .1, spool)
		hydraulic[i] = lerpf(hydraulic[i], PRESSURE * pump * (.55 if i == 1 and burning else 1.0), share)


## The reheat burns.
func reheat(throttle: float) -> bool:
	return throttle > MILITARY and rpm > GENERATOR


## Kilograms in the last tank of each side, which the two tapes show.
func side() -> float:
	return clampf(fuel * .5, 0, SIDE_TANK)


## Whether a group of tanks has run dry: V in the belly, AV in the nose, RL those of the wings.
func empty(tank: String) -> bool:
	match tank:
		"V", "RL": return fuel < SIDE_TANK * 2 + NOSE_TANKS
		"AV": return fuel < SIDE_TANK * 2
	return false


func _states() -> Dictionary:
	var stopped := rpm < GENERATOR
	return {
		"TR": stopped, "ALT.1": stopped, "ALT.2": stopped, "HUILE": oil < SAGGING, "T7": ftit > HOTTEST,
		"CALC": condition <= .45, "SOURIS": condition <= .6, "PELLE": condition <= .3,
		"B.P": rpm < 20, "BP.G": rpm < 20, "BP.D": rpm < 20, "NIVEAU": fuel < LEVEL, "BINGO": fuel < bingo,
		"HYD.1": hydraulic[0] < WEAK, "HYD.2": hydraulic[1] < WEAK, "HYD.S": maxf(hydraulic[0], hydraulic[1]) < WEAK,
		"P.CAB": parked and stopped or condition <= .3, "TEMP": burning, "ANEMO": condition <= .45,
		"DSV": condition <= .3, "CONDIT": condition <= .45, "PA": condition <= .6, "MAN": condition <= .6, "DOM": condition < 1,
		"BECS": condition <= .45, "GAIN": condition <= .3, "RPM": burning, "DECOL": braked and carried and rpm > 80, "PARK.": braked,
		"FEU": burning, "SINK": _sink}


## Whether anything with red glass is lit.
func grave() -> bool:
	return GRAVE.any(func(title: String) -> bool: return lit(title))


## Below 0 the approach is too fast, above 0 too slow; no lamps show it, but the head-up display does.
func indexer() -> int:
	return super() if wheels >= 1 else 0
