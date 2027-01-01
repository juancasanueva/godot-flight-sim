extends "res://flight/dogfight/duel.gd"
## One flight of the campaign, flown by the player. The war goes on around it: whoever and
## whatever comes near leaves its tables and stands, drives, flies and shoots here.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Intel := preload("res://flight/campaign/intel.gd")
const Missiles := preload("res://flight/gunnery/missiles.gd")
const Airman := preload("res://flight/campaign/sortie/airman.gd")
const Stand := preload("res://flight/campaign/sortie/stand.gd")
const Traffic := preload("res://flight/campaign/sortie/traffic.gd")
const Ground := preload("res://flight/campaign/sortie/ground.gd")
const Defences := preload("res://flight/campaign/sortie/defences.gd")
const Jets := preload("res://flight/campaign/sortie/jets.gd")
const Fires := preload("res://flight/campaign/sortie/fires.gd")
const Models := preload("res://flight/campaign/sortie/models.gd")
const Guide := preload("res://flight/campaign/sortie/guide.gd")
const Task := Roster.Task

const TRAILS := 4 # Smoking jets drawn at once.
const PAUSE := 9.0 # Seconds between two missiles of the same AI pilot at another one.
const LAST := 5.0 # Seconds on the ground before the sortie is over.
## Weapons against the ground, by the name the armourers use.
static var STORES := {
	"AGM-65": _store("AGM65", "AGM-65", 7, .15, [Field.TANK, Field.SHIP, Field.RADAR, Field.STRUCTURE], 900),
	"AGM-88": _store("AGM88", "AGM-88", 14, .2, [Field.RADAR], 1100),
	"GBU-24": _store("GBU24", "GBU-24", 8, .17, [Field.STRUCTURE, Field.RADAR, Field.TANK, Field.SHIP], 330),
	"AASM": _store("GBU24", "AASM", 10, .16, [Field.STRUCTURE, Field.RADAR, Field.TANK, Field.SHIP], 700),
	"Exocet": _store("AGM88", "Exocet", 14, .2, [Field.SHIP], 1000),
	# Unguided: he must come close, into the reach of the guns.
	"FAB-500": _store("GBU24", "FAB-500", 4, .15, [Field.STRUCTURE, Field.RADAR, Field.TANK, Field.SHIP], 300),
	"S-24": _store("AGM65", "S-24", 3, .14, [Field.TANK, Field.SHIP, Field.RADAR, Field.STRUCTURE], 600),
	"Kh-29": _store("AGM65", "Kh-29", 7, .15, [Field.TANK, Field.SHIP, Field.RADAR, Field.STRUCTURE], 800),
	"Kh-31P": _store("AGM88", "Kh-31P", 14, .2, [Field.RADAR], 1100),
	"KAB-500": _store("GBU24", "KAB-500", 8, .17, [Field.STRUCTURE, Field.RADAR, Field.TANK, Field.SHIP], 330),
	"Kh-31A": _store("AGM88", "Kh-31A", 14, .2, [Field.SHIP], 1100),
}

var war: War
var mine: Pieces.Flight
var guide := Guide.new()
var traffic := Traffic.new()
var ground := Ground.new()
var defences := Defences.new()
var looks := Jets.new()
var fires := Fires.new()
var crossfire := Threats.new() # Missiles at anybody but the player.
var barrage := Missiles.new() # Weapons of the others against the ground.
var kills: Array[Dictionary] = [] # Of the player, in the air: time, title, friend.
var log: Array[Dictionary] = []
var began := 0.0 # On the clock of the war.
var stopped := 0.0 # Seconds that the jet stands on the ground again.
var home := "" # Where.
var answer := "" # What the wingmen say to the last command: a line of flight/radio.
var _warm := false
var _second := 0.0
var _heard := 0 # Entries of the diary already passed on, as war.told counts them.
var _loaded := {} # Weapon -> how many at the take-off.


static func _store(code: String, label: String, km: int, ring: float, kinds: Array, speed: float) -> Missiles.Profile:
	var out := Missiles.Profile.new(code, label, km, ring, kinds)
	out.speed = speed
	return out


func _ready() -> void:
	super()
	for part: Node3D in [crossfire, barrage, looks, ground, traffic, defences, fires]:
		add_child(part)
	barrage.allied = true
	ground.looks = looks
	ground.fires = fires
	traffic.looks = looks
	traffic.ground = ground
	defences.ground = ground
	defences.traffic = traffic
	defences.threats = threats
	defences.crossfire = crossfire


