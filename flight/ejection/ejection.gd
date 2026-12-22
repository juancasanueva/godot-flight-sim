extends Node3D
## The player's way out: hold the handle for a second, in any flight. The jet flies on
## empty until it hits something, on the same clock as everything else, so the replay
## shows the escape as it happened.
const Escape := preload("res://flight/ejection/escape.gd")
const Motion := preload("res://flight/motion.gd")
const Alarms := preload("res://flight/dogfight/alarms.gd")
const HOLD := 1.0
const GAP := .4 # The back seat leaves first.
const RESULT := 6.5 # Seconds before the result covers the view.
const REST := 6.0 # Seconds recorded after the landing.

var active := false
var start := INF
var wreck := INF # When the empty jet stopped existing.
var escapes: Array[Escape] = []
var _charge := 0.0
var _speed: Vector3
var _side := 1.0
var _crew: Array[Node3D] = [] # In the jet: front seat, back seat.
var _glass: Node3D
var _shard := MeshInstance3D.new()
var _shard_from: Transform3D
var _rider := Motion.new()
var _blast := AudioStreamPlayer.new()
var _snap := AudioStreamPlayer.new()


func _ready() -> void:
	for i in 2:
		var escape := Escape.new()
		add_child(escape)
		escapes.append(escape)
	add_child(_shard)
	_shard.hide()
	for player in [_blast, _snap]:
		add_child(player)
	var rng := RandomNumberGenerator.new()
	rng.seed = 12
	_blast.stream = Alarms.clip(1.6, false, func(t: float) -> float:
		return rng.randf_range(-1, 1) * (exp(-45 * t) + float(t > .28) * .8 * exp(-3.2 * (t - .28))))
	_snap.stream = Alarms.clip(.9, false, func(t: float) -> float:
		return rng.randf_range(-1, 1) * .5 * exp(-13 * t) + sin(TAU * 52 * t) * exp(-7 * t))
	_blast.volume_db = -4
	_snap.volume_db = -6


func clear() -> void:
	_charge = 0
	if not active:
		return
	active = false
	start = INF
	wreck = INF
	for part in _crew + [_glass]:
		if is_instance_valid(part): # The hangar may have replaced the jet.
			part.show()
	_crew.clear()
	_glass = null
	for escape in escapes:
		escape.clear()
	_shard.hide()
	_blast.stop()
	_snap.stop()


## Once per tick of flight, after the jet has moved.
func handle(game: Node, pulled: bool, velocity: Vector3, dt: float) -> void:
	if not pulled:
		_charge = 0
		return
	_charge += dt
	var steps := mini(5, floori(5 * _charge / HOLD) + 1)
	game.cinema.notice("EJECT    " + "■".repeat(steps) + "□".repeat(5 - steps))
	game.cinema.hint_time = .25
	if _charge >= HOLD:
		_leave(game, velocity)


func _leave(game: Node, velocity: Vector3) -> void:
	_charge = 0
	active = true
	start = game.cannon.rounds.elapsed
	wreck = INF
	_speed = velocity
	_side = signf(game.plane.roll + .01)
	game.state = game.CRASH
	game.cinema.tracking = false
	game.cinema.hint_time = 0
	game.cannon.release()
	game.missions.duel.quiet()
	if not game.formation.wingmen.jets.is_empty():
		game.formation.clear(game)
	var trim = game.effects.trim
	_crew.assign([trim.pilot])
	if trim.pilot.has_node("RearPilot"):
		_crew.append(trim.pilot.get_node("RearPilot"))
	var ground := func(p: Vector3) -> float: return maxf(0, game.bay.height_at(p.x, p.z))
	for i in _crew.size():
		var delay := GAP * (_crew.size() - 1 - i)
		var frame := _crew[i].global_transform
		frame.origin += velocity * delay
		escapes[i].launch(frame, velocity, start + delay, ground, game._contact, game.presentation.wind)
	_glass = game.jet.get_node_or_null(trim.airframe + "Canopy")
	if _glass:
		_shard.mesh = _glass.mesh
		_shard.material_override = _glass.material_override
		_shard_from = _glass.global_transform
	_blast.play()


## The empty jet: a machine without a pilot rolls, drops its nose and falls.
func step(game: Node, dt: float) -> void:
	var now: float = game.cannon.rounds.elapsed
	if now > _down() + REST and (wreck < INF or _speed == Vector3.ZERO):
		return
	var plane = game.plane
	if wreck == INF:
		_fall(game, dt)
	game.advance_combat(dt)
	game.cannon.advance(dt, game.jet.transform, _speed)
	game.cinema.record(plane, game)
	game.contrails.elapsed += dt
	var opened := escapes[0].start + Escape.OPEN + .5
	if now < opened and now + dt >= opened:
		_snap.play()
	if wreck == INF and _speed != Vector3.ZERO and not _parked(game) \
			and (game.clearance < 2 or game._contact(plane.position) or game.missions.exploded()):
		_explode(game, now + dt)


