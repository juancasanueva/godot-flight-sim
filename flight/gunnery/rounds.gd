extends RefCounted
## Arcade tuning: barrel in model space, cadence, belt size and sound pitch.
const PROFILES := {
	"Falcon": [Vector3(-.94,.39,-2.62), 23, 480, 1.07],
	"Barak": [Vector3(-.97,.30,-2.65), 23, 480, 1.03],
	"Hornet": [Vector3(0,.82,-6.65), 24, 540, 1.12],
	"Eagle": [Vector3(1.48,.46,-2.36), 25, 600, .97],
	"Strike": [Vector3(1.54,.55,-2.38), 25, 600, .94],
	"Tomcat": [Vector3(-.67,.04,-6.3), 21, 660, .91],
	"Flanker": [Vector3(1.55,.59,-2.41), 14, 240, .84],
	"Fulcrum": [Vector3(-1.25,.51,-2.44), 15, 240, .86],
	"Flagon": [Vector3(-.32,-1.12,-.52), 20, 400, 1.16],
	"Warthog": [Vector3(-.057,.057,-8.25), 32, 1100, .66],
	"Raptor": [Vector3(1.48,.67,-2.95), 26, 480, 1.02],
	"Felon": [Vector3(1.69,.75,-2.82), 16, 260, .78],
	"Lightning": [Vector3(-1.12,1.02,-2.5), 19, 300, 1.21],
	"Widow": [Vector3(1.15,.84,-3.84), 25, 480, .99],
	"Kurnass": [Vector3(0,-.44,-8.72), 22, 630, 1.08],
	"Typhoon": [Vector3(1.13,.04,-1.62), 24, 240, 1.13],
	"Gripen": [Vector3(-.72,-.63,-1.88), 24, 240, 1.16],
	"Rafale": [Vector3(1.36,-.08,-.92), 34, 250, 1.05],
	"Mirage": [Vector3(-.32,-.50,-1.6), 30, 250, 1.1],
	"Fishbed": [Vector3(-.035,-.94,-2.58), 28, 200, 1.14],
}
const PAIRED := ["Flagon", "Mirage", "Fishbed"] # A second gun or barrel on the other side; they take turns.
const BELTS_PER_SORTIE := 10
const MUZZLE_SPEED := 870.0
const LIFE := 2.8
const RETAIN := 27.0 # 20s replay plus the longest impact mark.
const POOL := 1024 # Greater than peak cadence * RETAIN.

class Round:
	var time: float
	var stop: float
	var origin: Vector3
	var velocity: Vector3
	var port: Vector3
	var hit: Dictionary

	# Same closed-form path for live sweeps and fractional replay samples.
	func point(t: float) -> Vector3:
		if t >= stop and not hit.is_empty():
			return hit.position
		var age := clampf(t-time, 0, stop-time)
		return origin + velocity*((1.0-exp(-.085*age))/.085) + Vector3.DOWN*4.9*age*age

var pool: Array[Round] = []
var hits: Array[Dictionary] = []
var first := 0
var count := 0
var elapsed := 0.0
var next := 0.0
var ammo: int
var rate: int
var pitch: float
var muzzle: Vector3
var model: String

func _init() -> void:
	for i in POOL:
		pool.append(Round.new())

func reset(airframe: String) -> void:
	model = airframe
	var profile: Array = PROFILES[model]
	muzzle = profile[0]
	rate = profile[1]
	load_up()
	pitch = profile[3]
	elapsed = 0
	next = 0
	count = 0
	first = 0
	hits.clear()

func load_up() -> void:
	ammo = PROFILES[model][2] * BELTS_PER_SORTIE

func at_index(i: int) -> Round:
	return pool[i % POOL]

func latest() -> Round:
	return at_index(count-1) if count > first else null

func _emit(pose: Transform3D, speed: Vector3) -> void:
	var shot := at_index(count)
	shot.port = muzzle
	if model in PAIRED and count % 2:
		shot.port.x *= -1
	shot.origin = pose * shot.port - speed * (elapsed-next)
	shot.time = next
	shot.stop = next + LIFE
	shot.hit = {}
	var angle := count * 2.39996
	var spread := .002 * sqrt(fposmod(count * .754877, 1.0))
	var direction := Vector3(cos(angle)*spread, sin(angle)*spread, -1).normalized()
	shot.velocity = speed + pose.basis * direction * MUZZLE_SPEED
	count += 1
	ammo -= 1
	next += 1.0 / rate

func step(dt: float, pose: Transform3D, speed: Vector3, trigger: bool, trace: Callable, strike: Callable) -> void:
	var previous := elapsed
	elapsed += dt
	next = maxf(next, previous)
	while trigger and ammo > 0 and next < elapsed - .000001:
		_emit(pose, speed)
	while first < count and elapsed-at_index(first).time > RETAIN:
		first += 1
	while not hits.is_empty() and elapsed-hits[0].time > RETAIN:
		hits.pop_front()
	for i in range(count-1, first-1, -1):
		var shot := at_index(i)
		if previous - shot.time > LIFE:
			break
		if previous >= shot.stop or not shot.hit.is_empty():
			continue
		var start := maxf(previous, shot.time)
		var end := minf(elapsed, shot.stop)
		var hit: Dictionary = trace.call(shot.point(start), shot.point(end), start, end)
		if hit.is_empty():
			continue
		shot.stop = lerpf(start, end, hit.fraction)
		hit.time = shot.stop
		hit.velocity = shot.velocity * exp(-.085*(shot.stop-shot.time)) + Vector3.DOWN*9.8*(shot.stop-shot.time)
		if hit.has("target_id") and strike.call(hit.target_id, hit.time):
			hit.surface = "explosion"
		shot.hit = hit
		journal(hit)

# Hits stay in time order, whoever scored them.
func journal(hit: Dictionary) -> void:
	var slot := hits.size()
	while slot > 0 and hits[slot-1].time > hit.time:
		slot -= 1
	hits.insert(slot, hit)
