extends "res://flight/gunnery/range.gd".Target
## An enemy fighter. It decides a few times a second, flies every tick and records
## its path, so shots and replays sample the same flight afterwards.
const Pilots := preload("res://flight/dogfight/pilots.gd")
const Arena := preload("res://flight/dogfight/arena.gd")
const Rounds := preload("res://flight/gunnery/rounds.gd")
const Envelope := preload("res://flight/airframe/envelope.gd")

## HOLD waits out of reach until called in; the rest is the fight.
enum { HOLD, HUNT, BREAK, EVADE, EXTEND }

const FLOOR := 170.0
const CEILING := 1130.0 # Leaves room to level off below the clouds, which start at 1,350 m.
const EDGE := 1600.0
const MUZZLE := 870.0
const SEPARATION := 130.0
const AIRBRAKE := 5.0 # Metres per second squared.
const PLAYER := AABB(Vector3(-5, -1.4, -7.5), Vector3(10, 3, 15))

var level: Pilots.Level
var envelope: Envelope # The limits of its type, while the player flies by those of the own jet; or null.
var lowest := FLOOR # Metres above the ground and above the sea this pilot keeps to.
var highest := CEILING
var mode := HOLD
var mode_time := 0.0
var speed := 210.0
var frame: Transform3D
var velocity := Vector3.FORWARD * 210
var wing := 1.0 # The side this pilot attacks from.
var turn_rate := 0.0
var rng := RandomNumberGenerator.new()
var born := 0.0 # When it came into the fight.
var impact := INF # When the wreck reaches the ground.
var times := PackedFloat64Array()
var track: Array[Transform3D] = []
var rounds := Rounds.new()
var missiles := 0
var decoys := 0
var locking := 0.0 # Seconds the player has been in this seeker.

var _wait := 0.0
var _side := 1.0
var _climb := 0.0
var _rolling := 1.0
var _warned := 0.0
var _urgent := false # Too close to the ground or the clouds.
var _burst := 0.0
var _rest := 0.0


func enlist(skill: Pilots.Level, start: Transform3D, seed: int) -> void:
	level = skill
	armor = skill.armor
	missiles = skill.missiles
	decoys = skill.decoys
	rounds.reset(skill.airframe)
	kind = 2 # An airborne target: the range's DRONE.
	frame = start
	station = start.origin
	velocity = -start.basis.z * speed
	rng.seed = seed
	wing = 1.0 if seed % 2 else -1.0
	times.append(0)
	track.append(start)


## Joins a sortie that is already under way.
func appear(now: float) -> void:
	born = now
	times.clear()
	track.clear()
	record(now)
	rounds.elapsed = now
	rounds.next = now


## Nobody will look at this flight again: only its end is left.
func forget() -> void:
	times = times.slice(-1)
	track = track.slice(-1)
	rounds = null


func nose() -> Vector3:
	return -frame.basis.z


func hurt() -> float:
	return hits.size() / float(armor)


func _choose(next: int) -> void:
	if next != mode:
		mode = next
		mode_time = 0


# A decision is only as fresh as the pilot's reactions allow.
func _decide(arena: Arena, incoming: bool) -> void:
	var offset := arena.position - frame.origin
	var distance := offset.length()
	var bearing := offset / maxf(distance, 1)
	var exposed := bearing.dot(-nose())
	var hunted := (arena.attitude.z).dot(bearing) # 1 with the player's nose on us.
	if not arena.alive:
		_choose(EXTEND)
	elif incoming:
		_choose(EVADE)
	elif mode == HOLD:
		return
	elif distance < 2300 and hunted > .87 and exposed > -.35:
		if mode != BREAK or mode_time > 3.4:
			# Reverse now and then: a steady turn is easy to shoot.
			_side = -_side if mode == BREAK else signf(frame.basis.x.dot(-bearing.cross(Vector3.UP)) + .001)
			_climb = rng.randf_range(-.5, .55)
			mode_time = 0
		_choose(BREAK)
	elif distance < 420 and bearing.dot(nose()) > .2:
		# Too close to shoot: fly through and come back.
		_side = -_side
		_choose(EXTEND)
	elif mode == EXTEND and (mode_time < 3.2 and distance < 2600):
		pass
	else:
		_choose(HUNT)