func _down() -> float:
	return maxf(escapes[0].landed, escapes[1].landed if _crew.size() > 1 else -INF)


func _parked(game: Node) -> bool:
	return game.runway.rolling or (not game.regional_city and game.deck.on_deck(game.plane.position))


func _fall(game: Node, dt: float) -> void:
	var plane = game.plane
	plane.throttle = move_toward(plane.throttle, .15, dt * .4)
	if _parked(game):
		_speed = _speed.move_toward(Vector3.ZERO, 9 * dt)
		_speed.y = 0
	else:
		var age: float = game.cannon.rounds.elapsed - start
		_speed.y -= 9.8 * (1 - .8 * exp(-.45 * age)) * dt
		_speed *= exp(-.035 * dt)
		var ahead := _speed.normalized()
		var goal := Basis.looking_at(ahead, plane.attitude().y if absf(ahead.y) > .95 else Vector3.UP)
		var frame: Basis = plane.attitude()
		frame = frame.slerp(goal * Basis(Vector3.BACK, frame.get_euler().z), 1 - exp(-dt * 1.2))
		plane.set_attitude((frame * Basis(Vector3.BACK, _side * minf(1.1, .25 * age) * dt)).orthonormalized())
	plane.position += _speed * dt
	plane.speed = _speed.length()
	game.place_jet()


func _explode(game: Node, now: float) -> void:
	wreck = now
	var p: Vector3 = game.plane.position
	if game.clearance < 2:
		p.y = maxf(0, game.bay.height_at(p.x, p.z))
	game.impact.ignite(p, game.plane.yaw, p.y == 0, game.presentation.wind, game.weather.night_amount)
	game.impact.sound.volume_db = -minf(26, p.distance_to(escapes[0].pose(now).origin) / 45)
	_speed = Vector3.ZERO


func present(game: Node, t: float) -> void:
	if not active:
		return
	for escape in escapes:
		escape.seek(t, game.weather.night_amount)
	for i in _crew.size():
		if is_instance_valid(_crew[i]):
			_crew[i].visible = t < escapes[i].start + Escape.IGNITE
	if t >= wreck:
		game.jet.hide()
	var age := t - start
	if is_instance_valid(_glass):
		_glass.visible = age < 0
	_shard.visible = _glass != null and age >= 0 and age < 9
	if _shard.visible:
		var slow := (1 - exp(-1.1 * age)) / 1.1
		_shard.transform = _shard_from * Transform3D(Basis(Vector3.RIGHT, 5 * age), Vector3.ZERO)
		_shard.position = _shard_from * Vector3(0, 0, 0) + _speed_at_start() * slow \
			+ _shard_from.basis.y * 14 * slow + Vector3.DOWN * 4 * age * age


func _speed_at_start() -> Vector3:
	return (escapes[0]._path[1] - escapes[0]._path[0]) / Escape.STEP


## Whom the replay and photo cameras follow.
func subject(jet: RefCounted, t: float) -> RefCounted:
	if not active or t < escapes[0].start + Escape.IGNITE:
		return jet
	var p := escapes[0].pose(t).origin
	var ahead := escapes[0].pose(t + .1).origin - p
	_rider.position = p
	_rider.speed = ahead.length() * 10
	if Vector2(ahead.x, ahead.z).length() > .02:
		_rider.yaw = atan2(-ahead.x, -ahead.z)
	return _rider


func frame(camera: Camera3D, bay: Node3D, t: float, orbit: Vector2) -> void:
	var age := t - start
	var pose := escapes[0].pose(t)
	var fill := escapes[0].opening(t)
	var travel := _speed_at_start()
	if Vector2(travel.x, travel.z).length() < 5:
		travel = -escapes[0].pose(start).basis.z
	# From behind the pilot, so the empty jet goes away into the picture.
	var heading := atan2(-travel.x, -travel.z) + .5 * smoothstep(0, 3, age) + .035 * age + orbit.x
	var arm := Basis(Vector3.UP, heading) * Basis(Vector3.RIGHT, -.12 - orbit.y)
	var focus := pose.origin + pose.basis.y * 3.4 * fill
	var reach := lerpf(lerpf(24, 9, smoothstep(0, .9, age)), 17, fill)
	camera.position = focus + arm.z * reach
	camera.position.y = maxf(camera.position.y, maxf(0, bay.height_at(camera.position.x, camera.position.z)) + 2)
	camera.near = .25
	camera.fov = 52
	camera.look_at(focus)
	var rough := exp(-2.2 * maxf(0, age - .3)) * float(age > .3) * .12
	camera.translate_object_local(Vector3(sin(88 * t), cos(71 * t), 0) * rough)


func over(now: float) -> bool:
	return now - start > RESULT


func title(now: float) -> String:
	if now < _down():
		return "Ejected safely"
	return "Safe in the water" if escapes[0].afloat else "Landed safely"
