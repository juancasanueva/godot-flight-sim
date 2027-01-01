extends RefCounted
## What each jet can do, for the realistic flight model: rounded public figures at a
## combat weight. Drag is solved from the top speeds, so those hold by construction.
const Air := preload("res://flight/air.gd")
const GRAVITY := 9.81
const MILITARY := .8 # Lever position where the afterburner lights, as on the gauges.
const HIGH := 11000.0 # Height of the highest Mach number.
const IDLE := .03

## mass t, wing m², dry and full thrust kN, top Mach at sea level and at height, ceiling m,
## load limit g, roll rate rad/s, best lift coefficient, its angle and the angle the controls
## allow (degrees), clean drag, drag due to lift, seconds the engine takes to answer.
const COLUMNS := ["mass", "wing", "dry", "wet", "low", "high", "ceiling", "g", "roll", "lift", "peak", "limit", "clean", "induced", "spool"]
const TABLE := {
	"Falcon": [12.0, 27.9, 76, 131, 1.2, 2.0, 15500, 9, 4.3, 1.7, 33, 25, .020, .125, 1.0],
	"Barak": [12.4, 27.9, 73, 128, 1.2, 2.0, 15500, 9, 4.2, 1.7, 33, 25, .021, .125, 1.1],
	"Hornet": [18.8, 46.5, 116, 196, 1.06, 1.7, 15200, 7.5, 3.2, 1.8, 36, 42, .022, .105, 1.2],
	"Eagle": [20.5, 56.5, 152, 262, 1.2, 2.4, 18000, 9, 3.3, 1.55, 32, 30, .021, .125, 1.1],
	"Strike": [21.8, 56.5, 158, 259, 1.2, 2.4, 18000, 9, 2.9, 1.55, 32, 30, .023, .125, 1.3],
	"Tomcat": [24.5, 54.5, 110, 186, 1.2, 2.3, 16200, 6.5, 2.4, 1.9, 28, 32, .020, .085, 1.9],
	"Flanker": [22.5, 62.0, 172, 284, 1.15, 2.25, 18000, 9, 3.4, 1.8, 33, 60, .021, .11, 1.3],
	"Fulcrum": [13.5, 38.0, 99, 163, 1.2, 2.25, 18000, 9, 2.8, 1.6, 30, 26, .022, .115, 1.3],
	"Flagon": [14.6, 36.6, 80, 140, 1.02, 2.1, 18100, 6.5, 2.4, 1.05, 22, 25, .019, .19, 1.9],
	"Warthog": [15.5, 47.0, 80, 80, .577, .62, 13700, 7.3, 1.9, 1.75, 19, 22, .036, .075, 2.0],
	"Raptor": [25.0, 78.0, 232, 312, 1.2, 2.25, 19800, 9, 3.6, 1.75, 35, 60, .018, .13, .9],
	"Felon": [25.0, 78.8, 186, 294, 1.15, 2.0, 20000, 9, 3.5, 1.75, 34, 60, .018, .13, 1.1],
	"Lightning": [18.5, 42.7, 125, 191, 1.06, 1.6, 15200, 9, 3.2, 1.75, 35, 48, .020, .13, 1.0],
	"Widow": [22.0, 88.0, 210, 302, 1.2, 2.2, 19800, 9, 3.3, 1.45, 33, 30, .016, .15, 1.0],
	"Kurnass": [18.0, 49.2, 106, 159, 1.15, 2.2, 18000, 7.5, 2.6, 1.25, 23, 28, .023, .145, 1.7],
	"Typhoon": [14.0, 51.2, 120, 180, 1.25, 2.0, 16800, 9, 4.3, 1.45, 32, 30, .019, .135, .9],
	"Mirage": [10.5, 41.0, 64, 95, 1.2, 2.2, 17000, 9, 4.5, 1.3, 31, 29, .017, .165, 1.2],
	"Rafale": [14.5, 45.7, 100, 150, 1.12, 1.8, 15300, 9, 4.6, 1.55, 32, 29, .021, .13, .9],
	"Fishbed": [7.9, 23.0, 40, 67, 1.06, 2.05, 17800, 7, 3.0, 1.12, 33, 28, .018, .20, 2.3],
	"Gripen": [9.0, 30.0, 54, 80, 1.15, 2.0, 15200, 9, 4.4, 1.5, 32, 27, .020, .135, 1.0],
}
const VECTORED := ["Flanker", "Raptor", "Felon"] # The nozzles steer when the air no longer does.
const CRUISERS := ["Raptor", "Widow", "Typhoon", "Felon", "Rafale"] # Supersonic without the afterburner.
const LOWEST := -3.0 # Load limit when pushing.
static var _known := {}

var mass: float # kg.
var wing: float
var dry: float # N.
var wet: float
var low: float
var high: float
var ceiling: float
var g: float
var roll: float
var lift: float
var peak: float # Radians.
var limit: float
var clean: float
var induced: float
var spool: float
var weight: float # N.
var vectored: bool
var cruiser: bool
var _drag: Array[Vector2] = [] # Mach number and drag coefficient.