func _heading(arena: Arena, threat: Vector3) -> Vector3:
	var offset := arena.position - frame.origin
	var distance := offset.length()
	var bearing := offset / maxf(distance, 1)
	match mode:
		HOLD:
			# A wide racetrack around the station.
			var home := station - frame.origin
			home.y *= 4
			return (nose() + frame.basis.x * wing * .35 + home / 6000.0).normalized()
		BREAK:
			var across := bearing.cross(Vector3.UP).normalized() * _side
			return (across + Vector3.UP * _climb).normalized()
		EVADE:
			# Turn square to the missile, on the shorter side, and dive a little.
			var line := frame.origin.direction_to(threat)
			var beam := line.cross(Vector3.UP).normalized()
			if beam.dot(nose()) < 0:
				beam = -beam
			return (beam + Vector3.DOWN * .28).normalized()
		EXTEND:
			return (-bearing + bearing.cross(Vector3.UP) * _side * .5 + Vector3.UP * .22).normalized()
	if distance > 3600:
		# Bracket the player instead of queueing up behind the leader.
		var flank := bearing.cross(Vector3.UP).normalized() * wing * minf(900, distance * .13)
		return (arena.position + arena.velocity * minf(distance / 500, 6) + flank - frame.origin).normalized()
	if distance < level.gun_range * 1.7:
		return aim(arena)
	return (arena.position + arena.velocity * .6 - frame.origin).normalized()


# Where the barrel has to point for a round to meet the player.
func aim(arena: Arena) -> Vector3:
	var time := frame.origin.distance_to(arena.position) / MUZZLE
	var closing := arena.velocity - velocity
	return (arena.position + closing * time + Vector3.UP * 4.9 * time * time - frame.origin).normalized()


# Pilots fire short bursts once the lead is right; the error is theirs, not the gun's.
# Returns how many rounds struck the player, whose jet moved from before to after.
func shoot(arena: Arena, dt: float, before: Transform3D, after: Transform3D, trace: Callable) -> int:
	var solution := aim(arena)
	var distance := frame.origin.distance_to(arena.position)
	_rest -= dt
	var firing := mode == HUNT and destroyed == INF and arena.alive and _rest <= 0 \
		and distance < level.gun_range and nose().angle_to(solution) < .04
	if firing:
		_burst += dt
		if _burst >= level.burst:
			_burst = 0
			_rest = rng.randf_range(.7, 1.5)
	elif _burst > 0:
		_burst = 0
		_rest = .4
	var phase := arena.now * 1.7 + wing
	var error := (frame.basis.x * sin(phase) + frame.basis.y * cos(phase * 1.31)) * level.aim
	var barrel := frame
	if firing:
		barrel.basis = Basis.looking_at(solution + error, frame.basis.y)
	var struck := [0]
	var start := rounds.elapsed
	rounds.step(dt, barrel, velocity, firing, func(a: Vector3, b: Vector3, from: float, to: float) -> Dictionary:
		var p := before.interpolate_with(after, (from - start) / dt).affine_inverse() * a
		var q := before.interpolate_with(after, (to - start) / dt).affine_inverse() * b
		var contact = PLAYER.intersects_segment(p, q)
		if contact == null:
			return trace.call(a, b)
		struck[0] += 1
		var fraction: float = p.distance_to(contact) / maxf(p.distance_to(q), .001)
		return {"fraction": fraction, "position": a.lerp(b, fraction), "normal": Vector3.UP, "surface": "metal"},
		func(_id, _time): return false)
	return struck[0]


