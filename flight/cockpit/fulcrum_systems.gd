extends "res://flight/cockpit/flanker_systems.gd"
## Two RD-33 turbofans, the fuel and the air intakes behind the MiG-29 gauges. Indications
## only. Fuel is in kilograms and pressures are in kgf/cm2.
const HELD := 3400.0 # Kilograms of internal fuel.
const LAST := 550.0 # Left when the light ОСТАЛОСЬ 550 КГ comes on.
const TANKS_ := {"W": .16, "1": .20, "3": .24} # The wings, then the tanks 1 and 3; 2 feeds the engines.
const IDLE_TURN := 50.0 # An engine below this has stopped or is starting.

var pace := 0.0 # Acceleration in m/s2, smoothed.
var speed := 0.0 # Metres per second.
var carried := false # The wheels hold the jet up, on a runway or a deck; the cockpit fills it in.
var _seen := Vector2(-1, 0) # Clock and speed of the last step.


func _init() -> void:
	super()
	turbine = {"core": [70, 99, 1], "fan": [30, 96, 3], "egt": [430, 740, 60], "supply": [350, 3880, 12300],
		"nozzle": [85, 14, 82], "oil": [36, 60]}
	full = HELD
	fuel = full
	reserve = 250.0
	bingo = 1000.0
	lift = 3.9
	on_speed = Vector2(9, 12)


func step(plane: RefCounted, hull: RefCounted, now: float, dt: float, spool := 1.0) -> void:
	super(plane, hull, now, dt, spool)
	speed = plane.speed
	var since := now - _seen.x
	if _seen.x < 0 or since < 0 or since > 1:
		pace = 0
	elif since > 0:
		pace = lerpf(pace, (speed - _seen.y) / since, 1 - exp(-since / .4))
	_seen = Vector2(now, speed)


## Wings that carry nothing need no angle: on its wheels the jet meets the air as its nose points.
func _air(plane: RefCounted, share: float) -> void:
	var before := alpha
	super(plane, share)
	if carried:
		alpha = lerpf(before, rad_to_deg(plane.pitch), share)


## Whether a group of tanks has run dry. They empty in the order of TANKS_.
func empty(tank: String) -> bool:
	var used := 0.0
	for title: String in TANKS_:
		used += TANKS_[title]
		if title == tank:
			return fuel <= HELD * (1 - used)
	return false


## Kilometres that the fuel lasts at this speed and thrust, down to the last 550 kg.
func range_km() -> float:
	var spent := flow / maxf(speed * 3.6, 1) if speed > 60 else 2.4
	return clampf((fuel - LAST) / clampf(spent, 1.2, 40), 0, 1990)


## How far the wedges in the intakes have come down, percent. On the ground they shut the
## intake, and the jet breathes through the louvres on top.
func wedge() -> float:
	if wheels > .5 and speed < 55 and rpm > 20:
		return 110.0
	return clampf(remap(mach, 1.1, 2.2, 6, 100), 6, 100) if rpm > 20 else 0.0


## Altitude in the cabin, kilometres.
func cabin(altitude: float) -> float:
	var high := altitude * .001
	return high if high < 2 else minf(2 + (high - 2) * .32, 8)


func _states() -> Dictionary:
	var states := super()
	states["FUEL LOW"] = fuel < LAST
	for i in 2:
		states["LR"[i] + " RPM"] = core[i] < IDLE_TURN
	return states
