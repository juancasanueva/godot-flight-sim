extends "res://flight/cockpit/viper_systems.gd"
## The R25-300 turbojet, the fuel and the hydraulics behind the MiG-21bis gauges, in litres, kgf/cm2
## and degrees Celsius. Indications only.
const INTERNAL := 2880.0 # Litres in the tanks of the fuselage and the wings.
const LAST := 450.0 # Left when ОСТАЛОСЬ 450 Л comes on.
const GROUPS := {"GROUP 1": .36, "GROUP 3": .72} # Used when the groups of tanks run dry.
const LOWEST := 120.0 # The gauge stays here, because running dry has no effect.
const FULL_PRESSURE := 208.0 # Of both hydraulic systems,
const WEAK := 165.0 # and their lamps come on below this.
const GENERATOR := 42.0 # Engine speed that brings the generators on line.
const OILED := 1.0 # МАСЛО comes on below this pressure.
const HOTTEST := 830.0
const STALLING := 25.0 # Angle of attack of the red lamps beside the windscreen.
const EMERGENCY := Vector2(.97, 4000) # Throttle of the second afterburner, and the height up to which it works.

var fan := 0.0 # Speed of the first shaft, percent; `rpm` is that of the second.
var hydraulic := [0.0, 0.0] # Main and booster system.
var hung := 0.0 # Litres that the tanks outside hold,
var outside := 0.0 # and what is left of them.
## The cockpit fills these in.
var wheels := 1.0 # Travel of the landing gear.
var parked := false
var braked := false
var carried := false # The wheels hold the jet up, on a runway or a deck.
var stick := Vector2.ZERO


func _init() -> void:
	full = INTERNAL
	fuel = full
	reserve = LOWEST
	bingo = LAST
	lift = 4.8
	on_speed = Vector2(10, 13)


func reset() -> void:
	super()
	outside = hung


## Full tanks outside, by what they hold together.
func hang(litres: float) -> void:
	if not is_equal_approx(litres, hung):
		hung = litres
		outside = litres


## They feed the engine first.
func step(plane: RefCounted, hull: RefCounted, now: float, dt: float, spool := 1.0) -> void:
	var before := fuel
	super(plane, hull, now, dt, spool)
	var drawn := clampf(before - fuel, 0, outside)
	fuel += drawn
	outside -= drawn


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
	var burns := smoothstep(.2, .8, spool)
	var rough := .8 * sin(now * 23) + .6 * sin(now * 37) if burning else 0.0
	rpm = lerpf(rpm, (lerpf(54, 99, pow(dry, .7)) + 2 * wet + rough) * turning, share)
	fan = lerpf(fan, (lerpf(34, 98, pow(dry, .85)) + 2 * wet + rough) * smoothstep(.1, 1, spool), share)
	ftit = lerpf(ftit, (lerpf(420, 700, dry) + 60 * wet + (150 + 20 * rough if burning else 0.0)) * burns, share)
	nozzle = lerpf(nozzle, lerpf(lerpf(85, 12, smoothstep(0, .85, dry)), 92, wet) * smoothstep(0, .4, spool), share)
	oil = lerpf(oil, lerpf(1.7, 3.6, dry) * smoothstep(0, .8, spool) * (.25 if burning else 1.0), share)
	flow = lerpf(flow, (lerpf(900, 8300, pow(dry, 1.5)) + 18500 * wet) * burns, share)
	for i in 2:
		var pump := smoothstep(.1 + i * .15, .7 + i * .1, spool)
		hydraulic[i] = lerpf(hydraulic[i], FULL_PRESSURE * pump * (.6 if i == 1 and burning else 1.0), share)


## The afterburner burns.
func reheat(throttle: float) -> bool:
	return throttle > MILITARY + .01 and rpm > 80


## Its second stage, which only works low down.
func second(throttle: float, altitude: float) -> bool:
	return reheat(throttle) and throttle >= EMERGENCY.x and altitude < EMERGENCY.y


## Whether a group of tanks has run dry; what is left feeds the engine.
func empty(group: String) -> bool:
	return fuel <= INTERNAL * (1 - GROUPS[group])


func _states() -> Dictionary:
	var stopped := rpm < GENERATOR
	return {
		"FIRE": burning, "FUEL LOW": fuel < LAST, "OIL": oil < OILED, "GEN DC": stopped, "GEN AC": stopped,
		"HYDRAULIC": hydraulic[0] < WEAK, "BOOSTER": hydraulic[1] < WEAK, "STALL": alpha > STALLING and not carried, "SINK": _sink}
