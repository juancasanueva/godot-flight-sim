extends "res://flight/cockpit/flanker_systems.gd"
## Two AL-41F1 turbofans, the fuel and the fly-by-wire behind the Su-57 displays. Indications only,
## in kilograms, bars and degrees Celsius like those of the Su-35S.
const LOADED := 10300.0 # Kilograms of fuel inside the jet.
const CELLS := [.26, .40, .20, .14] # Forward, centre, aft and wing tanks.
const DROOP := 32.0 # Most that the edges ahead of the wing lean down, degrees.


func _init() -> void:
	super()
	turbine = {"core": [71, 99, 1], "fan": [33, 97, 3], "egt": [400, 880, 80], "supply": [500, 7100, 20500],
		"nozzle": [86, 12, 84], "oil": [38, 62]}
	full = LOADED
	fuel = full
	bingo = 2300.0
	lift = 3.1
	on_speed = Vector2(9, 12)


## Kilograms in the forward, centre, aft and wing tanks; the centre one runs dry last.
func held() -> Array:
	var left := fuel
	var parts := [0.0, 0.0, 0.0, 0.0]
	for i in [1, 2, 0, 3]:
		parts[i] = clampf(left, 0, LOADED * CELLS[i])
		left -= parts[i]
	return parts


## The movable edges ahead of the wing, which lean down as the angle of attack grows.
func vortex() -> float:
	return -clampf(alpha * 1.4 + flaps * .3, 0, DROOP)


## Low over the ground is an alarm only with the wheels up.
func _states() -> Dictionary:
	var states := super()
	states["CRITICAL"] = alpha > STEEP or _low and wheels == 0
	return states
