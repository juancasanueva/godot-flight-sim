extends "res://flight/cockpit/viper_systems.gd"
## Two afterburning turbofans, the auxiliary power unit and the fuel behind the F/A-18F
## displays. Indications only, like those of the F-16. Pairs hold left and right.
const CAPACITY := 13760.0
const LOW_FUEL := 1600.0
const TANKS := [.17, .16, .19, .16, .16, .16] # Four in the fuselage, then left and right wing.
const GENERATOR := 58.0 # Core speed that brings a generator on line.
const TRIM := [1.0, .995] # No two engines are alike.
const APPROACH := Vector2(7.4, 8.8) # On-speed band of the angle of attack; 8.1 in the middle.

var core := [0.0, 0.0] # N2, percent.
var fan := [0.0, 0.0] # N1, percent.
var egt := [0.0, 0.0] # Degrees Celsius.
var supply := [0.0, 0.0] # Pounds of fuel per hour.
var nozzles := [0.0, 0.0] # Percent open.
var pressure := [0.0, 0.0] # Oil, PSI.
var hydraulic := [0.0, 0.0] # PSI.
var apu := 0.0 # Percent.
## What the pilot's hands do and where the levers stand; the cockpit fills these in.
var stick := Vector2.ZERO # Right and back are positive, up to 1.
var flaps := 0.0 # Degrees: 0 for AUTO, 30 for HALF, 40 for FULL.
var wheels := 1.0 # Travel of the landing gear.
var hook := false
var parked := false


func _init() -> void:
	full = CAPACITY
	bingo = 4000.0
	fuel = CAPACITY
	lift = 2.6
	on_speed = APPROACH


## The right engine starts first and then the left one, as from the deck of a carrier.
func _engine(throttle: float, spool: float, share: float, now: float) -> void:
	apu = lerpf(apu, 100.0 if spool > 0 and spool < 1 else 0.0, share)
	var dry := clampf(throttle / MILITARY, 0, 1)
	var wet := clampf((throttle - MILITARY) / (1 - MILITARY), 0, 1)
	for i in 2:
		var turning := clampf(spool * 2 - (1 - i), 0, 1)
		var lit_ := smoothstep(.2, .8, turning)
		var fire := burning and i == 1
		var rough := .8 * sin(now * 23) + .6 * sin(now * 37) if fire else 0.0
		core[i] = lerpf(core[i], (lerpf(61, 96, pow(dry, .7)) + 2 * wet + rough) * smoothstep(0, 1, turning) * TRIM[i], share)
		fan[i] = lerpf(fan[i], (lerpf(32, 94, dry) + 3 * wet + rough) * smoothstep(.1, 1, turning) * TRIM[i], share)
		egt[i] = lerpf(egt[i], (lerpf(340, 830, dry) + 80 * wet + (200 + 20 * rough if fire else 0.0)) * lit_ * TRIM[i], share)
		supply[i] = lerpf(supply[i], (lerpf(750, 10900, pow(dry, 1.6)) + 28000 * wet) * lit_ * TRIM[i], share)
		nozzles[i] = lerpf(nozzles[i], lerpf(lerpf(80, 11, smoothstep(0, .85, dry)), 86, wet) * smoothstep(0, .4, turning), share)
		pressure[i] = lerpf(pressure[i], lerpf(62, 112, dry) * smoothstep(0, .8, turning)
			* (lerpf(.3, .6, clampf(condition * 2, 0, 1)) if fire else 1.0) * TRIM[i], share)
		hydraulic[i] = lerpf(hydraulic[i], 3000 * TRIM[i] * smoothstep(.1, .7, turning) * (.6 if fire else 1.0), share)
	rpm = maxf(core[0], core[1])
	ftit = maxf(egt[0], egt[1])
	oil = minf(pressure[0], pressure[1])
	nozzle = maxf(nozzles[0], nozzles[1])
	flow = supply[0] + supply[1]


## Pounds in each tank: 1 to 4 along the fuselage, then left and right wing.
func tanks() -> PackedFloat32Array:
	var held := PackedFloat32Array()
	var left := fuel
	# The two feed tanks in the middle run dry last, and the wings first.
	for i in [1, 2, 0, 3, 4, 5]:
		held.append(clampf(left, 0, CAPACITY * TANKS[i]))
		left -= held[-1]
	return PackedFloat32Array([held[2], held[0], held[1], held[3], (held[4] + held[5]) * .5, (held[4] + held[5]) * .5])


## Control surfaces in degrees, left and right; positive is trailing edge down, and
## leading edge down for the flaps in front.
func surfaces() -> Dictionary:
	var front := clampf(alpha * 1.3, 0, 34) if flaps < 5 else 12.0
	var trail := flaps + (clampf(alpha * .6, 0, 8) if flaps < 5 else 0.0)
	var droop := flaps * .75
	var pitch := -1.5 - 14 * stick.y
	return {
		"LEF": [front, front], "TEF": [trail, trail],
		"AIL": [droop + 20 * stick.x, droop - 20 * stick.x],
		"RUD": [4 * stick.x, 4 * stick.x],
		"STAB": [pitch + 5 * stick.x, pitch - 5 * stick.x]}


func _states() -> Dictionary:
	var states := {
		"FIRE L": false, "FIRE R": burning, "APU FIRE": false, "ENG FIRE": burning,
		"R BLEED": burning, "FCS": condition <= .6, "FCES": condition <= .45,
		"FCS HOT": condition <= .3, "AV AIR HOT": condition < 1, "CK ECS": condition <= .45,
		"BINGO": fuel < bingo, "FUEL LO": fuel < LOW_FUEL, "ALT LOW": _low, "SINK": _sink}
	for i in 2:
		var side: String = "LR"[i]
		states[side + " GEN"] = core[i] < GENERATOR
		states[side + " ENG"] = burning and i == 1
		states[side + " OIL PR"] = pressure[i] < 30
		states[side + " HYD"] = hydraulic[i] < 2000
	states["GEN TIE"] = states["L GEN"] != states["R GEN"]
	return states
