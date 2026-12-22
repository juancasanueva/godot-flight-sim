extends Node3D
## Dogfight: four bandits in two pairs against the player, in any city.
const Field := preload("res://flight/gunnery/range.gd")
const Cannon := preload("res://flight/gunnery/cannon.gd")
const Bandit := preload("res://flight/dogfight/bandit.gd")
const Arena := preload("res://flight/dogfight/arena.gd")
const Pilots := preload("res://flight/dogfight/pilots.gd")
const Fighter := preload("res://flight/missions/fighter.gd")
const COUNT := 4
const ALTITUDE := 1500.0
const CONTACT := 7500.0 # Metres to the first pair.
const RESERVE := 11000.0
const JOIN := [100.0, 70.0, 45.0] # Seconds until the second pair comes anyway.

var arena := Arena.new()
var bandits: Array[Bandit] = []
var skill := 0
var seed := 0 # Tests fix it; a sortie draws its own.
var _gun: Cannon


# Over the city's first starting point, facing somewhere with room to fight.
func _place(game: Node) -> Transform3D:
	var bounds: Rect2 = game.flight_bounds
	var origin: Vector3 = game.starts[0][0]
	var heading := -deg_to_rad(game.starts[0][1])
	var ahead := origin + Basis(Vector3.UP, heading) * Vector3(0, 0, -RESERVE)
	if not bounds.grow(-2500).has_point(Vector2(ahead.x, ahead.z)):
		var home := bounds.get_center() - Vector2(origin.x, origin.z)
		heading = atan2(-home.x, -home.y)
	origin.y = maxf(ALTITUDE, game.bay.height_at(origin.x, origin.z) + 700)
	return Transform3D(Basis(Vector3.UP, heading), origin)


func begin(game: Node, choice: int) -> void:
	skill = choice
	_gun = game.cannon
	var start := _place(game)
	game.plane.spawn(start.origin, -rad_to_deg(start.basis.get_euler().y))
	_gun.mode = Cannon.Weapon.LONG
	_gun.training.show()
	_gun.training.reset()
	arena.bounds = game.flight_bounds
	arena.ground = game.bay.height_at
	arena.blocked = game._contact
	arena.alive = true
	bandits.clear()
	var level := Pilots.LEVELS[skill]
	var jet := Fighter.mesh(level.airframe)
	var draw := seed if seed else randi_range(1, 1 << 20) * 4
	for i in COUNT:
		var bandit := Bandit.new()
		var side := 1.0 if i % 2 else -1.0
		var offset := Vector3(side * 260, 250 + 60 * side, -CONTACT)
		if i > 1:
			offset = Vector3(RESERVE * .5 + side * 200, 500, -RESERVE * .85)
		var at := start * offset
		at.x = clampf(at.x, arena.bounds.position.x + 2000, arena.bounds.end.x - 2000)
		at.z = clampf(at.z, arena.bounds.position.y + 2000, arena.bounds.end.y - 2000)
		at.y = maxf(at.y, arena.height_at(at) + 600)
		bandit.enlist(level, Transform3D(start.basis.rotated(Vector3.UP, PI), at), draw + i)
		bandit.mesh = jet
		bandit.set_meta("contact_name", Fighter.Aircraft.LABELS[level.airframe])
		if i < 2:
			bandit._choose(Bandit.HUNT)
		bandits.append(bandit)
	arena.flight = bandits
	var roster: Array[Field.Target] = []
	roster.assign(bandits)
	_gun.training.deploy(roster)


func clear() -> void:
	# The range owns and frees the aircraft.
	bandits.clear()
	arena.flight = []


func _look(game: Node, dt: float) -> void:
	var plane = game.plane
	arena.now = _gun.rounds.elapsed
	arena.velocity = (plane.position - arena.position) / dt if arena.now > 0 else -plane.attitude().z * plane.speed
	arena.position = plane.position
	arena.attitude = plane.attitude()


func advance(game: Node, dt: float) -> void:
	_look(game, dt)
	var first_pair_down := bandits[0].destroyed < INF and bandits[1].destroyed < INF
	for bandit in bandits:
		if bandit.destroyed < INF:
			if bandit.impact == INF:
				bandit.fall(arena)
			continue
		if bandit.mode == Bandit.HOLD and (first_pair_down or arena.now > JOIN[skill]):
			bandit._choose(Bandit.HUNT)
		bandit.fly(arena, dt, _gun.missiles.threat(bandit, arena.now))


func progress() -> int:
	return _gun.training.score(_gun.rounds.elapsed)


func marker() -> Vector3:
	var best := Vector3.INF
	for bandit in bandits:
		if bandit.destroyed == INF and (best == Vector3.INF
				or arena.position.distance_squared_to(bandit.frame.origin) < arena.position.distance_squared_to(best)):
			best = bandit.frame.origin
	return best