# Seconds of steady tracking before a launch. True when the missile should go.
func track_player(arena: Arena, dt: float) -> bool:
	var offset := arena.position - frame.origin
	var distance := offset.length()
	var seen := mode == HUNT and destroyed == INF and arena.alive and missiles > 0 \
		and distance > 700 and distance < 6500 and nose().angle_to(offset) < .42
	locking = maxf(0, locking + (dt if seen else -2 * dt))
	return seen and locking >= level.lock


func _pace(arena: Arena) -> float:
	var distance := frame.origin.distance_to(arena.position)
	match mode:
		HOLD: return 190
		BREAK: return 175
		EVADE: return 235
		EXTEND: return 300
	if distance > 3000:
		return 300
	return clampf(arena.velocity.length() + (distance - 480) * .045, 125, 300)


# The edge of the map, friends, the clouds, buildings and the ground outrank any tactic, in that order.
func _safe(arena: Arena, wish: Vector3) -> Vector3:
	var p := frame.origin
	var fence := arena.bounds.grow(-EDGE)
	var flat_position := Vector2(p.x, p.z)
	if not fence.has_point(flat_position):
		var home := (arena.bounds.get_center() - flat_position).normalized()
		wish = (Vector3(home.x, 0, home.y) * 1.6 + wish * .4).normalized()
	for friend in arena.flight:
		if friend == self or friend.destroyed < INF:
			continue
		var gap: Vector3 = p - friend.frame.origin
		if gap.length() < SEPARATION:
			wish += (gap / maxf(gap.length(), 1)) * .8 + Vector3.UP * .1 * wing
	wish = wish.normalized()
	_urgent = false
	for ahead in [0.0, 1.6, 3.2, 5.0]:
		var next: Vector3 = p + velocity * ahead
		if next.y < arena.height_at(next) + lowest or (ahead > 0 and arena.solid(next)):
			_urgent = true
			return _level(wish, .8 if ahead < 2 else (.6 if ahead < 4 else .45))
	# Level off before the ceiling: a steep climb takes seconds to stop.
	var rise := (highest - p.y - 3 * maxf(0, velocity.y)) / 450
	_urgent = rise < -.3 and velocity.y > 0
	# Do not chase the player into the ground: flatten dives early.
	var room := p.y - arena.height_at(p) - lowest
	return _level(wish, maxf(minf(wish.y, clampf(rise, -.5, .9)), -clampf(room / 900, 0, .9)))


# Head for a wish at this slope. The space between the ground and the clouds is too
# low for loops, so a pilot comes about sideways even when a loop is shorter.
func _level(wish: Vector3, slope: float) -> Vector3:
	var ahead := Vector3(velocity.x, 0, velocity.z).normalized()
	var flat := Vector3(wish.x, 0, wish.z)
	flat -= ahead * minf(0, flat.dot(ahead))
	if flat.length_squared() < .01:
		flat = ahead + ahead.cross(Vector3.UP) * _side
	return flat.normalized() * sqrt(1 - minf(1, slope * slope)) + Vector3.UP * slope


# Bank until the lift points where the nose has to go, then pull.
func _steer(wish: Vector3, dt: float) -> void:
	var forward := nose()
	var angle := forward.angle_to(wish)
	var pull := wish - forward * forward.dot(wish)
	if pull.length_squared() < .000001:
		pull = frame.basis.y if angle > 1 else Vector3.UP
	var needed := minf(angle * 2.4, .52)
	var lift := pull.normalized() * needed * speed + Vector3.UP * 9.81
	lift -= forward * lift.dot(forward)
	var up := frame.basis.y
	var roll := up.signed_angle_to(lift.normalized(), forward) if lift.length_squared() > .01 else 0.0
	# Rolling upside down, both ways are as short: finish the one that was started.
	if absf(roll) > 2.4:
		roll = absf(roll) * _rolling
	else:
		_rolling = 1.0 if roll >= 0 else -1.0
	var step := clampf(roll, -level.roll * dt, level.roll * dt)
	up = up.rotated(forward, step)
	# A shot-up jet turns worse.
	var limit := _tightest()
	if not _urgent:
		limit *= level.turn * (1 - .35 * hurt())
	var rate := minf(needed, limit) * maxf(0, cos(roll - step))
	# Close small errors with the rudder instead of rolling back and forth.
	turn_rate = minf(rate, angle / dt)
	var right := forward.cross(up).normalized()
	if angle < .05:
		forward = forward.slerp(wish, 1 - exp(-3 * dt))
	else:
		forward = forward.rotated(right, turn_rate * dt)
	frame.basis = Basis.looking_at(forward, up)


