extends Node3D
## Dogfight: wave after wave of bandits in two pairs against the player, in any city, for
## as long as the player's jet lasts.
const Field := preload("res://flight/gunnery/range.gd")
const Cannon := preload("res://flight/gunnery/cannon.gd")
const Bandit := preload("res://flight/dogfight/bandit.gd")
const Arena := preload("res://flight/dogfight/arena.gd")
const Pilots := preload("res://flight/dogfight/pilots.gd")
const Fighter := preload("res://flight/missions/fighter.gd")
const Hull := preload("res://flight/dogfight/hull.gd")
const Threats := preload("res://flight/dogfight/threats.gd")
const Wake := preload("res://flight/dogfight/wake.gd")
const Decoys := preload("res://flight/dogfight/decoys.gd")
const Escape := preload("res://flight/ejection/escape.gd")
const Alarms := preload("res://flight/dogfight/alarms.gd")
const Flash := preload("res://flight/gunnery/flash.gd")
const World := preload("res://flight/gunnery/world.gd")
const COUNT := 4 # Bandits of a wave.
const LULL := 8.0 # Seconds between the last kill of a wave and the next one.
const ALTITUDE := 950.0 # The whole fight stays below the clouds.
const CONTACT := 7500.0 # Metres to the first pair.
const RESERVE := 11000.0 # To the second pair, and to both of the later waves.
const INLAND := 2000.0 # Metres from the edge of the map where they start.
const FLANK := .53 # Radians between the two pairs of a later wave,
const APART := 2000.0 # and the least metres.
const SPREAD := 260.0 # Metres from the middle of a pair to each of its jets.
const STOCK := 12 # Salvos of flares, and as many of chaff.
const RELOAD := .35 # Seconds between salvos.
const RAILS := 4 # Missiles of each kind.
enum { QUIET, LOCK, LAUNCH } # As in alarms.gd.
const GRACE := 9.0 # Seconds before the first enemy missile.
const SHELL := 6.0 # Damage of one cannon round.
const RAM := 13.0 # Two jets this close have collided.
const TAIL := Vector3(0, .2, 6.5)
const BAIL := .7 # Seconds before the pilot of a falling bandit gets out.
const SEAT := Vector3(0, .9, -4) # Roughly the cockpit, without the local models.
const JOIN := [100.0, 70.0, 45.0] # Seconds until the second pair comes anyway.

var arena := Arena.new()
var wave := 0
var bandits: Array[Bandit] = [] # The present wave,
var wrecks: Array[Bandit] = [] # and the one before it, for the smoke and the replay.
var skill := 0
var unlimited := false # The player's weapons and decoys never run out.
var seed := 0 # Tests fix it; a sortie draws its own.
var hull := Hull.new()
var threats := Threats.new()
var decoys := Decoys.new()
var alarms := Alarms.new()
var escapes: Array[Escape] = []
var flares := STOCK
var chaff := STOCK
var _gun: Cannon
var _wake := Wake.new()
var _flashes: Array[Flash] = []
var _before: Transform3D
var _lot := 0 # What the dice of this flight start from.
var _begun := 0.0 # When this wave came,
var _cleared := INF # and when its last bandit was shot down.
var _launched := 0.0
var _dispensed := -INF
var _answered := {} # Shots that a bandit already released decoys against.
var _throttle := 0.0
# The player's tail, for the smoke behind it.
var _times := PackedFloat64Array()
var _tails := PackedVector3Array()


func _ready() -> void:
	add_child(threats)
	add_child(decoys)
	add_child(alarms)
	add_child(_wake)
	_man(COUNT)
	hide()


# Muzzle flashes and ejection seats for so many bandits.
func _man(count: int) -> void:
	while escapes.size() < count:
		var flash := Flash.new()
		add_child(flash)
		_flashes.append(flash)
		var escape := Escape.new()
		add_child(escape)
		escapes.append(escape)


# Over the city's first starting point, facing somewhere with room to fight.
func _place(game: Node) -> Transform3D:
	var bounds: Rect2 = game.flight_bounds
	var origin: Vector3 = game.starts[0][0]
	var heading := -deg_to_rad(game.starts[0][1])
	var ahead := origin + Basis(Vector3.UP, heading) * Vector3(0, 0, -RESERVE)
	if not bounds.grow(-2500).has_point(Vector2(ahead.x, ahead.z)):
		var home := bounds.get_center() - Vector2(origin.x, origin.z)
		heading = atan2(-home.x, -home.y)
	origin.y = clampf(game.bay.height_at(origin.x, origin.z) + 400, ALTITUDE, Bandit.CEILING)
	return Transform3D(Basis(Vector3.UP, heading), origin)


