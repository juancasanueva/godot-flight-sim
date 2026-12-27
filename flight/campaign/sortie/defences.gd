extends Node3D
## Missile batteries and anti-aircraft guns near the player. A battery needs its radar, a
## clear line of sight and a target above the clutter; terrain, low flight, chaff and a
## radar that is off all help against it.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Arena := preload("res://flight/dogfight/arena.gd")
const Bandit := preload("res://flight/dogfight/bandit.gd")
const Pilots := preload("res://flight/dogfight/pilots.gd")
const Threats := preload("res://flight/dogfight/threats.gd")
const Flash := preload("res://flight/gunnery/flash.gd")
const World := preload("res://flight/gunnery/world.gd")
const Pack := preload("res://flight/airframe/us_pack.gd")

const NEAR := 20000.0
const LOOKS := .3 # Seconds between two looks of one battery.
const SIGHT := 14 # Points tested along a line of sight.
const GUNS := 2300.0
const GUNNERS := 4
const SWITCH := [.0, .2, .4] # Chance that a crew sees an anti-radiation missile coming.
## Seconds to a launch and between launches, missiles in the air at once, top speed,
## seconds of motor, push, turn, seconds of life, from which vehicles.
const MISSILES := {
	"Long": [7.0, 10.0, 2, 1150.0, 8.5, 210.0, 250.0, 22.0, ["LongLauncher"]],
	"Medium": [5.5, 9.0, 2, 930.0, 6.5, 240.0, 270.0, 15.0, ["MediumLauncher"]],
	"Point": [3.6, 6.0, 2, 860.0, 3.2, 420.0, 290.0, 9.0, ["PointDefence"]],
	"Fleet": [5.5, 7.0, 3, 950.0, 7.0, 230.0, 270.0, 16.0, ["Warship"]],
	"Patriot": [6.5, 10.0, 2, 1150.0, 8.5, 210.0, 250.0, 22.0, ["PatriotLauncher"]],
	"Avenger": [4.0, 6.0, 2, 780.0, 3.2, 380.0, 280.0, 9.0, ["Avenger"]],
}
const NERVES := [1.5, 1.0, .75] # Of the crews, by skill.

var war: RefCounted
var game: Node
var ground: Node3D
var traffic: Node3D
var player: Arena
var threats: Threats # At the player,
var crossfire: Threats # and at everybody else.
var posts := {} # Id of a battery -> its post.
var gunners: Array[Gunner] = []
var rng := RandomNumberGenerator.new()


class Post:
	var target: Arena
	var jet: Node3D # Null when it is the player.
	var lock := 0.0
	var wait := 0.0
	var next := 0.0 # Its next look.
	var away: Array = [] # Missiles in the air.


## A gun with somebody who aims it, in the clothes of a bandit that cannot fly.
class Gunner extends Bandit:
	var stand: Node3D
	var flash := Flash.new()

	func _init() -> void:
		fire.free() # A gunner is no target of its own.
		glow.free()

	func man(gun: Node3D, skill: int) -> void:
		stand = gun
		level = Pilots.Level.new({"airframe": "Hornet", "aim": [.021, .015, .011][skill], "burst": .9, "gun_range": GUNS, "armor": 3})
		mode = HUNT
		velocity = Vector3.ZERO


func begin(owner: Node, campaign: RefCounted, own: Arena) -> void:
	game = owner
	war = campaign
	player = own
	posts.clear()
	rng.seed = war.rng.seed + int(war.clock)
	if gunners.is_empty():
		for i in GUNNERS:
			var gunner := Gunner.new()
			gunner.add_child(gunner.flash)
			gunner.flash.top_level = true
			add_child(gunner)
			gunners.append(gunner)
	for gunner in gunners:
		gunner.stand = null
		gunner.rounds.reset("Hornet")
		gunner.flash.fit(gunner.rounds)
		gunner.flash.material.set_shader_parameter("field", game.cannon.training.field)


## Whether a battery has a radar on the player: the seconds until a launch are running.
func tracking() -> bool:
	for id in posts:
		var post: Post = posts[id]
		if post.target == player and post.lock > .4:
			return true
	return false


func advance(now: float, dt: float, before: Transform3D, after: Transform3D) -> int:
	var at := Vector2(player.position.x, player.position.z)
	for battery in war.batteries:
		if not MISSILES.has(battery.kind) or battery.spot.distance_to(at) > NEAR:
			posts.erase(battery.id)
			continue
		if not posts.has(battery.id):
			posts[battery.id] = Post.new()
			posts[battery.id].next = now + rng.randf() * LOOKS
		_serve(battery, posts[battery.id], now, dt)
	return _shoot(now, dt, before, after)


# -- Missiles -------------------------------------------------------------------------

func _serve(battery: Pieces.Battery, post: Post, now: float, dt: float) -> void:
	post.wait -= dt
	if now >= post.next:
		post.next = now + LOOKS
		var before := post.target
		_search(battery, post)
		if post.target != before:
			post.lock = 0
	post.away = post.away.filter(func(shot) -> bool: return not shot.resolved)
	if post.target == null:
		post.lock = 0
		return
	post.lock += dt
	var sort: Array = MISSILES[battery.kind]
	var nerves: float = NERVES[war.skill] if battery.side == Theatre.RED else 1.0
	if post.lock > sort[0] * nerves and post.wait <= 0 and post.away.size() < sort[2]:
		_fire(battery, post, sort)
		post.wait = sort[1] * nerves


