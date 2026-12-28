extends RefCounted
## Flights in the tables: take-off, the way, radars, missiles, fighters, bombs and home.
## Whatever flies in the world around the player is marked live and left alone here.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Staff := preload("res://flight/campaign/staff.gd")
const Intel := preload("res://flight/campaign/intel.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const Task := Roster.Task

enum { PLANNED, TAXI, OUT, BACK, LANDED, SCRUBBED, LOST }
const STATUS := ["Planned", "Taxiing", "On its way", "Homeward", "Landed", "Cancelled", "Lost"]
const TAXIING := 600.0
const TURN := 3000.0 # Seconds on the ground between two flights.
const PATIENCE := 9 # Delays of five minutes before a flight is cancelled.
const RADAR := 26000.0 # How far a radar site sees an ordinary aircraft, and one at low level.
const RADAR_LOW := 8500.0
const EYES := 9000.0
const LOW := 200.0
const TRACK := 5000.0 # Length of a racetrack pattern.
const HUNT := 9000.0
const LETHAL := .024 # Chance per tick that a fighter shoots down an equal.
const QUALITY := [.72, .95, 1.12]


static func step(war, dt: float) -> void:
	for battery in war.batteries:
		if not battery.round_trip.is_empty():
			_sail(battery, dt)
	for flight in war.flights:
		if flight.live:
			continue
		match flight.status:
			PLANNED, TAXI: _ground(war, flight)
			OUT, BACK: _fly(war, flight, dt)
	for flight in aloft(war):
		_spot(war, flight)
	_missiles(war)
	_duels(war)
	if fmod(war.clock, 60) < dt:
		for side in 2:
			_scramble(war, side)
		if fmod(war.clock, 300) < dt:
			_forget(war)


## Everybody in the air whom the tables move.
static func aloft(war) -> Array:
	return war.flights.filter(func(f): return f.status in [OUT, BACK] and not f.live)


static func _sail(battery: Pieces.Battery, dt: float) -> void:
	battery.sailed += Roster.KNOTS * dt
	var left := battery.sailed
	var n := battery.round_trip.size()
	for i in n * 1000:
		var a := battery.round_trip[i % n]
		var b := battery.round_trip[(i + 1) % n]
		var far := a.distance_to(b)
		if left < far:
			battery.spot = a.lerp(b, left / far)
			battery.course = atan2(a.x - b.x, a.y - b.y)
			return
		left -= far
		if i % n == n - 1:
			battery.sailed = left


static func _ground(war, flight: Pieces.Flight) -> void:
	if war.clock < flight.leave - TAXIING:
		return
	flight.status = TAXI
	if war.clock < flight.leave:
		return
	var squadron: Pieces.Squadron = war.squadron(flight.squadron)
	if not war.open_field(squadron.base) or squadron.ready == 0:
		flight.delays += 1
		if flight.delays > PATIENCE:
			cancel(war, flight, "no runway" if squadron.ready else "no aircraft")
		else:
			for id in war.package(flight.package).flights: # They wait for each other.
				var other: Pieces.Flight = war.flight(id)
				if other.status in [PLANNED, TAXI]:
					_shift(other, 300)
		return
	depart(war, flight)


## The wheels leave the ground: these jets are out until they land.
static func depart(war, flight: Pieces.Flight) -> void:
	var squadron: Pieces.Squadron = war.squadron(flight.squadron)
	flight.jets = mini(flight.jets, squadron.ready)
	flight.full = flight.jets
	flight.status = OUT
	flight.seat = -1 if not flight.live else flight.seat
	flight.at = flight.route[0].at
	flight.height = 30.0
	squadron.ready -= flight.jets
	squadron.sorties += flight.jets


static func cancel(war, flight: Pieces.Flight, why: String) -> void:
	flight.status = SCRUBBED
	flight.note = why
	flight.home = war.clock
	war.tell("%s is cancelled: %s." % [flight.title, why], flight.side, war.base_at(war.squadron(flight.squadron).base, flight.side))


static func _shift(flight: Pieces.Flight, by: float) -> void:
	flight.leave += by
	flight.on += by
	flight.home += by
	for point in flight.route:
		point.time += by


## Where the route puts a flight at a time: x, height, z.
static func where(flight: Pieces.Flight, time: float) -> Vector3:
	var route := flight.route
	if time <= route[0].time:
		return Vector3(route[0].at.x, 0, route[0].at.y)
	for i in route.size():
		var point := route[i]
		if time <= point.time + point.stay:
			var at: Vector2 = point.at
			if time >= point.time: # Holds, up and down a track.
				var lap := TRACK * 2 / Roster.CRUISE
				var along := pingpong((time - point.time) / lap * 2, 1.0) * TRACK
				at += point.track * along
				return Vector3(at.x, point.height, at.y)
			var before := route[i - 1]
			var w: float = (time - before.time - before.stay) / (point.time - before.time - before.stay)
			at = before.at.lerp(at, w)
			# To the new height at once, but down to the field only at the end.
			var turn := smoothstep(.6, 1, w) if i == route.size() - 1 else smoothstep(0, .35, w)
			return Vector3(at.x, lerpf(before.height, point.height, turn), at.y)
	return Vector3(route[-1].at.x, 0, route[-1].at.y)


static func _fly(war, flight: Pieces.Flight, dt: float) -> void:
	if flight.task == Task.INTERCEPT and flight.status == OUT:
		_chase(war, flight, dt)
		return
	var spot := where(flight, war.clock)
	flight.at = Vector2(spot.x, spot.z)
	flight.height = spot.y
	if flight.status == OUT and war.clock >= flight.on and not flight.done:
		flight.done = true
		work(war, flight)
	if flight.status == OUT and war.clock >= flight.on + flight.stay:
		flight.status = BACK
	if war.clock >= flight.home:
		land(war, flight)


# An interceptor goes where the intruder is, until it is gone or out of our sky.
static func _chase(war, flight: Pieces.Flight, dt: float) -> void:
	var prey: Pieces.Flight = war.flight(war.package(flight.package).target)
	if prey == null or not prey.status in [OUT, BACK] or war.clock - prey.seen > 180 or war.clock > flight.on + 600:
		turn_home(war, flight)
		return
	flight.at = flight.at.move_toward(prey.at, Roster.CRUISE * 1.25 * dt)
	flight.height = maxf(Grounds.ground(flight.at) + 60, move_toward(flight.height, maxf(300, prey.height), 25 * dt))


## Straight home from here, or to where home is now.
static func turn_home(war, flight: Pieces.Flight) -> void:
	var base: Vector2 = war.base_at(war.squadron(flight.squadron).base, flight.side)
	var far := maxf(500, flight.at.distance_to(base))
	flight.status = BACK
	flight.done = true
	flight.home = war.clock + far / Roster.CRUISE + 60
	var over := Grounds.ridge(flight.at, base)
	flight.route = [Staff.point("Turning home", flight.at, maxf(flight.height, over + Staff.OVER if over > 0 else 60.0), war.clock), Staff.point("Landing", base, 0.0, flight.home)]


static func land(war, flight: Pieces.Flight) -> void:
	var squadron: Pieces.Squadron = war.squadron(flight.squadron)
	if not war.open_field(squadron.base) and flight.delays < 20:
		flight.delays += 20
		flight.home += 240 # To a field next door and back once the engineers are done.
		flight.route[-1].time = flight.home
		return
	flight.status = LANDED
	for i in flight.jets:
		squadron.resting.append(war.clock + TURN)
	flight.jets = 0


static func _forget(war) -> void:
	for package in war.packages.duplicate():
		var flights: Array = package.flights.map(func(id): return war.flight(id))
		if flights.all(func(f): return f.status >= LANDED and war.clock - f.home > 3600):
			for flight in flights:
				war.flights.erase(flight)
			war.packages.erase(package)


# -- Radars ---------------------------------------------------------------------------

static func hidden(type: String) -> float:
	return Roster.JETS[type][3]


static func _spot(war, flight: Pieces.Flight) -> void:
	if watched(war, 1 - flight.side, flight.at, flight.height, hidden(flight.type)):
		flight.seen = war.clock
		flight.seen_at = flight.at


## Whether a side has something on radar at a point: sites, batteries, radar planes and fighters.
static func watched(war, side: int, at: Vector2, height: float, stealth: float) -> bool:
	var share := 1 - .65 * stealth
	var spot := Vector3(at.x, height, at.y)
	height -= Grounds.ground(at)
	for i in Theatre.PLACES.size():
		if Theatre.PLACES[i].kind == Theatre.Kind.RADAR and war.places[i].side == side and war.effect(i) > .35:
			if at.distance_to(Theatre.PLACES[i].at) < (RADAR_LOW if height < LOW else RADAR) * share \
					and not Grounds.hidden(Grounds.eye(Theatre.PLACES[i].at), spot):
				return true
	for battery in war.batteries:
		if battery.side == side and height > Roster.DEFENCES[battery.kind].floor \
				and at.distance_to(battery.spot) < war.reach(battery) * 1.25 * share \
				and not Grounds.hidden(Grounds.eye(battery.spot), spot):
			return true
	for other in war.flights:
		if other.side == side and other.status in [OUT, BACK]:
			var far := RADAR if other.task == Task.AWACS else (EYES if height > LOW else EYES * .5)
			if other.at.distance_to(at) < far * share and not Grounds.hidden(Vector3(other.at.x, other.height, other.at.y), spot):
				return true
	return false


static func _scramble(war, side: int) -> void:
	var out: Array = war.flights.filter(func(f): return f.side == side and f.task == Task.INTERCEPT and f.status <= OUT)
	if out.size() >= (2 if side == Theatre.BLUE else mini(3, war.skill + 1)):
		return
	for flight in war.flights:
		if flight.side == side or flight.status != OUT or war.clock - flight.seen > 60 or flight.task in Roster.SUPPORT or flight.task == Task.CAP:
			continue
		if out.any(func(f): return war.package(f.package).target == flight.id):
			continue
		if war.places[Theatre.index_near(flight.at)].side != side and flight.task != Task.INTERCEPT and war.rng.randf() > .25:
			continue
		if Staff.scramble(war, side, flight):
			return


# -- Missiles from the ground ---------------------------------------------------------

static func _missiles(war) -> void:
	var there := aloft(war)
	for battery in war.batteries:
		var reach: float = war.reach(battery)
		if reach == 0:
			continue
		var sort: Dictionary = Roster.DEFENCES[battery.kind]
		var best: Pieces.Flight
		var near := reach
		for flight in there:
			if flight.side == battery.side or flight.status > BACK or flight.height - Grounds.ground(flight.at) < sort.floor and flight.task != Task.CAS:
				continue
			var far: float = flight.at.distance_to(battery.spot) / (1 - .65 * hidden(flight.type))
			if far < near and not Grounds.hidden(Grounds.eye(battery.spot), Vector3(flight.at.x, flight.height, flight.at.y)):
				near = far
				best = flight
		if best == null:
			continue
		var chance: float = sort.hit * (.45 if best.height < LOW else 1.0) * (.7 if best.task == Task.SEAD else 1.0)
		if battery.side == Theatre.RED:
			chance *= QUALITY[war.skill]
		if there.any(func(f): return f.task == Task.SEAD and f.side != battery.side and f.at.distance_to(battery.spot) < 9000):
			chance *= .4
		battery.last = war.clock
		battery.rounds -= 1
		var lost := 0
		for i in best.jets:
			lost += int(war.rng.randf() < chance)
		if lost:
			lose(war, best, lost, "%s near %s" % [_a(sort.title), Theatre.name_near(battery.spot)])


static func _a(title: String) -> String:
	return ("an " if title[0] in "AEFILMNORSX" and title.length() > 2 and title[1] in "0123456789-" or title[0] in "AEIO" else "a ") + title


## Aircraft that will not come home. Half a flight lost is enough for the rest.
static func lose(war, flight: Pieces.Flight, count: int, cause: String, victor: Pieces.Squadron = null) -> void:
	count = mini(count, flight.jets)
	if count <= 0:
		return
	flight.jets -= count
	flight.lost += count
	var squadron: Pieces.Squadron = war.squadron(flight.squadron)
	squadron.lost += count
	if victor:
		victor.kills += count
	war.tell("%s loses %s to %s." % [flight.title, "an aircraft" if count == 1 else "%d aircraft" % count, cause], -1, flight.at)
	if flight.jets == 0:
		flight.status = LOST
		flight.home = war.clock
	elif flight.jets * 2 <= flight.full and flight.status == OUT and not flight.live:
		turn_home(war, flight)


# -- Fighters -------------------------------------------------------------------------

static func _duels(war) -> void:
	var there := aloft(war)
	for a in there:
		if a.side != Theatre.BLUE:
			continue
		for b in there:
			if b.side == a.side or a.jets == 0 or b.jets == 0 or a.at.distance_squared_to(b.at) > HUNT * HUNT:
				continue
			var hunts := _hunts(a) or _hunts(b)
			if not hunts:
				continue
			var hits := [_salvo(war, a, b), _salvo(war, b, a)]
			lose(war, b, hits[0], "%s near %s" % [a.title, Theatre.name_near(b.at)], war.squadron(a.squadron))
			lose(war, a, hits[1], "%s near %s" % [b.title, Theatre.name_near(a.at)], war.squadron(b.squadron))
			a.kills += hits[0]
			b.kills += hits[1]
			for flight in [a, b]:
				flight.shots -= 1
				if flight.shots <= 0 and flight.status == OUT and flight.task in Roster.FIGHTERS:
					turn_home(war, flight)


static func _hunts(flight: Pieces.Flight) -> bool:
	return flight.task in Roster.FIGHTERS and flight.shots > 0


static func _salvo(war, from: Pieces.Flight, to: Pieces.Flight) -> int:
	var skill: float = Roster.JETS[from.type][0]
	if skill == 0 or from.shots <= 0:
		return 0
	var chance: float = LETHAL * pow(skill, 1.5) * (1 - .55 * hidden(to.type)) * (1.0 if from.task in Roster.FIGHTERS else .35)
	chance /= maxf(.45, Roster.JETS[to.type][0])
	chance *= QUALITY[war.skill] if from.side == Theatre.RED else 1.0
	var hits := 0
	for i in from.jets:
		hits += int(war.rng.randf() < chance)
	return mini(hits, to.jets)


# -- Over the target ------------------------------------------------------------------

## What a flight does when it gets there.
static func work(war, flight: Pieces.Flight) -> void:
	var package: Pieces.Package = war.package(flight.package)
	match flight.task:
		Task.STRIKE, Task.OCA: _bomb(war, flight, package.target)
		Task.CAS, Task.INTERDICT, Task.SEAD, Task.SHIPS: _hunt(war, flight, package)
		Task.RECON:
			Intel.look(war, flight.side, package.at, 6000)
			flight.note = "Pictures taken"
			war.tell("%s brings pictures of %s." % [flight.title, Theatre.name_near(package.at)], flight.side, package.at)
	if not flight.task in Roster.FIGHTERS and not flight.task in Roster.SUPPORT:
		Intel.look(war, flight.side, package.at, 2500)


static func _bomb(war, flight: Pieces.Flight, place: int) -> void:
	var site: Pieces.Site = war.places[place]
	if site.side == flight.side:
		flight.note = "The target is ours by now"
		return
	var skill: float = Roster.JETS[flight.type][1]
	var broken := {}
	var craters := 0
	for i in flight.jets * 2:
		var standing: Array = site.works.filter(func(w): return w.health > .05)
		if flight.task == Task.OCA and i % 3 < 2:
			var strips := standing.filter(func(w): return w.model == "Runway")
			standing = strips if not strips.is_empty() else standing
		elif flight.task == Task.STRIKE and Theatre.PLACES[place].kind != Theatre.Kind.AIRFIELD:
			standing.sort_custom(func(a, b): return worth(place, a) > worth(place, b))
			standing = standing.slice(0, 3)
		if standing.is_empty() or war.rng.randf() > .2 + .4 * skill:
			continue
		var target: Dictionary = standing[war.rng.randi_range(0, standing.size() - 1)]
		war.wreck(place, target, war.rng.randf_range(.18, .34) if target.model == "Runway" else war.rng.randf_range(.4, 1.0))
		flight.hits += 1
		if target.model == "Runway":
			craters += 1
		elif target.health == 0:
			broken[target.model] = broken.get(target.model, 0) + 1
	var words := PackedStringArray()
	if broken:
		words.append(score(broken) + " destroyed")
	if craters:
		words.append("%d hits on the runway" % craters if craters > 1 else "one hit on the runway")
	flight.note = ", ".join(words) if words else ("Damage to the target" if flight.hits else "No hits")
	if flight.hits:
		war.tell("%s strikes %s: %s." % [flight.title, site.title, flight.note if words else "some damage"], -1, Theatre.PLACES[place].at)


static func worth(place: int, work: Dictionary) -> float:
	for row in Theatre.WORKS[Theatre.PLACES[place].kind]:
		if row[0] == work.model:
			return row[2]
	return 0.0


## "2 fuel tanks, 1 control tower"
static func score(counts: Dictionary) -> String:
	var words := PackedStringArray()
	for model in counts:
		var name: String = Roster.VEHICLE_TITLES.get(model, model)
		words.append("%d %s%s" % [counts[model], name if model in Roster.NAMED else name.to_lower(),
			"s" if counts[model] > 1 and not name.ends_with("s") else ""])
	return ", ".join(words)


static func _hunt(war, flight: Pieces.Flight, package: Pieces.Package) -> void:
	var unit: Pieces.Unit = war.unit(package.target)
	if unit == null or war.spot(unit).distance_to(package.at) > 4500:
		flight.note = "Nobody there"
		# Nothing where it should be: whoever is close will do.
		unit = null
		for other in war.battalions + war.batteries:
			if other.side != flight.side and war.spot(other).distance_to(package.at) < 3000 and (flight.task != Task.SHIPS or other.kind == "Fleet"):
				unit = other
		if unit == null:
			return
	var values: Array = Roster.JETS[flight.type]
	var killed := {}
	var tries := {Task.CAS: 3, Task.INTERDICT: 3, Task.SEAD: 2, Task.SHIPS: 1}[flight.task] as int
	var chance: float = (.12 + .36 * values[1]) if flight.task != Task.SEAD else .1 + .2 * values[2]
	if flight.task == Task.SHIPS:
		chance = .06 + .16 * values[1]
	for i in flight.jets * tries:
		if unit.vehicles.is_empty() or war.rng.randf() > chance:
			continue
		var model := unit.vehicles[war.rng.randi_range(0, unit.vehicles.size() - 1)]
		if unit is Pieces.Battery and unit.vehicles.has(Roster.DEFENCES[unit.kind].radar) and war.rng.randf() < .5:
			model = Roster.DEFENCES[unit.kind].radar
		if war.kill(unit, model):
			flight.hits += 1
			killed[model] = killed.get(model, 0) + 1
	if unit is Pieces.Battery and flight.task == Task.SEAD:
		unit.ready = maxf(unit.ready, war.clock + 480) # Its radar stays off for a while.
	flight.note = score(killed) if killed else "No hits"
	if killed:
		war.tell("%s destroys %s of %s." % [flight.title, flight.note, unit.title], -1, war.spot(unit))
