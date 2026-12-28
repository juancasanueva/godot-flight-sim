extends Node3D
## The flights of the war that come near the player: they leave the tables, fly here as
## jets with pilots, and go back into the tables when the player is far away again.
const Field := preload("res://flight/gunnery/range.gd")
const Airport := preload("res://scenery/airport/field.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const Pilots := preload("res://flight/dogfight/pilots.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Arena := preload("res://flight/dogfight/arena.gd")
const Airman := preload("res://flight/campaign/sortie/airman.gd")
const Task := Roster.Task

const NEAR := 13500.0 # A flight comes to life within this distance of the player,
const FAR := 19000.0 # and leaves again beyond this one.
const CROWD := 14 # Jets in the air at most, without the player's own wingmen.
const PLACES := [Vector3(0, 0, 0), Vector3(-85, 6, 70), Vector3(90, -6, 85), Vector3(175, 4, 165)]
const STEPS := [Vector3(-32, 1, 34), Vector3(36, 3, 42), Vector3(74, -2, 80)] # The player's wingmen.
const EYES := 8500.0 # How far a fighter pilot finds an opponent,
const TEMPER := 3200.0 # and how close one has to come to anybody else.
const LOSE := 12500.0
const TRACK := 5.0 # From the middle of a jet to the edge of the runway, at least.
const BEFORE := 45.0 # Seconds before the landing when the flight turns in.

var war: RefCounted
var game: Node
var looks: Node3D
var ground: Node3D
var player: Arena
var jets: Array[Airman] = [] # Everybody who has been here, in order of appearance.
var crews := {} # Id of a flight -> its jets.
var mates: Array[Airman] = [] # The player's wingmen,
var cover := true # who fight for the player, or stay in formation.
var orders: Arena # The jet they were sent against.
var level := {} # Skills by side.
var _rate := 0.0


func begin(owner: Node, campaign: RefCounted, own: Arena) -> void:
	game = owner
	war = campaign
	player = own
	level = {Theatre.BLUE: Pilots.LEVELS[1], Theatre.RED: Pilots.LEVELS[war.skill]}


func clear() -> void:
	jets.clear()
	crews.clear()
	mates.clear()
	cover = true
	orders = null


func flying() -> Array[Airman]:
	return jets.filter(func(j: Airman) -> bool: return j.here())


## All jets that anybody of the other side could fight.
func enemies(side: int) -> Array[Airman]:
	return jets.filter(func(j: Airman) -> bool: return j.side != side and j.here())


## Where the others start and land at an airfield.
static func strip(place: int) -> PackedVector2Array:
	var code := Theatre.PLACES[place].code
	var ends: Array = Theatre.plan.strips(code)[Theatre.plan.spare(code)]
	return PackedVector2Array([ends[0], ends[1]])


# -- Coming and going -----------------------------------------------------------------

## One new jet: its pilot, its look and its place in the roster of targets.
func _create(flight: Pieces.Flight, n: int, frame: Transform3D, now: float) -> Airman:
	var jet := Airman.new()
	var skill := Pilots.Level.new({})
	var base: Pilots.Level = level[flight.side]
	for property in ["title", "turn", "roll", "reaction", "aim", "burst", "gun_range", "lock", "pause", "missiles", "decoys", "spoof", "seeker", "armor"]:
		skill.set(property, base.get(property))
	var worth: float = Roster.JETS[flight.type][0]
	skill.airframe = flight.type if Roster.JETS.has(flight.type) else "Falcon"
	skill.turn *= clampf(.62 + .4 * worth, .5, 1.1)
	skill.lock /= clampf(worth, .4, 1.3)
	skill.missiles = 4 if flight.task in Roster.FIGHTERS else 2
	if flight.side == Theatre.BLUE:
		skill.armor = 8
	jet.enlist(skill, frame, flight.id * 8 + n)
	jet.side = flight.side
	jet.flight = flight.id
	jet.number = n
	jet.type = flight.type
	jet.friend = flight.side == Theatre.BLUE
	jet.highest = 1240
	if game.plane.aero and Airman.Envelope.TABLE.has(flight.type):
		jet.envelope = Airman.Envelope.of(flight.type)
	jet.appear(now)
	for arena: Arena in [jet.view, jet.calm]:
		arena.bounds = player.bounds
		arena.ground = player.ground
		arena.blocked = player.blocked
	var look = looks.look_own(game) if flight.seat >= 0 else looks.look(game, flight.type)
	jet.mesh = look.hull
	jet.hull = look.solid
	jet.layers = 0
	jet.wheels = looks.hang(look, jet, false)
	jet.set_meta("contact_name", Roster.label(flight.type))
	game.cannon.training.enroll(jet, false)
	jets.append(jet)
	return jet


## The wingmen of the player's own flight, beside the player on the runway or in the air.
func escort(flight: Pieces.Flight, strip_in_use: PackedVector2Array, now: float) -> void:
	for i in flight.jets - 1:
		var place := _station(i)
		if strip_in_use.is_empty():
			place.origin += Vector3.UP * 380 + place.basis.z * 900 # Those of the carrier wait overhead.
		var jet := _create(flight, i + 1, place, now)
		mates.append(jet)
		if jet.envelope:
			jet.highest = INF # They go where the leader goes.
		if strip_in_use:
			var room := _room(strip_in_use[0])
			if room < 18: # Not wide enough for two side by side.
				jet.line_up(strip_in_use, [36.0, 19.0, 2.0][i], [-room, room, -room][i], Airport.PAVEMENT, 1e9)
			else:
				jet.line_up(strip_in_use, [34.0, 34.0, 10.0][i], [-18.0, 18.0, -18.0][i], Airport.PAVEMENT, 1e9)
			jet.appear(now)


# How far from the middle of a runway a jet stands with all its wheels on it.
func _room(threshold: Vector2) -> float:
	for site in game.regional_fields:
		for strip in site.strips:
			if threshold.distance_to(strip[0]) < 5 or threshold.distance_to(strip[1]) < 5:
				return strip[2] * .5 - TRACK
	return INF


func _station(i: int) -> Transform3D:
	var level_frame := Basis.from_euler(Vector3(game.plane.pitch, game.plane.yaw, 0))
	return Transform3D(level_frame, game.plane.position + level_frame * STEPS[i])


## Every second: who comes, who goes.
func tick(now: float) -> void:
	var at := Vector2(player.position.x, player.position.z)
	var there := Skies.aloft(war).filter(func(f): return (f.jets > 0 and Aircraft.PATHS.has(f.type)
		and _spot(f).distance_to(at) < NEAR))
	there.sort_custom(func(a, b): return _spot(a).distance_squared_to(at) < _spot(b).distance_squared_to(at))
	for flight in there:
		if crowd() + flight.jets <= CROWD:
			_wake_up(flight, now)
			break # One flight a second.
	for id in crews.keys():
		var flight: Pieces.Flight = war.flight(id)
		var crew: Array = crews[id].filter(func(j: Airman) -> bool: return j.here())
		if flight == null:
			crews.erase(id)
		elif crew.is_empty():
			if flight.live and flight.status in [Skies.OUT, Skies.BACK]:
				Skies.land(war, flight)
			flight.live = false
			crews.erase(id)
		elif crew.all(func(j: Airman) -> bool: return j.frame.origin.distance_to(player.position) > FAR and j.duty != Airman.Duty.LAND):
			for jet in crew:
				leave(jet, now)
			flight.live = false
			crews.erase(id)


# How low a jet may go: so far above the ground there, and clear of the mountains and the
# towers on the way.
func _above(from: Vector3, to: Vector3, clear: float) -> float:
	var ends := [Vector2(from.x, from.z), Vector2(to.x, to.z)]
	var out: float = maxf(maxf(0, game.bay.height_at(to.x, to.z)), Grounds.ridge(ends[0], ends[1])) + clear
	var roof := Grounds.roof(ends[0], ends[1])
	return maxf(out, roof + Airman.ROOFS + 20) if roof > 0 else out


func crowd() -> int:
	return flying().size() - mates.size()


func leave(jet: Airman, now: float) -> void:
	jet.gone = now
	jet.see()
	game.cannon.training.dismiss(game.cannon.training.targets.find(jet))


func _spot(flight: Pieces.Flight) -> Vector2:
	return flight.at


func clock() -> float:
	return war.clock + war._rest


func _wake_up(flight: Pieces.Flight, now: float) -> void:
	flight.live = true
	var crew: Array[Airman] = []
	var time := clock()
	var chasing: bool = flight.task == Task.INTERCEPT and flight.status == Skies.OUT
	var here := Vector3(flight.at.x, flight.height, flight.at.y) if chasing else Skies.where(flight, time)
	var ahead := Skies.where(flight, time + 4)
	var heading := atan2(here.x - ahead.x, here.z - ahead.z) if not Vector2(here.x - ahead.x, here.z - ahead.z).is_zero_approx() else 0.0
	here.y = clampf(here.y, _above(here, here, 190), 1200)
	var base: int = war.squadron(flight.squadron).base
	var fresh: bool = flight.status == Skies.OUT and time - flight.route[0].time < 32 and base >= 0
	for i in flight.jets:
		var basis := Basis(Vector3.UP, heading)
		var jet := _create(flight, i, Transform3D(basis, here + basis * PLACES[i % 4]), now)
		if fresh:
			var side := minf(15, _room(strip(base)[0]))
			jet.line_up(strip(base), 40 + 34 * (flight.jets - 1 - i), -side if i % 2 else side, Airport.PAVEMENT, 3.5 * i)
			jet.appear(now)
		crew.append(jet)
	crews[flight.id] = crew


## Everything goes back into the tables; the sortie is over.
func disperse() -> void:
	for id in crews:
		var flight: Pieces.Flight = war.flight(id)
		if flight:
			flight.live = false
			if flight.status in [Skies.OUT, Skies.BACK] and flight.jets == 0:
				flight.status = Skies.LOST
	crews.clear()


# -- Heads ----------------------------------------------------------------------------

## Some of the jets look around and decide, every tick a few of them.
func think(now: float) -> void:
	for jet in flying():
		if now < jet.spared or jet.duty in [Airman.Duty.ROLL, Airman.Duty.LAND]:
			continue
		jet.spared = now + .8 + .1 * (jet.number % 4)
		_choose_foe(jet, now)


func _choose_foe(jet: Airman, now: float) -> void:
	var mate := jet in mates
	if jet.foe:
		var near := jet.foe.position.distance_to(jet.frame.origin)
		var over := not jet.foe.alive or near > LOSE or (jet.missiles == 0 and jet.rounds.ammo <= 0)
		if over or (mate and not cover and jet.foe != orders):
			jet.hunt(null, null)
		else:
			return
	if mate and orders:
		if orders.alive:
			var target := _of(orders)
			if target:
				jet.hunt(orders, target)
			return
		orders = null
	if mate and not cover:
		return
	var flight: Pieces.Flight = war.flight(jet.flight)
	var fighter: bool = flight != null and flight.task in Roster.FIGHTERS or mate
	var best := INF
	var arena: Arena
	var prey: Airman
	for other in enemies(jet.side):
		var far := jet.frame.origin.distance_to(other.frame.origin)
		var attacked := other.foe == jet.view or mate and other.foe == player
		if far > (EYES * (1 - .5 * Skies.hidden(other.type)) if fighter else TEMPER) and not (attacked and far < EYES):
			continue
		# Two against one is enough, and whoever attacks us comes first.
		var score := far * (1 + .8 * _hunters(other.view)) * (.45 if attacked else 1.0)
		if score < best:
			best = score
			arena = other.view
			prey = other
	if jet.side == Theatre.RED and player.alive:
		var far := jet.frame.origin.distance_to(player.position)
		var known := far < EYES * .55 or Skies.watched(war, Theatre.RED, Vector2(player.position.x, player.position.z),
			player.position.y, Skies.hidden(game.effects.trim.airframe))
		var score := far * (1 + .55 * _hunters(player))
		if known and far < (EYES if fighter else TEMPER) and score < best and _hunters(player) < 2 + war.skill:
			arena = player
			prey = null
	if arena:
		jet.hunt(arena, prey)


func _hunters(target: Arena) -> int:
	return flying().reduce(func(n: int, j: Airman) -> int: return n + int(j.foe == target), 0)


func _of(arena: Arena) -> Airman:
	for jet in flying():
		if jet.view == arena:
			return jet
	return null


# -- Hands ----------------------------------------------------------------------------

## One tick of flight for a jet without an enemy.
func steer(jet: Airman, now: float, dt: float) -> void:
	match jet.duty:
		Airman.Duty.ROLL:
			if jet in mates and jet.lifted == -INF and (game.plane.speed > 22 or not game.runway.rolling):
				jet._brakes = minf(jet._brakes, 1.5 + 2.5 * jet.number)
			jet.roll(now, dt)
			return
		Airman.Duty.LAND:
			jet.land(now, dt)
			if jet.gone < INF:
				leave(jet, jet.gone)
			return
	if jet in mates:
		_follow(jet, now, dt)
		return
	var flight: Pieces.Flight = war.flight(jet.flight)
	if flight == null:
		jet.cruise(jet.frame.origin + jet.nose() * 1000, 230, now, dt)
		return
	var time := clock()
	if flight.status == Skies.BACK and _landing(jet, flight, now, dt):
		return
	var goal: Vector3
	var pace := Roster.CRUISE
	var target: Pieces.Flight = war.flight(war.package(flight.package).target) if flight.task == Task.INTERCEPT and war.package(flight.package) else null
	if flight.task == Task.INTERCEPT and flight.status == Skies.OUT and target:
		goal = Vector3(target.at.x, maxf(300, target.height), target.at.y)
		pace = 290
	else:
		var spot := Skies.where(flight, time + 7)
		var here := Skies.where(flight, time)
		goal = spot
		var basis := Basis(Vector3.UP, atan2(here.x - spot.x, here.z - spot.z)) if here.distance_to(spot) > 1 else jet.frame.basis
		goal += basis * PLACES[jet.number % 4]
		pace = clampf(goal.distance_to(jet.frame.origin) / 7, 130, 330)
	jet.lowest = 95.0 if goal.y < 200 else 170.0
	goal.y = clampf(goal.y, _above(jet.frame.origin, goal, jet.lowest + 20), 1200)
	jet.cruise(goal, pace, now, dt)


# In formation: where the place beside the leader will be in three seconds.
func _follow(jet: Airman, now: float, dt: float) -> void:
	var plane = game.plane
	var frame := Basis.from_euler(Vector3(0, plane.yaw, plane.roll * .3))
	var place: Vector3 = plane.position + frame * STEPS[jet.number - 1]
	jet.lowest = 60
	var gap := place - jet.frame.origin
	var ahead := gap.dot(jet.nose())
	var lead := clampf(gap.length() / 220, 2.2, 6)
	var goal: Vector3 = place + player.velocity * lead
	goal.y = maxf(goal.y, _above(jet.frame.origin, goal, 70))
	jet.cruise(goal, clampf(plane.speed + ahead * .22, 100, INF if jet.envelope else Airman.FASTEST), now, dt)


# Turns in for the runway once its time has come. True while that takes the stick.
func _landing(jet: Airman, flight: Pieces.Flight, now: float, dt: float) -> bool:
	var base: int = war.squadron(flight.squadron).base
	if base < 0 or Theatre.PLACES[base].at.distance_to(Vector2(jet.frame.origin.x, jet.frame.origin.z)) > 9000:
		return false
	jet.approach(strip(base), Airport.PAVEMENT)
	var gate := jet.gate()
	# One behind the other, and round by the side when they come from the wrong end.
	var out := (gate - Vector3(jet._strip[0].x, gate.y, jet._strip[0].y)).normalized()
	var place := gate + out * 700 * jet.number
	var ahead := (jet.frame.origin - place).dot(out)
	if ahead < -300:
		var aside := out.cross(Vector3.UP) * signf((jet.frame.origin - place).dot(out.cross(Vector3.UP)) + .1)
		place += aside * 1500 + out * 900
	if ahead > -300 and jet.frame.origin.distance_to(place) < 420 and jet.nose().dot(-out) > .2 and jet.number * 9.0 < now - jet.born:
		jet.begin_landing()
		return true
	jet.lowest = 110
	jet.cruise(place + (-out * 200 if ahead > -300 else Vector3.ZERO), 125, now, dt)
	return true


# -- Hits -----------------------------------------------------------------------------

## A missile has gone off beside a jet: often that is the end of it.
func hurt(amount: float, now: float, jet: Airman, shooter: Airman, cause: String) -> void:
	if not jet.here():
		return
	for i in ceili(amount / 48 * jet.armor):
		jet.hits.append(now)
	if jet.hits.size() >= jet.armor:
		down(jet, now, shooter, cause)


## The end of a jet, by whomever.
func down(jet: Airman, now: float, shooter: Airman, cause: String) -> void:
	if jet.destroyed == INF:
		jet.destroyed = now
	if jet.told:
		return
	jet.told = true
	jet.slayer = shooter
	jet.see()
	var flight: Pieces.Flight = war.flight(jet.flight)
	if flight == null:
		return
	var victor: Pieces.Squadron
	if shooter and war.flight(shooter.flight):
		war.flight(shooter.flight).kills += 1
		victor = war.squadron(war.flight(shooter.flight).squadron)
	Skies.lose(war, flight, 1, cause, victor)
	if flight.jets and flight.jets * 2 <= flight.full and flight.status == Skies.OUT and flight.seat < 0:
		Skies.turn_home(war, flight)