func _search(battery: Pieces.Battery, post: Post) -> void:
	post.target = null
	post.jet = null
	var reach: float = war.reach(battery)
	if reach == 0:
		return
	var eye := _eye(battery)
	if not eye.is_finite():
		return
	var near := INF
	var candidates: Array = traffic.enemies(battery.side)
	if battery.side == Theatre.RED and player.alive:
		candidates = candidates + [null]
	for jet in candidates:
		var arena: Arena = jet.view if jet else player
		var type: String = jet.type if jet else game.effects.trim.airframe
		var far := eye.distance_to(arena.position) / (1 - .65 * Skies.hidden(type))
		if far > reach or far > near:
			continue
		var low: float = Roster.DEFENCES[battery.kind].floor
		if arena.position.y - arena.height_at(arena.position) < low or not clear(eye, arena.position):
			continue
		near = far
		post.target = arena
		post.jet = jet


# Where its radar looks from; the vehicle itself, when it stands here.
func _eye(battery: Pieces.Battery) -> Vector3:
	var radar: String = Roster.DEFENCES[battery.kind].radar
	var stand = ground.crew(battery.id, [radar])
	if stand:
		return stand.transform.origin + Vector3.UP * (24 if radar == "Warship" else 6)
	if ground.units.has(battery.id) and not ground._queued(battery.id):
		return Vector3.INF
	return Vector3(battery.spot.x, maxf(0, game.bay.height_at(battery.spot.x, battery.spot.y)) + 6, battery.spot.y)


## No hill in between.
func clear(from: Vector3, to: Vector3) -> bool:
	for i in range(1, SIGHT):
		var p := from.lerp(to, float(i) / SIGHT)
		if p.y > 780: # Nothing around the Bay but one summit is higher.
			return true
		if game.bay.height_at(p.x, p.z) > p.y:
			return false
	return true


func _fire(battery: Pieces.Battery, post: Post, sort: Array) -> void:
	var stand = null
	var rails: Array = ground.units.get(battery.id, []).filter(func(s): return s.destroyed == INF and s.model in sort[8])
	if rails:
		stand = rails[rng.randi_range(0, rails.size() - 1)]
	elif ground.units.has(battery.id):
		return # A radar without launchers.
	var from := _eye(battery)
	if stand:
		from = stand.transform.origin + Vector3.UP * (9 if battery.kind == "Fleet" else 4)
	var goal := post.target.position - from
	var heat: bool = battery.kind == "Avenger"
	var up := 1.4 if sort[3] > 900 else .55
	var way := (goal.normalized() + Vector3.UP * up).normalized()
	var agility: float = lerpf(.8, 1.15, war.skill / 2.0) if battery.side == Theatre.RED else 1.0
	var pool := threats if post.jet == null else crossfire
	var shot := pool.loose(from, way * 90, heat, agility, post.target, _body(battery.kind, pool, heat))
	shot.top = sort[3]
	shot.motor = sort[4]
	shot.thrust = sort[5]
	shot.turn = sort[6]
	shot.life = sort[7]
	if post.jet:
		shot.victim = traffic.hurt.bind(post.jet, null, Roster.DEFENCES[battery.kind].title)
	post.away.append(shot)
	battery.rounds -= 1
	battery.last = war.clock


static func _body(kind: String, pool: Threats, heat: bool) -> Node3D:
	var body := pool._body(heat)
	if body and kind in ["Long", "Patriot", "Medium", "Fleet"]:
		body.scale *= 1.7
	return body


## A missile that hunts radars is on its way to this battery: a good crew switches off.
func alarm(id: int) -> bool:
	var battery: Pieces.Battery = war.unit(id)
	if battery == null or rng.randf() >= SWITCH[war.skill]:
		return false
	battery.ready = war.clock + 100
	return true


# -- Guns -----------------------------------------------------------------------------

# The nearest guns shoot at the player. Returns how many shells have hit.
func _shoot(now: float, dt: float, before: Transform3D, after: Transform3D) -> int:
	if Engine.get_physics_frames() % 30 == 0:
		_man_guns()
	var hits := 0
	var trace := func(a: Vector3, b: Vector3) -> Dictionary: return World.trace(game, a, b)
	for gunner in gunners:
		var loaded: bool = gunner.stand != null and gunner.stand.destroyed == INF
		gunner.rounds.elapsed = now
		if gunner.stand == null and gunner.rounds.count == gunner.rounds.first:
			continue
		if gunner.stand:
			gunner.frame.origin = gunner.stand.transform.origin + Vector3.UP * 3
		var way := gunner.aim(player)
		if loaded and player.alive:
			gunner.frame.basis = Basis.looking_at(way, Vector3.UP if absf(way.y) < .98 else Vector3.RIGHT)
			gunner.stand.aim(atan2(-way.x, -way.z))
		gunner.mode = Bandit.HUNT if loaded and way.y > .02 else Bandit.HOLD
		hits += gunner.shoot(player, dt, before, after, trace)
	return hits


func _man_guns() -> void:
	var guns: Array = ground.about(player.position, GUNS + 500, Theatre.BLUE).filter(func(s): return s.model in ["Flak", "PointDefence"])
	for gunner in gunners:
		if gunner.stand and (gunner.stand not in guns or gunner.stand.destroyed < INF):
			gunner.stand = null
		if gunner.stand:
			guns.erase(gunner.stand)
	for gunner in gunners:
		if gunner.stand == null and guns and clear(guns[0].transform.origin + Vector3.UP * 3, player.position):
			gunner.man(guns.pop_front(), war.skill)


func present(t: float, camera: Camera3D, night: float, live: bool) -> void:
	for gunner in gunners:
		if gunner.rounds.count > gunner.rounds.first:
			gunner.flash.present(gunner.rounds, t, gunner.frame, camera, false, night, live)


func quiet() -> void:
	for gunner in gunners:
		gunner.flash.sound.stop()