func begin(game: Node, choice: int) -> void:
	skill = choice
	_gun = game.cannon
	var start := _place(game)
	game.plane.spawn(start.origin, -rad_to_deg(start.basis.get_euler().y))
	_gun.mode = Cannon.Weapon.LONG
	_gun.training.show()
	_gun.training.reset()
	_man(2 * COUNT)
	_fresh(game)
	_rearm()
	_gun.endless = unlimited
	wave = 1
	_begun = 0
	_cleared = INF
	_lot = seed if seed else randi_range(1, 1 << 20) * 4
	threats.rng.seed = _lot
	_recruit(game, _opening(start))
	for i in _flashes.size():
		_flashes[i].fit(bandits[i % COUNT].rounds) # Every wave has the same cannon.
		_flashes[i].material.set_shader_parameter("field", _gun.training.field)
	var roster: Array[Field.Target] = []
	roster.assign(bandits)
	_gun.training.deploy(roster)


# Where the first wave waits.
func _opening(start: Transform3D) -> Array[Transform3D]:
	var frames: Array[Transform3D] = []
	for i in COUNT:
		var side := 1.0 if i % 2 else -1.0
		var offset := Vector3(side * 260, 100 + 60 * side, -CONTACT)
		if i > 1:
			offset = Vector3(RESERVE * .5 + side * 200, 200, -RESERVE * .85)
		frames.append(Transform3D(start.basis.rotated(Vector3.UP, PI), _settle(start * offset)))
	return frames


# Where a later one comes from: ahead of the player, or wherever there is room.
func _inbound(game: Node) -> Array[Transform3D]:
	var frames: Array[Transform3D] = []
	var height := clampf(arena.height_at(arena.position) + 400, ALTITUDE, Bandit.CEILING)
	var first := _entry(game.plane.yaw)
	var second := _entry(game.plane.yaw - FLANK, first)
	for i in COUNT:
		var side := 1.0 if i % 2 else -1.0
		var middle := second if i > 1 else first
		var way := arena.position - middle
		var facing := Basis.looking_at(Vector3(way.x, 0, way.z))
		var at := middle + facing.x * side * SPREAD
		at.y = height + (200.0 if i > 1 else 100 + 60 * side)
		frames.append(Transform3D(facing, _settle(at)))
	return frames


# As close to this heading as the map, the mountains and the other pair allow.
func _entry(heading: float, taken := Vector3.INF) -> Vector3:
	var room := arena.bounds.grow(-INLAND)
	var ahead := Vector3(0, 0, -RESERVE)
	for i in 24:
		var turn := ceili(i * .5) * PI / 12 * (1 if i % 2 else -1)
		var at := arena.position + ahead.rotated(Vector3.UP, heading + turn)
		var wing := ahead.rotated(Vector3.UP, heading + turn).cross(Vector3.UP).normalized() * SPREAD
		if at.distance_to(taken) > APART and [at - wing, at + wing].all(func(p: Vector3) -> bool:
				return room.has_point(Vector2(p.x, p.z)) and arena.height_at(p) < Bandit.CEILING - 2 * Bandit.FLOOR):
			return at
	return arena.position + ahead.rotated(Vector3.UP, heading)


# Inside the map, below the clouds and above the ground.
func _settle(at: Vector3) -> Vector3:
	at.x = clampf(at.x, arena.bounds.position.x + INLAND, arena.bounds.end.x - INLAND)
	at.z = clampf(at.z, arena.bounds.position.y + INLAND, arena.bounds.end.y - INLAND)
	at.y = maxf(minf(at.y, Bandit.CEILING), arena.height_at(at) + 2 * Bandit.FLOOR)
	return at


