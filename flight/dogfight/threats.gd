extends "res://flight/gunnery/missiles.gd"
## Missiles fired at the player. These fly: a motor, a turn limit and a seeker, so
## they can be outrun, out-turned or decoyed. Each keeps its path for the replay.
const Arena := preload("res://flight/dogfight/arena.gd")
const Decoys := preload("res://flight/dogfight/decoys.gd")
const PACK := "res://models/local/russian_weapon_pack.glb"
const HEAT_RANGE := Vector2(700, 2600)
const RADAR_RANGE := Vector2(2600, 6500)
const TOP_SPEED := 750.0
const MOTOR := 3.5
const LIFETIME := 14.0
const TURN := 330.0 # Acceleration limit at top speed; it falls with dynamic pressure.
const FUSE := 12.0
const DAMAGE := Vector2(48, 24) # Direct hit to the edge of the blast.

static var _bodies := {}
var ear := Vector3.INF # Who hears the launches; the target unless it is set.
var rng := RandomNumberGenerator.new()


class Threat extends Shot:
	var heat: bool
	var agility := 1.0
	var place: Vector3
	var velocity: Vector3
	var goal: Vector3
	var goal_velocity: Vector3
	var blind := false # Lost the target for good.
	var fooled: Decoys.Salvo # What it chases instead of the jet.
	var times := PackedFloat64Array()
	var path := PackedVector3Array()
	var arena: Arena # The jet it was fired at.
	var victim: Callable # Takes the damage in place of the one given to step().
	var top := TOP_SPEED
	var thrust := 260.0
	var motor := MOTOR
	var turn := TURN
	var life := LIFETIME

	func destination(_t: float) -> Vector3:
		return path[-1]

	func point(t: float) -> Vector3:
		var i := clampi(times.bsearch(t), 1, times.size() - 1)
		if times.size() < 2:
			return place
		return path[i - 1].lerp(path[i], clampf(inverse_lerp(times[i - 1], times[i], t), 0, 1))

	func note(t: float) -> void:
		times.append(t)
		path.append(place)


## Load the models and the sound with the mission: the first launch must not stall the fight.
func prepare() -> void:
	if not sound.stream:
		sound.stream = _whoosh()
	if not _bodies.is_empty() or not ResourceLoader.exists(PACK):
		return
	var source := (load(PACK) as PackedScene).instantiate()
	for part: MeshInstance3D in source.find_children("*", "MeshInstance3D", true, false):
		_bodies[String(part.get_parent().name)] = part.mesh
	source.free()


func fire(bandit: Object, heat: bool, arena: Arena) -> Threat:
	var side := -1 if shots.size() % 2 else 1
	var shot := loose(bandit.frame * Vector3(4 * side, -1.4, 0), bandit.velocity + bandit.nose() * 25, heat, bandit.level.seeker, arena, _body(heat))
	shot.shooter = bandit as Node3D
	return shot


func loose(from: Vector3, velocity: Vector3, heat: bool, agility: float, arena: Arena, body: Node3D) -> Threat:
	var shot := Threat.new()
	shot.heat = heat
	shot.agility = agility
	shot.arena = arena
	shot.start = arena.now
	shot.end = INF
	shot.place = from
	shot.velocity = velocity
	shot.goal = arena.position
	shot.goal_velocity = arena.velocity
	shot.note(arena.now)
	if body:
		shot.model.add_child(body)
	shot.model.hide()
	add_child(shot.model)
	shots.append(shot)
	if is_inside_tree():
		sound.volume_db = -4 - linear_to_db(maxf(1, shot.place.distance_to(ear if ear.is_finite() else arena.position) / 250))
		sound.play()
	return shot


func _body(heat: bool) -> MeshInstance3D:
	var mesh: Mesh = _bodies.get("ru_r-73" if heat else "ru_r-77")
	if not mesh:
		return null
	var body := MeshInstance3D.new()
	body.mesh = mesh
	body.rotation.y = PI / 2
	body.scale = Vector3.ONE * .1
	return body


func incoming() -> Array:
	return shots.filter(func(shot: Threat) -> bool: return not shot.resolved and not shot.blind and not shot.fooled)


