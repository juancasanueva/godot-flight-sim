extends "res://flight/cockpit/strike_systems.gd"
## Two F110 turbofans and the digital flight controls behind the F-15EX displays. Indications only.
const CHANNELS := 4 # Of the flight control computer.
## What the caution list says about each fault.
const WORDS := {"R OIL PRESS": ["R OIL PRESS"], "L OIL PRESS": ["L OIL PRESS"], "ENGINE": ["R ENG CONTR", "R BLEED AIR"],
	"FLT CONTR": ["FLT CONTROL", "FCC CH 2"], "BST SYS MAL": ["FCC CH 3", "ANTI-SKID"], "AV BIT": ["AV BIT"],
	"L GEN": ["L GEN OUT"], "R GEN": ["R GEN OUT"], "HYD": ["PC2 A"], "BINGO": ["BINGO FUEL"], "FUEL LOW": ["FUEL LOW"]}


func _init() -> void:
	super()
	turbine = {"core": [70, 98, .5], "fan": [31, 97, 4], "egt": [450, 890, 45], "supply": [1500, 10800, 26000],
		"nozzle": [82, 9, 84], "oil": [28, 58]}


## Channels of the flight controls that still work.
func channels() -> int:
	return CHANNELS - int(condition <= .6) - int(condition <= .45) - int(condition <= .3)


func advisories() -> Array[String]:
	var titles := faults.keys().filter(func(title: String) -> bool: return WORDS.has(title))
	titles.sort_custom(func(a: String, b: String) -> bool: return faults[a] > faults[b])
	var lines: Array[String] = []
	for title: String in titles:
		lines.append_array(WORDS[title])
	return lines