## The flight to fly and the seat in it, before the game starts it.
func prepare(campaign: War, flight: int, seat: int) -> void:
	war = campaign
	mine = war.flight(flight)
	mine.seat = seat


## Everything that flies in this war, to be read while the player looks at the map.
func order(campaign: War) -> void:
	var types := {}
	for squadron in campaign.squadrons:
		if squadron.base != War.AWAY:
			types[squadron.type] = true
	looks.order(types.keys())


## Call it every frame while the player looks at the map: then the start takes no time.
func warm(game: Node) -> void:
	if looks.prepare(game) or Models.prepare(1) or _warm:
		return
	_warm = true
	threats.prepare()
	crossfire.prepare()


## The route of the game it starts from.
func route(game: Node) -> int:
	var base: int = war.squadron(mine.squadron).base
	if base < 0:
		return game.LAUNCH
	var code: String = Theatre.PLACES[base].code
	if code == "KSFO":
		return 5
	return game.REGIONAL + 2 * game.regional_fields.find_custom(func(f: Dictionary) -> bool: return f.code == code)


func begin(game: Node, _choice: int) -> void:
	skill = war.skill
	_gun = game.cannon
	var start := route(game)
	if start == game.LAUNCH:
		game.deck.start(game.plane, false)
	else:
		game.runway.start(game.plane, false, -1 if start == 5 else (start - game.REGIONAL) / 2)
	var field := _gun.training
	field.show()
	field.reset()
	var nobody: Array[Field.Target] = []
	field.deploy(nobody)
	if fires.get_child_count() == 0:
		fires.setup(field._standard[0].fire, field.field)
	_fresh(game)
	crossfire.reset()
	crossfire.prepare()
	barrage.reset()
	fires.clear()
	ground.clear()
	traffic.clear()
	kills.clear()
	log.clear()
	stopped = 0
	home = ""
	_second = 0
	_heard = war.told
	began = war.clock
	_look(game, 1)
	arena.velocity = Vector3.ZERO
	threats.rng.seed = seed if seed else randi()
	crossfire.rng.seed = threats.rng.seed + 1
	mine.live = true
	if mine.status < Skies.OUT:
		Skies.depart(war, mine)
	_arm(game)
	guide.begin(self)
	ground.wanted = guide.wants
	ground.begin(game, war)
	traffic.begin(game, war, arena)
	defences.begin(game, war, arena)
	var strip := PackedVector2Array()
	if start != game.LAUNCH:
		var runway = game.runway
		strip = PackedVector2Array([runway.threshold, runway.threshold + runway.axis * 1800])
	traffic.escort(mine, strip, 0)
	game.weather.cycling = false
	game.weather.set_hour(game.weather.solar_clock(war.daytime()))
	game.sync_lights()
	note("%s: %s" % [mine.title, war.package(mine.package).title])


func _arm(game: Node) -> void:
	_gun.stock = {Cannon.Weapon.SHORT: 0, Cannon.Weapon.LONG: 0, Cannon.Weapon.MAVERICK: 0}
	var slot := 0
	for row in mine.stores:
		if STORES.has(row[0]):
			_gun.carry(STORES[row[0]])
			_gun.stock[Cannon.Weapon.MAVERICK] = row[1]
		elif row[0] != "Camera pod":
			var mode: int = [Cannon.Weapon.SHORT, Cannon.Weapon.LONG][mini(slot, 1)]
			_gun.stock[mode] = row[1]
			_gun.profile(mode).name = row[0] # As in the briefing.
			slot += 1
	_loaded = _gun.stock.duplicate()
	_gun.mode = Cannon.Weapon.SAFE


func carries(mode: int) -> bool:
	return _loaded.get(mode, 0) > 0


## What the flight is out for, in a few words.
func task() -> String:
	return war.package(mine.package).title


func clear() -> void:
	super()
	for shots in [crossfire, barrage]:
		shots.reset()
	fires.clear()
	ground.clear()
	traffic.clear()
	guide.clear()
	if _gun:
		_gun.training.reset()


func quiet() -> void:
	super()
	defences.quiet()
	for jet in traffic.jets:
		if is_instance_valid(jet) and jet.flash:
			jet.flash.sound.stop()


# -- One tick -------------------------------------------------------------------------

