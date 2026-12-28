extends "res://flight/dogfight/bandit.gd"
## A jet of either side over the campaign. It takes off, follows the route of its flight,
## fights whoever it is given and lands again. In a fight it is a bandit like any other.
const Skies := preload("res://flight/campaign/skies.gd")
const Flash := preload("res://flight/gunnery/flash.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")

enum Duty { ROLL, ROUTE, FORM, LAND }

const REST := 2.0 # Height of the origin above the wheels.
const UNSTICK := 82.0
const ROLLING := 19.0 # Acceleration on the runway.
const GLIDE := 3200.0 # Metres before the threshold where the approach begins,
const SINK := .055 # and its slope.
const TOUCH := 160.0 # Metres behind the threshold where the wheels touch.
const FASTEST := 340.0
const ROOFS := 60.0 # Metres that it stays above the towers of a city.
const AHEAD := 5.0 # Seconds that it looks ahead for them,
const CLIFF := 12.0 # and for a mountain, which takes longer to climb.
const HILL := 60.0 # Metres. What is lower than that is no mountain.
const KEEP := 30.0 # Seconds of flight kept for the replay.

var side := 0
var flight := 0 # Id of its flight in the war.
var number := 0 # Its place in the formation.
var type := ""
var duty := Duty.ROUTE
var view := Arena.new() # What anybody sees who fights this jet.
var calm := Arena.new() # The same sky without the others, for flying in formation.
var foe: Arena # Whom it fights, or null,
var prey: Node3D # and the jet of that arena; null when it is the player.
var born := 0.0
var gone := INF # When it has landed or left the neighbourhood.
var lifted := -INF # When the wheels left the ground, for the gear.
var settled := INF # When they were back.
var wheels: Node3D
var flash: Flash
var rested := 0.0 # When it may launch again.
var told := false # The war knows that it is lost.
var ours := false # The player shot it down.
var slayer: Node3D # Who else did.
var spared := 0.0 # When it looks for a new opponent.
var _strip := PackedVector2Array() # Runway in use: both ends.
var _floor := 4.18
var _brakes := 0.0 # Seconds until they go.


func appear(now: float) -> void:
	born = now
	times.clear()
	track.clear()
	record(now)
	rounds.elapsed = now
	rounds.next = now
	see()


## Keeps what others see of this jet up to date.
func see() -> void:
	view.position = frame.origin
	view.velocity = velocity
	view.attitude = frame.basis
	view.alive = destroyed == INF and gone == INF


func here() -> bool:
	return destroyed == INF and gone == INF


func hunt(target: Arena, jet: Node3D) -> void:
	if foe == target:
		return
	foe = target
	prey = jet
	locking = 0
	if foe:
		_choose(HUNT)


# The highest roof on the next stretch, above the ground here. Looks ahead miss a slim tower,
# and see a mountain too late: whoever flies towards one climbs first.
func _safe(arena: Arena, wish: Vector3) -> Vector3:
	var low := lowest
	var from := Vector2(frame.origin.x, frame.origin.z)
	var way := Vector2(velocity.x, velocity.z)
	var ridge := Grounds.ridge(from, from + way * CLIFF)
	if frame.origin.y < ridge + low and ridge > arena.height_at(frame.origin) + HILL:
		_urgent = true
		return _level(wish, .8)
	var roof := Grounds.roof(from, from + way * AHEAD)
	if roof > 0:
		lowest = maxf(low, roof - arena.height_at(frame.origin) + ROOFS)
	var out := super(arena, wish)
	lowest = low
	return out


# -- Without an enemy -----------------------------------------------------------------

## Towards a point that itself moves on, at this pace.
func cruise(goal: Vector3, pace: float, now: float, dt: float) -> void:
	mode_time += dt
	var way := goal - frame.origin
	_steer(_safe(calm, way.normalized() if way.length_squared() > 1 else nose()), dt)
	if envelope:
		_power(pace, dt)
	else:
		var push := clampf((pace - speed) * .9, -30, 30)
		speed = clampf(speed + push * dt, 95, FASTEST)
	velocity = nose() * speed
	frame.origin += velocity * dt
	record(now + dt)


## In front of a runway, with the engine running.
func line_up(strip: PackedVector2Array, along: float, across: float, pavement: float, wait: float) -> void:
	duty = Duty.ROLL
	_strip = strip
	_floor = pavement + REST
	_brakes = wait
	var axis := strip[0].direction_to(strip[1])
	var at := strip[0] + axis * along + axis.orthogonal() * -across
	speed = 0
	frame = Transform3D(Basis(Vector3.UP, atan2(-axis.x, -axis.y)), Vector3(at.x, _floor, at.y))
	velocity = Vector3.ZERO


func roll(now: float, dt: float) -> void:
	_brakes -= dt
	if _brakes <= 0:
		speed = minf(speed + ROLLING * dt, 170)
		var up := smoothstep(UNSTICK - 6, UNSTICK + 14, speed) * .2
		var heading := frame.basis.get_euler().y
		frame.basis = Basis.from_euler(Vector3(up, heading, 0))
		velocity = nose() * speed
		if speed < UNSTICK:
			velocity.y = 0
		elif lifted == -INF:
			lifted = now
		frame.origin += velocity * dt
		if frame.origin.y > _floor + 110:
			duty = Duty.ROUTE
	record(now + dt)


## The way down: from anywhere near the approach onto the runway, until it stands still.
func land(now: float, dt: float) -> void:
	var axis := _strip[0].direction_to(_strip[1])
	var p := Vector2(frame.origin.x, frame.origin.z) - _strip[0]
	var along := p.dot(axis)
	var aside := axis.orthogonal().dot(p)
	var down := along > TOUCH
	speed = move_toward(speed, 0.0 if down else 76.0, (6.5 if down else 9.0) * dt)
	aside *= exp(-dt * .55)
	var height := _floor if down else maxf(_floor, move_toward(frame.origin.y, _floor + (TOUCH - along) * SINK, 14 * dt))
	along += speed * dt
	var at := _strip[0] + axis * along + axis.orthogonal() * aside
	var next := Vector3(at.x, height, at.y)
	velocity = (next - frame.origin) / dt
	frame.origin = next
	var goal := Basis.from_euler(Vector3(.03 if down else .06, atan2(-axis.x, -axis.y), 0))
	frame.basis = frame.basis.orthonormalized().slerp(goal, 1 - exp(-1.6 * dt))
	if along > -1400 and settled == INF:
		settled = now - 3 # The gear is down long before.
	if speed < .5:
		gone = now
	record(now + dt)


func approach(strip: PackedVector2Array, pavement: float) -> void:
	_strip = strip
	_floor = pavement + REST


## Where the way down begins.
func gate() -> Vector3:
	var axis := _strip[0].direction_to(_strip[1])
	var at := _strip[0] - axis * GLIDE
	return Vector3(at.x, _floor + (GLIDE + TOUCH) * SINK, at.y)


func begin_landing() -> void:
	duty = Duty.LAND
	foe = null
	prey = null


# -- History --------------------------------------------------------------------------

func record(t: float) -> void:
	super(t)
	if times.size() > 6000:
		var from := times.bsearch(t - KEEP)
		times = times.slice(from)
		track = track.slice(from)


func pose(t: float) -> Transform3D:
	return super(maxf(t, born))


func seek(t: float) -> void:
	super(t)
	visible = t >= born and t < minf(impact, gone)
	if wheels:
		wheels.visible = t < lifted + 2.5 or lifted == -INF and duty == Duty.ROLL or t > settled