# The bandits of one wave. Those of the last one lend their looks: loading them again
# would stop the fight for a moment.
func _recruit(game: Node, frames: Array[Transform3D]) -> void:
	var level := Pilots.LEVELS[skill]
	var _held := Fighter.keep(level.airframe) if bandits.is_empty() else null
	var jet := bandits[0].mesh if bandits else Fighter.mesh(level.airframe)
	var crew: Array[Bandit] = []
	for i in COUNT:
		var bandit := Bandit.new()
		bandit.enlist(level, frames[i], _lot + (wave - 1) * COUNT + i)
		if game.plane.aero:
			bandit.envelope = Bandit.Envelope.of(level.airframe)
		bandit.mesh = jet
		var pilot: Node3D
		if bandits:
			bandit.hull = bandits[i].hull
			bandit.set_surface_override_material(0, bandits[i].get_surface_override_material(0))
			pilot = bandits[i].get_node_or_null("Pilot")
			pilot = pilot.duplicate() if pilot else null
		else:
			pilot = Fighter.pilot(level.airframe)
		if pilot:
			bandit.add_child(pilot)
		bandit.set_meta("contact_name", Fighter.Aircraft.LABELS[level.airframe])
		if i < 2:
			bandit._choose(Bandit.HUNT)
		crew.append(bandit)
	bandits = crew
	arena.flight = bandits


# The next wave. Whoever fell in the one before the last is out of every replay by now.
func _muster(game: Node) -> void:
	var field := _gun.training
	for wreck in wrecks:
		field.dismiss(field.targets.find(wreck))
		wreck.forget()
	wrecks = bandits
	wave += 1
	_begun = arena.now
	_cleared = INF
	_launched = arena.now + GRACE
	_answered.clear()
	_recruit(game, _inbound(game))
	for bandit in bandits:
		bandit.appear(arena.now)
		field.enroll(bandit, false)
		_seat(bandit).clear()
	game.cinema.notice("Wave %d" % wave)


func _rearm() -> void:
	_gun.stock = {Cannon.Weapon.SHORT: RAILS, Cannon.Weapon.LONG: RAILS}
	_gun.rounds.load_up()
	flares = STOCK
	chaff = STOCK


## Waves that nobody is left of.
func cleared() -> int:
	return wave - int(bandits.any(func(b: Bandit) -> bool: return b.destroyed == INF))


# A whole jet with full dispensers and an empty sky.
func _fresh(game: Node) -> void:
	arena.bounds = game.flight_bounds
	arena.ground = game.bay.height_at
	arena.blocked = game._contact
	arena.alive = true
	hull = Hull.new()
	threats.reset()
	threats.prepare()
	decoys.reset()
	for escape in escapes:
		escape.clear()
	flares = STOCK
	chaff = STOCK
	_dispensed = -INF
	_answered.clear()
	_launched = GRACE
	_times.clear()
	_tails.clear()
	_before = Transform3D(game.plane.attitude(), game.plane.position)
	show()
	bandits = []
	wrecks = []


func clear() -> void:
	# The range owns and frees the aircraft.
	bandits = []
	wrecks = []
	arena.flight = []
	threats.reset()
	decoys.reset()
	for escape in escapes:
		escape.clear()
	quiet()
	hide()


# Loops must not outlive the flight they belong to: pause, menus, replay.
func quiet() -> void:
	alarms.quiet()
	for flash in _flashes:
		flash.sound.stop()


## Release one salvo; false while the dispenser reloads or is empty.
func dispense(kind: int) -> bool:
	var now := _gun.rounds.elapsed
	var left := flares if kind == Decoys.FLARE else chaff
	if left == 0 or now - _dispensed < RELOAD or hull.lost < INF:
		return false
	_dispensed = now
	if not unlimited:
		if kind == Decoys.FLARE:
			flares -= 1
		else:
			chaff -= 1
	alarms.pop()
	var salvo := decoys.release(kind, now, _before, arena.velocity)
	threats.tempt(salvo, arena, _throttle)
	return true


func warning() -> int:
	if not threats.incoming().is_empty():
		return LAUNCH
	for bandit in bandits:
		if bandit.destroyed == INF and bandit.locking > bandit.level.lock * .3:
			return LOCK
	return QUIET


# 0 with the nearest missile far away, 1 when it arrives.
func _urgency() -> float:
	var near := INF
	for shot in threats.incoming():
		near = minf(near, shot.place.distance_to(arena.position))
	return 1 - smoothstep(200, 2500, near)


# Damage reaches the controls before the flight step uses them.
func handle(plane: RefCounted, stick: Vector3) -> Vector3:
	plane.throttle = minf(plane.throttle, hull.power())
	stick *= hull.authority()
	if hull.lost < INF:
		stick += Vector3(.35 * signf(plane.roll + .01), -.4, 0) # Out of control: it rolls off and drops.
	return stick