func advance(game: Node, dt: float) -> void:
	_look(game, dt)
	var now := arena.now
	var pose: Transform3D = game.jet.transform
	_times.append(now + dt)
	_tails.append(pose * TAIL)
	var aboard: bool = not game.ejection.active
	arena.alive = hull.lost == INF and aboard and game.state == game.FLYING
	threats.ear = arena.position
	crossfire.ear = arena.position
	_march(now, dt)
	var there := traffic.flying()
	bandits.assign(there.filter(func(j: Airman) -> bool: return j.foe == arena))
	arena.flight = there
	for jet in traffic.jets:
		_fly(game, jet, now, dt, pose)
	traffic.think(now)
	var shells := defences.advance(now, dt, _before, pose)
	if shells:
		alarms.knock()
		hull.hit(SHELL * shells, now + dt)
	for gunner in defences.gunners:
		_journal(gunner)
	threats.step(dt, _hurt)
	crossfire.step(dt, func(_amount: float, _now: float) -> void: pass)
	barrage.advance(_gun.rounds, _gun.training)
	ground.advance(now, arena.position)
	_answer(now)
	_throttle = game.plane.throttle
	hull.advance(dt, _throttle, now + dt)
	_before = pose
	guide.advance(game, now, dt)
	_ashore(game, dt)


# The war runs on with the sortie; every second somebody may come or go.
func _march(now: float, dt: float) -> void:
	var before := war.clock
	war.advance(dt)
	if war.clock > before:
		ground.tick(now, arena.position)
		_listen()
	_second -= dt
	if _second > 0:
		return
	_second = 1.0
	mine.at = Vector2(arena.position.x, arena.position.z)
	mine.height = arena.position.y
	traffic.tick(now)
	for jet: Airman in traffic.jets:
		if jet.number == 0 or not traffic.jets.any(func(j: Airman) -> bool: return j.flight == jet.flight and j.number < jet.number and j.here()):
			var flight: Pieces.Flight = war.flight(jet.flight)
			if flight and flight != mine and jet.here():
				flight.at = Vector2(jet.frame.origin.x, jet.frame.origin.z)
				flight.height = jet.frame.origin.y
				_progress(flight, jet, now)


# What a flight that is here does by the clock of its route.
func _progress(flight: Pieces.Flight, leader: Airman, now: float) -> void:
	var time := traffic.clock()
	if flight.status != Skies.OUT:
		return
	if flight.task == Task.INTERCEPT:
		var prey: Pieces.Flight = war.flight(war.package(flight.package).target) if war.package(flight.package) else null
		if leader.foe == null and (prey == null or not prey.status in [Skies.OUT, Skies.BACK] or time > flight.on + 900):
			Skies.turn_home(war, flight)
		return
	if time >= flight.on and not flight.done:
		flight.done = true
		_strike(flight, now)
	if time >= flight.on + flight.stay and leader.foe == null:
		flight.status = Skies.BACK


# The tables say what the flight hits; here its bombs fall.
func _strike(flight: Pieces.Flight, now: float) -> void:
	var crew: Array = traffic.crews.get(flight.id, []).filter(func(j: Airman) -> bool: return j.here())
	var standing := {}
	for stand in ground.about(Vector3(flight.at.x, 0, flight.at.y), 9000, flight.side):
		standing[stand] = stand.work.health if stand.place >= 0 else 1.0
	var counts := {}
	for unit in war.battalions + war.batteries:
		if unit.side != flight.side:
			counts[unit.id] = unit.vehicles.duplicate()
	Skies.work(war, flight)
	var holes := {} # Where a runway is hit -> how often.
	var shooter := 0
	var store: Missiles.Profile = STORES["AGM-65" if flight.side == Theatre.BLUE else "Kh-29"]
	for row in flight.stores:
		store = STORES.get(row[0], store)
	for stand: Stand in standing:
		var lost := false
		if stand.model == "Runway":
			if not holes.has(stand.work.at):
				holes[stand.work.at] = ceili((standing[stand] - stand.work.health) / Ground.STRIP - .3)
			lost = holes[stand.work.at] > 0
			holes[stand.work.at] -= 1
		elif stand.place >= 0:
			lost = stand.work.health <= 0
		elif stand.unit and counts.has(stand.unit):
			var unit: Pieces.Unit = war.unit(stand.unit)
			var left: int = 0 if unit == null else Array(unit.vehicles).count(stand.model)
			var had := Array(counts[stand.unit]).count(stand.model)
			lost = left < had
			if lost:
				counts[stand.unit].remove_at(counts[stand.unit].find(stand.model))
		if not lost or crew.is_empty():
			continue
		var jet: Airman = crew[shooter % crew.size()]
		shooter += 1
		if stand.kind in store.kinds and barrage.launch(stand, now, jet.frame, store):
			barrage.shots[-1].shooter = jet
			stand.told = true
			stand.ours = false