static func of(model: String) -> RefCounted:
	if not _known.has(model):
		_known[model] = new(model if TABLE.has(model) else "Falcon")
	return _known[model]


func _init(model: String) -> void:
	for i in COLUMNS.size():
		set(COLUMNS[i], float(TABLE[model][i]))
	mass *= 1000
	dry *= 1000
	wet *= 1000
	peak = deg_to_rad(peak)
	limit = deg_to_rad(limit)
	weight = mass * GRAVITY
	vectored = model in VECTORED
	cruiser = model in CRUISERS
	var rise := minf(.86, low * .87)
	_drag = [Vector2(rise, clean), Vector2(maxf(minf(low, 1.08), rise + .05), _match(low, 0)),
		Vector2(low + .001, _match(low, 0)), Vector2(high, _match(high, HIGH if high > 1 else 6000.0))]


# The drag coefficient that leaves no thrust over at this speed.
func _match(mach: float, height: float) -> float:
	var push := pressure(mach, height)
	var level := weight / (push * wing)
	return thrust(1, mach, height) / (push * wing) - _bend(mach) * level * level


## Dynamic pressure in Pa.
static func pressure(mach: float, height: float) -> float:
	return .7 * Air.pressure(height) * mach * mach


func _clean(mach: float) -> float:
	if mach <= _drag[0].x:
		return _drag[0].y
	for i in range(1, _drag.size()):
		var a := _drag[i - 1]
		var b := _drag[i]
		if mach <= b.x:
			return lerpf(a.y, b.y, (mach - a.x) / (b.x - a.x))
	# Beyond the top speed, in a dive.
	return _drag[-1].y * (1 + 2.5 * (mach - high))


func _bend(mach: float) -> float:
	return induced * (1 + .9 * maxf(0, mach - .85))


## Best lift coefficient; flaps from 0 to 1.
func most(mach: float, flaps := 0.0) -> float:
	return lift * (1 + .2 * flaps) * lerpf(1, .42, smoothstep(.85, 2.1, mach))


## Lift coefficient at an angle of attack, also beyond the stall and backwards.
func lifting(angle: float, mach: float, flaps := 0.0) -> float:
	var best := most(mach, flaps)
	var share := absf(angle) / peak
	if share <= 1:
		return signf(angle) * best * (1.5 * share - .5 * share * share * share)
	return signf(angle) * lerpf(best, sin(2 * absf(angle)), smoothstep(1, 2, share))


## The angle of attack for a lift coefficient: the inverse of the line above up to the peak.
func angle_for(wanted: float, mach: float, flaps := 0.0) -> float:
	return 2 * peak * sin(asin(clampf(wanted / most(mach, flaps), -1, 1)) / 3)


func drag(coefficient: float, angle: float, mach: float, extra := 0.0) -> float:
	# The flow leaves the wing on the way to the stall: from there on, lift costs what it
	# costs a plate.
	var torn := smoothstep(.4, 1.0, absf(angle) / peak)
	return _clean(mach) + extra + lerpf(_bend(mach) * coefficient * coefficient, sin(absf(angle)) * maxf(absf(coefficient), 1.2 * sin(absf(angle))), torn)


## In N at a lever position, once the engine has caught up.
func thrust(lever: float, mach: float, height: float) -> float:
	# Thin air feeds the engine less, and speed rams it in again: most of all with the
	# afterburner, and hardly in the fan of a slow jet.
	var thin := Air.density(height) / Air.SEA_DENSITY
	var feed := pow(thin, .75) if height < Air.TROPOPAUSE else .4 * thin / .297
	var ram := 1 + .3 * pow(minf(mach, 2.2), 1.6)
	var cold := dry * lerpf(IDLE, 1, pow(clampf(lever / MILITARY, 0, 1), 2.2))
	if wet == dry:
		cold *= 1 - .35 * mach
	elif cruiser:
		cold *= ram
	var full := lerpf(cold, wet * ram, clampf((lever - MILITARY) / (1 - MILITARY), 0, 1)) if wet > dry else cold
	return full * feed * (1 - smoothstep(ceiling - 1500, ceiling + 1200, height))


## The load the wings can carry at this speed, in g, within every limit.
func load_at(speed: float, height: float, flaps := 0.0) -> float:
	var mach := speed / Air.sound(height)
	return minf(g, lifting(minf(limit, peak), mach, flaps) * pressure(mach, height) * wing / weight)


## Slowest level flight, with the flaps down.
func stall(height := 0.0) -> float:
	return sqrt(2 * weight / (Air.density(height) * wing * lifting(minf(limit, peak), .2, 1)))


## Acceleration along the path in m/s² with this much thrust and load.
func surplus(speed: float, height: float, load: float, lever := 1.0) -> float:
	var mach := speed / Air.sound(height)
	var push := pressure(mach, height) * wing
	var wanted := load * weight / push
	return (thrust(lever, mach, height) - drag(wanted, angle_for(wanted, mach), mach) * push) / mass