func _look(game: Node, dt: float) -> void:
	var plane = game.plane
	arena.now = _gun.rounds.elapsed
	arena.velocity = (plane.position - arena.position) / dt if arena.now > 0 else -plane.attitude().z * plane.speed
	arena.position = plane.position
	arena.attitude = plane.attitude()


func advance(game: Node, dt: float) -> void:
	_look(game, dt)
	var first_pair_down := bandits[0].destroyed < INF and bandits[1].destroyed < INF
	var pose: Transform3D = game.jet.transform
	_times.append(arena.now + dt)
	_tails.append(pose * TAIL)
	var aboard: bool = not game.ejection.active
	arena.alive = hull.lost == INF and aboard
	for bandit in bandits:
		_shoot(game, bandit, dt, pose)
		if bandit.destroyed < INF:
			if bandit.impact == INF:
				bandit.fall(arena)
				_bail_out(bandit, game.presentation.wind)
			continue
		if bandit.mode == Bandit.HOLD and (first_pair_down or arena.now - _begun > JOIN[skill]):
			bandit._choose(Bandit.HUNT)
		bandit.fly(arena, dt, _defend(bandit))
		if bandit.track_player(arena, dt) and arena.now >= _launched:
			var level := bandit.level
			bandit.missiles -= 1
			bandit.locking = 0
			_launched = arena.now + level.pause
			threats.fire(bandit, bandit.frame.origin.distance_to(arena.position) < Threats.HEAT_RANGE.y, arena)
		if aboard and bandit.frame.origin.distance_to(arena.position) < RAM:
			_ram(bandit)
	threats.step(dt, _hurt)
	_throttle = game.plane.throttle
	hull.advance(dt, _throttle, arena.now + dt)
	_before = pose
	if arena.alive and hull.lost == INF:
		_waves(game)


# A new load of weapons after every wave; the damage stays.
func _waves(game: Node) -> void:
	if _cleared < INF:
		if arena.now > _cleared + LULL:
			_muster(game)
	elif bandits.all(func(b: Bandit) -> bool: return b.destroyed < INF):
		_cleared = arena.now
		_rearm()
		game.cinema.notice("Wave %d cleared%s" % [wave, "" if unlimited else "    /    Rearmed"])


# Where the player's missile is, for the pilot to turn against; a salvo may take it.
func _defend(bandit: Bandit) -> Vector3:
	var shot := _gun.missiles.inbound(bandit)
	if not shot:
		return Vector3.INF
	var level := bandit.level
	var aware := arena.now - shot.start - level.reaction * .6
	if aware > .3 and arena.now < shot.end - .2 and bandit.decoys > 0 and not _answered.has(shot):
		_answered[shot] = true
		bandit.decoys -= 1
		var kind: int = Decoys.FLARE if _gun.mode == Cannon.Weapon.SHORT else Decoys.CHAFF
		var salvo := decoys.release(kind, arena.now, bandit.frame, bandit.velocity)
		# A shot from far away, or at a jet that is already turning, is easier to shake.
		var odds := level.spoof * lerpf(.6, 1.35, smoothstep(1500, 6500, shot.origin.distance_to(bandit.frame.origin)))
		if bandit.rng.randf() < odds:
			shot.lure(arena.now, salvo.centre(shot.end))
	return shot.point(arena.now)


func _shoot(game: Node, bandit: Bandit, dt: float, pose: Transform3D) -> void:
	var known := bandit.rounds.hits.size()
	var struck := bandit.shoot(arena, dt, _before, pose,
		func(a: Vector3, b: Vector3) -> Dictionary: return World.trace(game, a, b))
	if struck:
		alarms.knock()
		hull.hit(SHELL * struck, arena.now + dt)
	# One journal draws every impact, but only the player's own hits mark the sight.
	for hit in bandit.rounds.hits.slice(mini(known, bandit.rounds.hits.size())):
		hit.enemy = true
		_gun.rounds.journal(hit)


func _hurt(amount: float, now: float) -> void:
	if arena.alive:
		alarms.knock()
	hull.hit(amount, now)