# -- The others in the air ------------------------------------------------------------

func _fly(game: Node, jet: Airman, now: float, dt: float, pose: Transform3D) -> void:
	if jet.gone < INF:
		return
	jet.view.now = now
	jet.calm.now = now
	jet.view.flight = arena.flight
	jet.rounds.elapsed = now
	if jet.destroyed < INF:
		if jet.impact == INF:
			if not jet.told: # The player, or a stray shell.
				jet.ours = true
				kills.append({"time": now, "title": jet.get_meta("contact_name"), "friend": jet.side == Theatre.BLUE})
				note("%s shot down" % jet.get_meta("contact_name"))
				war.squadron(mine.squadron).kills += int(jet.side == Theatre.RED)
				mine.kills += int(jet.side == Theatre.RED)
				traffic.down(jet, now, null, "%s near %s" % [mine.title, Theatre.name_near(Vector2(jet.frame.origin.x, jet.frame.origin.z))])
			jet.fall(jet.view)
			_bail_out(jet, game.presentation.wind)
			if game.bay.height_at(jet.pose(jet.impact).origin.x, jet.pose(jet.impact).origin.z) > 0:
				fires.light(jet.pose(jet.impact).origin, jet.impact, 600, false)
		elif now > jet.impact + 25:
			traffic.leave(jet, now)
		return
	var before := jet.frame
	var threat := _threat(jet, now)
	if jet.duty in [Airman.Duty.ROLL, Airman.Duty.LAND] or (jet.foe == null and not threat.is_finite()):
		traffic.steer(jet, now, dt)
	else:
		jet.lowest = 170
		var target := jet.foe if jet.foe else jet.view
		jet.fly(target, dt, threat)
		if jet.foe:
			_fight(game, jet, now, dt, pose)
	jet.see()
	jet.view.now = now + dt
	if jet.foe == arena and arena.alive and jet.frame.origin.distance_to(arena.position) < RAM:
		_ram(jet)
		traffic.down(jet, now, null, "a collision")
	jet.set_meta("before", before)


func _fight(game: Node, jet: Airman, now: float, dt: float, pose: Transform3D) -> void:
	var trace := func(a: Vector3, b: Vector3) -> Dictionary: return World.trace(game, a, b)
	if jet.prey == null:
		_shoot(game, jet, dt, pose)
		if jet.track_player(arena, dt) and now >= _launched:
			jet.missiles -= 1
			jet.locking = 0
			_launched = now + jet.level.pause
			threats.fire(jet, jet.frame.origin.distance_to(arena.position) < Threats.HEAT_RANGE.y, arena)
		return
	var prey := jet.prey as Airman
	var known := jet.rounds.hits.size()
	var struck := jet.shoot(jet.foe, dt, prey.get_meta("before", prey.frame), prey.frame, trace)
	_journal(jet, known)
	for i in struck:
		if prey.here():
			prey.hits.append(now)
			if prey.hits.size() >= prey.armor:
				traffic.down(prey, now, jet, _credit(jet))
	if jet.track_player(jet.foe, dt) and now >= jet.rested:
		jet.missiles -= 1
		jet.locking = 0
		jet.rested = now + PAUSE
		var shot := crossfire.fire(jet, jet.frame.origin.distance_to(prey.frame.origin) < Threats.HEAT_RANGE.y, prey.view)
		shot.victim = traffic.hurt.bind(prey, jet, _credit(jet))


func _credit(jet: Airman) -> String:
	var flight: Pieces.Flight = war.flight(jet.flight)
	return "%s near %s" % [flight.title if flight else "a fighter", Theatre.name_near(Vector2(jet.frame.origin.x, jet.frame.origin.z))]


# Impacts of everybody's shells go into the one journal that is drawn.
func _journal(shooter: Bandit, from := -1) -> void:
	var hits := shooter.rounds.hits
	if from < 0:
		from = shooter.get_meta("noted", 0)
	for hit in hits.slice(mini(from, hits.size())):
		hit.enemy = true
		_gun.rounds.journal(hit)
	shooter.set_meta("noted", hits.size())