## Offer a fresh salvo to every seeker that can see it. Flares outshine a cool engine;
## chaff hides a jet that crosses the radar beam.
func tempt(salvo: Decoys.Salvo, arena: Arena, throttle: float) -> void:
	for shot: Threat in incoming():
		if shot.arena != arena:
			continue
		var line := arena.position - shot.place
		var distance := line.length()
		if distance > 3000:
			continue
		var chance := .03
		if shot.heat and salvo.kind == Decoys.FLARE:
			chance = lerpf(.58, .3, throttle)
		elif not shot.heat and salvo.kind == Decoys.CHAFF:
			var crossing := 1 - absf(arena.velocity.normalized().dot(line / maxf(distance, 1)))
			chance = lerpf(.16, .52, smoothstep(.1, .75, crossing))
		# Too early and the seeker sorts the decoy out; too late and it no longer matters.
		chance *= smoothstep(120, 350, distance) * (1 - .6 * smoothstep(1500, 3000, distance))
		if rng.randf() < chance / shot.agility:
			shot.fooled = salvo


## Fly every live missile through one tick; a detonation calls hurt(damage, time).
func step(dt: float, hurt: Callable) -> void:
	var clock := 0.0
	for shot: Threat in shots:
		var arena := shot.arena
		clock = maxf(clock, arena.now)
		if shot.resolved:
			continue
		var before := arena.position - arena.velocity * dt - shot.place
		_guide(shot, dt, arena)
		shot.place += shot.velocity * dt
		var now := arena.now + dt
		var after := arena.position - shot.place
		# Closest approach within the tick, not at its ends.
		var sweep := after - before
		var u := clampf(-before.dot(sweep) / maxf(sweep.length_squared(), .0001), 0, 1)
		var gap := (before + sweep * u).length()
		if shot.fooled and shot.place.distance_to(shot.fooled.centre(now)) < shot.velocity.length() * dt + FUSE:
			_end(shot, now, true)
		elif gap < FUSE and u < 1:
			now = arena.now + dt * u
			shot.place -= shot.velocity * dt * (1 - u)
			_end(shot, now, true)
			(shot.victim if shot.victim.is_valid() else hurt).call(lerpf(DAMAGE.x, DAMAGE.y, gap / FUSE), now)
		elif shot.place.y < arena.height_at(shot.place):
			_end(shot, now, true)
		elif now - shot.start > shot.life or (now - shot.start > shot.motor and shot.velocity.length() < 260):
			_end(shot, now, false)
		else:
			shot.note(now)
	while not shots.is_empty() and shots[0].resolved and clock - shots[0].end > Rounds.RETAIN:
		shots.pop_front().model.queue_free()


func _end(shot: Threat, now: float, burst: bool) -> void:
	shot.note(now)
	shot.end = now
	shot.resolved = true
	if burst:
		shot.burst = now


func _guide(shot: Threat, dt: float, arena: Arena) -> void:
	var speed := shot.velocity.length()
	var forward := shot.velocity / speed
	if shot.fooled:
		shot.goal_velocity = Vector3.ZERO
		shot.goal = shot.fooled.centre(arena.now)
	elif not shot.blind:
		shot.goal = arena.position
		shot.goal_velocity = arena.velocity
	else:
		shot.goal += shot.goal_velocity * dt
	var line := shot.goal - shot.place
	var pull := Vector3.ZERO
	if line.dot(forward) < 0:
		shot.blind = true # Flew past: the seeker never sees behind itself.
	elif not shot.blind:
		# Proportional navigation: turn with the line of sight.
		var spin := line.cross(shot.goal_velocity - shot.velocity) / line.length_squared()
		pull = spin.cross(forward) * speed * 4 + Vector3.UP * 9.81
		pull -= forward * pull.dot(forward)
		pull = pull.limit_length(shot.turn * shot.agility * minf(1, pow(speed / shot.top, 2)))
	if arena.now - shot.start < shot.motor:
		speed = minf(shot.top, speed + shot.thrust * dt)
	else:
		speed -= (62 * pow(speed / shot.top, 2) + pull.length() * .3) * dt
	shot.velocity = (shot.velocity + pull * dt).normalized() * speed

