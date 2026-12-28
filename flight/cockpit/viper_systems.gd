extends RefCounted
## Engine, fuel, air data and warnings behind the F-16 gauges. Indications only:
## nothing here changes how the jet flies.
const FULL := 7160.0 # Pounds of internal fuel.
const RESERVE := 800.0 # The gauges never go below this, because running dry has no effect.
const BINGO := 1500.0
const MILITARY := .8 # Throttle position where the afterburner lights.
const HOLD := 8.0 # Seconds the master caution stays lit after a new fault.
const IDLE_RPM := 68.0
const ON_SPEED := Vector2(11, 15) # Degrees of angle of attack for an approach.

var rpm := 0.0
var ftit := 0.0 # Degrees Celsius.
var nozzle := 0.0 # Percent open.
var oil := 0.0 # PSI.
var flow := 0.0 # Pounds per hour.
var full := FULL
var reserve := RESERVE
var bingo := BINGO
var lift := 4.1 # Degrees that hold the jet level at 160 m/s.
var on_speed := ON_SPEED
var fuel := FULL
var alpha := 0.0 # Degrees.
var load := 1.0 # In g.
var mach := 0.0
var condition := 1.0 # Airframe left.
var burning := false
var struck := -INF # Last hit.
var faults := {} # Name of each lit lamp and since when.

var _clock := -INF
var _low := false
var _bracket := Vector2.ZERO # on_speed of the arcade model, while the other one flies.
var _sink := false


func reset() -> void:
	fuel = full
	faults.clear()
	_clock = -INF


## Terrain warnings come from the shared panel.
func warn(low: bool, sink: bool) -> void:
	_low = low
	_sink = sink


## `now` is the sortie clock. A gap in it is time spent outside the cockpit.
func step(plane: RefCounted, hull: RefCounted, now: float, dt: float, spool := 1.0) -> void:
	var fresh := _clock == -INF or now < _clock
	if fresh:
		reset()
	else:
		dt = maxf(dt, now - _clock)
	_clock = now
	condition = clampf(hull.condition(now) / 100, 0, 1) if hull else 1.0
	burning = hull != null and hull.burning(now)
	struck = hull.struck if hull else -INF
	_engine(plane.throttle, spool, 1.0 if fresh else 1 - exp(-dt / .9), now)
	fuel = maxf(reserve, fuel - flow * dt / 3600)
	_air(plane, 1.0 if fresh else 1 - exp(-dt / .12))
	_lamps(now)


func _engine(throttle: float, spool: float, share: float, now: float) -> void:
	var dry := clampf(throttle / MILITARY, 0, 1)
	var wet := clampf((throttle - MILITARY) / (1 - MILITARY), 0, 1)
	var turning := smoothstep(0, 1, spool)
	var rough := .8 * sin(now * 23) + .6 * sin(now * 37) if burning else 0.0
	rpm = lerpf(rpm, (lerpf(IDLE_RPM, 98, dry) + 4 * wet + 2 * rough) * turning, share)
	ftit = lerpf(ftit, (lerpf(430, 820, dry) + 90 * wet + (230 + 20 * rough if burning else 0.0)) * smoothstep(.15, .8, spool), share)
	nozzle = lerpf(nozzle, lerpf(lerpf(62, 9, smoothstep(0, .85, dry)), 96, wet), share)
	oil = lerpf(oil, .62 * rpm * lerpf(.3, 1, smoothstep(0, .7, condition)), share)
	flow = lerpf(flow, (lerpf(1050, 9200, pow(dry, 1.5)) + 33000 * wet) * smoothstep(.2, .9, spool), share)


func _air(plane: RefCounted, share: float) -> void:
	if plane.aero:
		_measure(plane.aero, share)
		return
	if _bracket != Vector2.ZERO:
		on_speed = _bracket
		_bracket = Vector2.ZERO
	var frame: Basis = plane.attitude()
	var felt := 1 / maxf(.2, cos(plane.roll))
	if plane.rate_flight:
		felt = (frame.transposed() * (Vector3.UP * 9.81)).y / 9.81 + plane.seat_acceleration.y / 9.81
	load = lerpf(load, clampf(felt, -4, 9.9), share)
	# Lift needs more angle when the jet is slow or pulls harder.
	# Without airflow the vane hangs level.
	var angle := clampf(lift * load * pow(160 / maxf(plane.speed, 60), 2), -5, 25) * smoothstep(20, 60, plane.speed)
	alpha = lerpf(alpha, angle, share)
	mach = plane.speed / (340.3 - .0041 * maxf(0, plane.position.y))


# The realistic model knows the angle and the load; the bracket for the approach moves
# to where this jet flies it.
func _measure(aero: RefCounted, share: float) -> void:
	load = lerpf(load, clampf(aero.load, -4, 9.9), share)
	alpha = lerpf(alpha, clampf(rad_to_deg(aero.alpha), -5, 60), share)
	mach = aero.mach
	if _bracket == Vector2.ZERO:
		_bracket = on_speed
		var half := (on_speed.y - on_speed.x) / 2
		on_speed = Vector2.ONE * aero.approach_alpha() + Vector2(-half, half)


func _lamps(now: float) -> void:
	var states := _states()
	for title: String in states:
		if not states[title]:
			faults.erase(title)
		elif not faults.has(title):
			faults[title] = now


# Every lamp of the aircraft and whether it should be lit.
func _states() -> Dictionary:
	return {
		"ENG FIRE": burning, "ENGINE": burning or condition <= .45, "HYD OIL": condition <= .4,
		"FLCS": condition <= .6, "FAULT": condition < 1, "FUEL LOW": fuel < bingo,
		"LOW": _low, "SINK": _sink}


func lit(title: String) -> bool:
	return faults.has(title)


func caution(now: float) -> bool:
	return faults.values().any(func(since: float) -> bool: return now - since < HOLD)


## Below 0 the approach is too fast, above 0 too slow.
func indexer() -> int:
	return int(alpha > on_speed.y) - int(alpha < on_speed.x)
