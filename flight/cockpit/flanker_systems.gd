extends "res://flight/cockpit/hornet_systems.gd"
## Two AL-41F1S turbofans, the fuel and the fly-by-wire behind the Su-35S displays.
## Indications only. Fuel is in kilograms here and hydraulic pressure is shown in bars.
const INTERNAL := 11500.0 # Kilograms.
const SHORT := 1500.0 # Left when the fuel light comes on.
const PARTS := [.24, .42, .22, .12] # Forward, centre, aft and wing tanks.
const FLAPS := 35.0 # Degrees when down.
const LIMIT := 8.0 # The light of the manoeuvre limits comes on at this load.
const STEEP := 24.0 # Degrees of angle of attack that call for attention.


func _init() -> void:
	super()
	turbine = {"core": [70, 99, 1], "fan": [31, 96, 3], "egt": [390, 860, 70], "supply": [480, 6900, 19000],
		"nozzle": [88, 12, 84], "oil": [38, 62]}
	full = INTERNAL
	fuel = full
	bingo = 2500.0
	lift = 3.4
	on_speed = Vector2(8, 11)


func bars(i: int) -> int:
	return roundi(hydraulic[i] * .0933)


## Kilograms in the forward, centre, aft and wing tanks. The wings run dry first and the
## centre one, which feeds the engines, last.
func held() -> Array:
	var left := fuel
	var parts := [0.0, 0.0, 0.0, 0.0]
	for i in [1, 2, 0, 3]:
		parts[i] = clampf(left, 0, INTERNAL * PARTS[i])
		left -= parts[i]
	return parts


func _states() -> Dictionary:
	var states := {
		"FIRE L": false, "FIRE R": burning, "APU FIRE": false, "FIRE": burning,
		"HYDRAULIC": hydraulic[0] < 2000 or hydraulic[1] < 2000, "FCS": condition <= .6,
		"CONTROL LAW": condition <= .6, "STANDBY LAW": condition <= .3, "CRITICAL": alpha > STEEP or _low and wheels == 0,
		"MANUAL": _sink, "MANEUVER": load > LIMIT, "BINGO": fuel < bingo, "FUEL LOW": fuel < SHORT}
	for i in 2:
		states["LR"[i] + " GEN"] = core[i] < GENERATOR
		states["LR"[i] + " OIL"] = pressure[i] < 25
	return states
