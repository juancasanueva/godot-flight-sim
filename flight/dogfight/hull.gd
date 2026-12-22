extends RefCounted
## Condition of the player's jet. Changes are logged on the sortie clock, so a replay
## shows the smoke and fire of each moment.
const FULL := 100.0
const FIRE_BELOW := 45.0
const BURN := 2.2 # Points lost per second of fire.
const IDLE := .15 # Throttle that starves an engine fire...
const STARVE := 3.0 # ...after this many seconds.
const DOOMED := 7.0 # Seconds between losing the jet and the explosion.

var health := FULL
var lost := INF
var times := PackedFloat64Array([0.0])
var levels := PackedFloat32Array([FULL])
var blazes: Array[PackedFloat64Array] = [] # Start and end of each engine fire; a Vector2 would round the clock.
var struck := -INF # Last hit, for the shake and the warning light.
var _idle := 0.0


func _log(now: float) -> void:
	times.append(now)
	levels.append(health)
	if health <= 0 and lost == INF:
		lost = now


func hit(amount: float, now: float) -> void:
	struck = now
	if lost < INF:
		return
	health = maxf(0, health - amount)
	_log(now)
	if health < FIRE_BELOW and not burning(now):
		blazes.append(PackedFloat64Array([now, INF]))
		_idle = 0


func advance(dt: float, throttle: float, now: float) -> void:
	if lost < INF or not burning(now):
		return
	_idle = _idle + dt if throttle < IDLE else 0.0
	if _idle >= STARVE:
		blazes[-1][1] = now
		return
	health = maxf(0, health - BURN * dt)
	_log(now)


# Highest throttle position the engine still reaches.
func power() -> float:
	return 0.0 if lost < INF else lerpf(.4, 1, smoothstep(0, 70, health))


# Share of the stick that still reaches the control surfaces.
func authority() -> float:
	return .25 if lost < INF else lerpf(.6, 1, smoothstep(0, 60, health))


func gone(now: float) -> bool:
	return now > lost + DOOMED


func condition(t: float) -> float:
	return levels[maxi(0, times.bsearch(t, false) - 1)]


func burning(t: float) -> bool:
	return blazes.any(func(b: PackedFloat64Array) -> bool: return t >= b[0] and t < b[1])