# Nobody gets out of a collision, or of a jet that is already at the ground.
func _bail_out(bandit: Bandit, wind: Vector3) -> void:
	var now := bandit.destroyed + BAIL
	if bandit.impact < now + .5:
		return
	var frame := bandit.pose(now)
	var velocity := (bandit.pose(now + .02).origin - frame.origin) / .02
	var pilot := bandit.get_node_or_null("Pilot") as Node3D
	_seat(bandit).launch(frame * Transform3D(Basis.IDENTITY, pilot.position if pilot else SEAT), velocity, now,
		arena.height_at, arena.solid, wind)


func _seat(bandit: Bandit) -> Escape:
	return escapes[_slot(bandits.find(bandit))]


# Two waves share the flashes and the seats, this one and the one before.
func _slot(i: int, ago := 0) -> int:
	return (wave - 1 - ago) % 2 * COUNT + i


func _ram(bandit: Bandit) -> void:
	hull.hit(Hull.FULL, arena.now)
	bandit.destroyed = arena.now
	bandit.fall(arena)


## Whether the jet has gone up with this weapon at all.
func carries(mode: int) -> bool:
	return mode != Cannon.Weapon.MAVERICK # Nothing on the ground to use it on.


## The jet blew up in the air.
func exploded() -> bool:
	return hull.gone(_gun.rounds.elapsed)


func _tail(t: float) -> Vector3:
	var i := clampi(_times.bsearch(t), 1, _times.size() - 1)
	return _tails[i - 1].lerp(_tails[i], clampf(inverse_lerp(_times[i - 1], _times[i], t), 0, 1))


func _state(t: float) -> Vector2:
	var smoke := smoothstep(80, 25, hull.condition(t))
	return Vector2(smoke, float(hull.burning(t) or t >= hull.lost))


func _bandit_tail(t: float, bandit: Bandit) -> Vector3:
	return bandit.pose(t) * TAIL


func _bandit_state(t: float, bandit: Bandit) -> Vector2:
	if t >= bandit.destroyed:
		return Vector2(1, 1) if t < bandit.impact else Vector2.ZERO
	var hurt := bandit.hits.bsearch(t, false) / float(bandit.armor)
	return Vector2(smoothstep(.15, .8, hurt), float(hurt >= .6))


func present(game: Node, t: float) -> void:
	var night: float = game.weather.night_amount
	var live: bool = game.state == game.FLYING and not game.cinema.photo and not game.cinema.replay
	threats.present(t, game.camera)
	decoys.present(t, night)
	_wake.begin(night)
	_own_trail(game, t)
	for i in bandits.size():
		_show(game, bandits[i], _slot(i), t, live)
	for i in wrecks.size():
		_show(game, wrecks[i], _slot(i, 1), t, live)
	_wake.finish()
	_feel(game, t, live)


func _show(game: Node, bandit: Bandit, slot: int, t: float, live: bool) -> void:
	var night: float = game.weather.night_amount
	escapes[slot].seek(t, night)
	if bandit.has_node("Pilot"):
		bandit.get_node("Pilot").visible = t < escapes[slot].start
	_flashes[slot].present(bandit.rounds, t, bandit.pose(t), game.camera, false, night, live)
	if not bandit.hits.is_empty() and t < bandit.impact + Wake.LIFE:
		_wake.trail(t, _bandit_tail.bind(bandit), _bandit_state.bind(bandit))


func _own_trail(game: Node, t: float) -> void:
	var whole: bool = game.state != game.CRASH or game.cinema.replay or game.ejection.active
	if _times.size() > 1 and hull.levels.size() > 1 and whole and t < game.ejection.wreck:
		_wake.trail(t, _tail, _state)


# Warning tones, and the knock of a hit.
func _feel(game: Node, t: float, live: bool) -> void:
	alarms.sound(warning() if live else QUIET, _urgency(), live and hull.burning(t))
	var shock := t - hull.struck
	if live and shock >= 0 and shock < .5 and not game.cinema.tracking:
		game.panel.jolt(game.camera, Vector3(sin(97 * t), cos(131 * t), 0) * .5 * (1 - shock * 2)
			* (.06 if game.instruments else 1.0))


func progress() -> int:
	return _gun.training.score(_gun.rounds.elapsed)


func marker() -> Vector3:
	var best := Vector3.INF
	for bandit in bandits:
		if bandit.destroyed == INF and (best == Vector3.INF
				or arena.position.distance_squared_to(bandit.frame.origin) < arena.position.distance_squared_to(best)):
			best = bandit.frame.origin
	return best
