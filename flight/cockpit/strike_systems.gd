extends "res://flight/cockpit/hornet_systems.gd"
## Two F100 turbofans, the jet fuel starter and the fuel behind the F-15E displays.
## Indications only. The left engine drives PC1, the right one PC2 and either the utility circuit.
const INTERNAL := 13100.0 # Pounds inside the wings and the fuselage.
const CONFORMAL := 9100.0 # In the two tanks along the intakes.
const FEED := [1230.0, 1520.0] # Tanks that each engine drinks from.
const SHORT := 1600.0
const UNITS := 10.0 # The angle of attack gauge reads this much above the angle.

var utility := 0.0 # PSI.


func _init() -> void:
	super()
	turbine = {"core": [72, 97, .4], "fan": [34, 92, 3], "egt": [480, 940, 115], "supply": [1800, 9900, 19000],
		"nozzle": [78, 14, 88], "oil": [30, 66]}
	full = INTERNAL + CONFORMAL
	fuel = full
	bingo = 5000.0
	lift = 2.55
	on_speed = Vector2(20, 22) - Vector2.ONE * UNITS


func _engine(throttle: float, spool: float, share: float, now: float) -> void:
	super(throttle, spool, share, now)
	utility = maxf(hydraulic[0], hydraulic[1])


func units() -> float:
	return alpha + UNITS


func internal() -> float:
	return minf(fuel, INTERNAL)


func conformal() -> float:
	return fuel - internal()


func feed() -> Array:
	var share := minf(1, internal() / (FEED[0] + FEED[1]))
	return [FEED[0] * share, FEED[1] * share]


func _states() -> Dictionary:
	var states := {
		"FIRE L": false, "FIRE R": burning, "AMAD FIRE": burning and condition <= .3, "BURN R": burning and condition <= .45,
		"ENGINE": burning, "FLT CONTR": condition <= .6, "BST SYS MAL": condition <= .45, "DSP FLO LO": condition <= .3,
		"TF FAIL": condition <= .45, "AV BIT": condition < 1, "FUEL LOW": fuel < SHORT, "BINGO": fuel < bingo,
		"MINIMUM": _low, "SINK": _sink, "HYD": false}
	for i in 2:
		var side: String = "LR"[i]
		states[side + " GEN"] = core[i] < GENERATOR
		states[side + " OIL PRESS"] = core[i] > GENERATOR and pressure[i] < pressure[1 - i] * .7
		if hydraulic[i] < 2000:
			states.HYD = true
	# The emergency generator feeds the boost pump while neither engine does.
	states["EMER BST ON"] = states["L GEN"] and states["R GEN"]
	return states


## Cautions that only the displays spell out, the newest first.
func advisories() -> Array[String]:
	var words := {"R OIL PRESS": ["R OIL PRESS"], "L OIL PRESS": ["L OIL PRESS"], "ENGINE": ["R ENG CONTR", "R BLEED AIR"],
		"FLT CONTR": ["CAS YAW", "ROLL RATIO"], "BST SYS MAL": ["CAS ROLL", "CAS PITCH", "ANTI-SKID"], "AV BIT": ["AV BIT"],
		"L GEN": ["L GEN OUT"], "R GEN": ["R GEN OUT"], "HYD": ["PC2 A"], "BINGO": ["BINGO FUEL"]}
	var titles := faults.keys().filter(func(title: String) -> bool: return words.has(title))
	titles.sort_custom(func(a: String, b: String) -> bool: return faults[a] > faults[b])
	var lines: Array[String] = []
	for title: String in titles:
		lines.append_array(words[title])
	return lines