# The fastest turn that the jet can do, in radians per second: that of the player's jet.
func _tightest() -> float:
	if envelope:
		return minf(.6, envelope.load_at(speed, frame.origin.y) * 9.81 / maxf(speed, 1))
	return minf(.52, 84.0 / maxf(speed, 1))


# Thrust against drag, with the drag that the present turn costs.
func _power(pace: float, dt: float) -> void:
	var height := frame.origin.y
	var load := minf(maxf(1, turn_rate * speed / 9.81), envelope.load_at(speed, height))
	var weight := 9.81 * nose().y
	var most := envelope.surplus(speed, height, load, 1) - weight
	var least := envelope.surplus(speed, height, load, 0) - weight - AIRBRAKE
	speed = maxf(speed + clampf((pace - speed) * .8, least, most) * dt, 1.3 * envelope.stall(height))


func fly(arena: Arena, dt: float, threat := Vector3.INF) -> void:
	mode_time += dt
	_wait -= dt
	_warned = _warned + dt if threat.is_finite() else 0.0
	if _wait <= 0:
		_wait = level.reaction
		_decide(arena, _warned > level.reaction * .5)
	if mode == EVADE and not threat.is_finite():
		_choose(HUNT)
	var goal := threat if threat.is_finite() else arena.position
	_steer(_safe(arena, _heading(arena, goal)), dt)
	if envelope:
		_power(_pace(arena), dt)
	else:
		# Climbs and hard turns cost speed; the engine wins it back.
		var drag := 26.0 * turn_rate / .52 + 9.81 * nose().y
		var thrust := clampf((_pace(arena) - speed) * .8, -38, 34)
		speed = clampf(speed + (thrust - (drag if thrust > 0 else 0.0)) * dt, 105, 310)
	velocity = nose() * speed
	frame.origin += velocity * dt
	record(arena.now + dt)


func record(t: float) -> void:
	times.append(t)
	track.append(frame)


# Freeze the last heading and find where the wreck comes down.
func fall(arena: Arena) -> void:
	var p := frame.origin
	var age := 0.0
	while age < 40:
		age += .1
		var next := _wreck(p, age)
		if next.y <= arena.height_at(next):
			break
	impact = destroyed + age


func _wreck(p: Vector3, age: float) -> Vector3:
	var glide := (1 - exp(-.12 * age)) / .12
	return p + Vector3(velocity.x, 0, velocity.z) * glide + Vector3.UP * (velocity.y * glide - 4.4 * age * age)


func pose(t: float) -> Transform3D:
	var sample := clampf(t, 0, minf(destroyed, times[-1]))
	var i := times.bsearch(sample)
	var now := track[i]
	if i > 0:
		now = track[i - 1].interpolate_with(now, inverse_lerp(times[i - 1], times[i], sample))
	if t > destroyed:
		var age := minf(t, impact) - destroyed
		now.origin = _wreck(now.origin, age)
		# A flat spin with the nose dropping.
		now.basis = Basis(Vector3.UP, wing * age * age * .5) * now.basis
		now.basis *= Basis(Vector3.RIGHT, -.9 * smoothstep(0, 6, age)) * Basis(Vector3.BACK, wing * 1.7 * age)
	return now


func seek(t: float) -> void:
	if not rounds: # Forgotten.
		return
	super(t)
	visible = t >= born and t < impact