# The missile a jet has to turn against: the player's, a fighter's or a battery's. Close
# ones are answered with decoys.
func _threat(jet: Airman, now: float) -> Vector3:
	if jet.side == Theatre.RED:
		var ours := _defend(jet)
		if ours.is_finite():
			return ours
	var near := INF
	var out := Vector3.INF
	for shot in crossfire.shots:
		if shot.resolved or shot.blind or shot.fooled or shot.arena != jet.view:
			continue
		var far: float = shot.place.distance_to(jet.frame.origin)
		if far < near:
			near = far
			out = shot.place
		if far < 1500 and jet.decoys > 0 and not _answered.has(shot):
			_answered[shot] = true
			jet.decoys -= 1
			crossfire.tempt(decoys.release(Decoys.FLARE if shot.heat else Decoys.CHAFF, now, jet.frame, jet.velocity), jet.view, .5)
	return out if near < 5000 else Vector3.INF


func _seat(_bandit: Bandit) -> Escape:
	var best := escapes[0]
	for escape in escapes:
		if escape.start == INF:
			return escape
		if escape.start < best.start:
			best = escape
	best.clear()
	return best


# -- The player -----------------------------------------------------------------------

func warning() -> int:
	if not threats.incoming().is_empty():
		return LAUNCH
	for bandit in bandits:
		if is_instance_valid(bandit) and bandit.destroyed == INF and bandit.locking > bandit.level.lock * .3:
			return LOCK
	return LOCK if defences.tracking() else QUIET


# A crew that is under attack from a radar hunter may switch off in time.
func _answer(now: float) -> void:
	for shot in _gun.missiles.shots:
		if shot.resolved or _answered.has(shot) or not shot.target is Stand or now < shot.end - 3:
			continue
		_answered[shot] = true
		if shot.target.destroyed < INF: # Nobody is left there to switch anything off.
			continue
		if _gun.missile and _gun.missile.homes and shot.target.unit and defences.alarm(shot.target.unit):
			var known: bool = _gun.missiles.shots.any(func(other: Missiles.Shot) -> bool:
				return other.target == shot.target and other.lured < INF and not other.resolved)
			shot.lure(now, shot.target.station + Vector3(30, 0, 18))
			if not known: # Once for a salvo.
				note("%s has switched off its radar" % shot.target.get_meta("contact_name"))


## Commands to the wingmen: the comma sends them at the target, the full stop calls them back.
func command(attack: bool) -> String:
	var mates := traffic.mates.filter(func(j: Airman) -> bool: return j.here())
	answer = ""
	if mates.is_empty():
		return "No wingmen"
	if not attack:
		traffic.cover = not traffic.cover if traffic.orders == null else traffic.cover
		traffic.orders = null
		for jet in mates:
			jet.hunt(null, null)
		answer = "cover" if traffic.cover else "form"
		return "Wingmen    /    Cover me" if traffic.cover else "Wingmen    /    Stay in formation"
	var id: int = _gun.sight.targets.locked
	var target: Field.Target = _gun.training.targets[id] if id >= 0 else null
	if target is Airman:
		traffic.orders = target.view
		for jet in mates:
			jet.hunt(target.view, target)
		answer = "attack"
		return "Wingmen    /    Attack %s" % target.get_meta("contact_name")
	if target is Stand:
		var store := _gun.profile(Cannon.Weapon.MAVERICK)
		var aims: Array = ground.about(target.station, 900, Theatre.BLUE).filter(func(s: Stand) -> bool: return s.kind in store.kinds and not barrage.pending(s))
		var sent := 0
		for jet in mates:
			if jet.has_meta("bombs") and jet.get_meta("bombs") <= 0 or aims.is_empty() \
					or jet.frame.origin.distance_to(target.station) > store.reach:
				continue
			jet.set_meta("bombs", jet.get_meta("bombs", _gun.stock.get(Cannon.Weapon.MAVERICK, 2) if _gun.stock.get(Cannon.Weapon.MAVERICK, 0) else 2) - 1)
			if barrage.launch(aims.pop_front(), _gun.rounds.elapsed, jet.frame, store):
				barrage.shots[-1].shooter = jet
			sent += 1
		answer = "bomb" if sent else "unable"
		return "Wingmen    /    Weapons away" if sent else "Wingmen    /    Unable: out of range or empty"
	traffic.cover = true
	answer = "cover"
	return "Wingmen    /    Cover me"


func note(text: String) -> void:
	log.append({"time": war.clock + war._rest, "text": text})


# The radio passes on what happens within earshot.
func _listen() -> void:
	for i in range(maxi(war.diary.size() - (war.told - _heard), 0), war.diary.size()):
		var news: Dictionary = war.diary[i]
		if news.at.is_finite() and news.at.distance_to(Vector2(arena.position.x, arena.position.z)) < 9000 \
				and not news.text.begins_with(mine.title) and not mine.title in news.text:
			guide.radio(news.text)
	_heard = war.told


# Back on the ground and standing still, on a field or deck of our own.
func _ashore(game: Node, dt: float) -> void:
	var down: bool = game.runway.rolling and game.runway.landed or game.deck.landed
	stopped = stopped + dt if down and game.plane.speed < 2 else 0.0
	if stopped < LAST or home:
		return
	if game.deck.landed:
		home = "USS Enterprise"
		return
	for i in Theatre.PLACES.size():
		if Theatre.PLACES[i].code == game.runway.code or (game.runway.code == "SFO" and Theatre.PLACES[i].code == "KSFO"):
			home = Theatre.PLACES[i].title


## The end of the sortie: what the pilot has done, for the report and the logbook.
func close(outcome: String, lost: bool, safe: bool) -> Dictionary:
	var out := guide.report(outcome, lost, safe)
	var book := war.pilot
	book.sorties += 1
	book.seconds += war.clock + war._rest - began
	book.air += guide._air()
	book.ground += guide._ground().size()
	book.lost += int(lost)
	book.landings += int(home != "")
	book.score += out.grade
	finish(lost, "the enemy" if hull.lost < INF else "an accident")
	return out


## The jets of the war go back into its tables, the player's among them.
func finish(lost: bool, cause: String) -> void:
	for jet in traffic.mates:
		if jet.here():
			jet.gone = arena.now
	traffic.disperse()
	mine.at = Vector2(arena.position.x, arena.position.z)
	mine.height = arena.position.y
	if lost:
		mine.live = true
		Skies.lose(war, mine, 1, cause)
	mine.live = false
	mine.seat = -1
	if mine.jets > 0 and mine.status in [Skies.OUT, Skies.BACK]:
		if home:
			Skies.land(war, mine)
		else:
			Skies.turn_home(war, mine)


func progress() -> int:
	return kills.filter(func(k: Dictionary) -> bool: return not k.friend).size() \
		+ ground.kills.filter(func(k: Dictionary) -> bool: return not k.friend).size()


func marker() -> Vector3:
	return guide.marker()


# -- What it looks like ---------------------------------------------------------------

func present(game: Node, t: float) -> void:
	var camera: Camera3D = game.camera
	var night: float = game.weather.night_amount
	var live: bool = game.state == game.FLYING and not game.cinema.photo and not game.cinema.replay
	threats.present(t, camera)
	crossfire.present(t, camera)
	barrage.present(t, camera)
	decoys.present(t, night)
	for escape in escapes:
		escape.seek(t, night)
	_wake.begin(night)
	_own_trail(game, t)
	var smoking := traffic.jets.filter(func(j: Airman) -> bool: return not j.hits.is_empty() and t < minf(j.impact, j.gone) + Wake.LIFE)
	smoking.sort_custom(func(a: Airman, b: Airman) -> bool:
		return a.position.distance_squared_to(camera.position) < b.position.distance_squared_to(camera.position))
	for jet in smoking.slice(0, TRAILS):
		_wake.trail(t, _bandit_tail.bind(jet), _bandit_state.bind(jet))
	_wake.finish()
	for jet in traffic.jets:
		if jet.rounds.count == 0:
			continue
		if jet.flash == null:
			jet.flash = Flash.new()
			add_child(jet.flash)
			jet.flash.fit(jet.rounds)
			jet.flash.material.set_shader_parameter("field", _gun.training.field)
			jet.tree_exiting.connect(jet.flash.queue_free)
		jet.flash.present(jet.rounds, t, jet.pose(t), camera, false, night, live and jet.here())
	defences.present(t, camera, night, live)
	fires.present(t, camera, night, game.presentation.wind)
	looks.prepare(game)
	looks.refresh(game.weather)
	_feel(game, t, live)
