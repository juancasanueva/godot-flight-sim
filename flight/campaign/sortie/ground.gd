extends Node3D
## Everything the armies have on the ground near the player, in step with the war: what the
## tables lose blows up here, and what is destroyed here is missing in the tables.
const Field := preload("res://flight/gunnery/range.gd")
const World := preload("res://flight/gunnery/world.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const Land := preload("res://flight/campaign/land.gd")
const Stand := preload("res://flight/campaign/sortie/stand.gd")
const Models := preload("res://flight/campaign/sortie/models.gd")
const NEAR := 9500.0 # Metres from the player within which things are put up,
const SEEN := 8000.0 # and shown: a tank at this distance is smaller than a pixel,
const TALL := 16000.0 # but not a building.
const PACE := 3 # Things put up per tick; more would be felt.
const STRIP := .34 # Share of a runway that one bomb takes, and
const AIMS := 3 # how many aim points it has.
const SPACING := 110.0
const PARKED := 8 # Jets in front of the shelters of a field.
const WRECK_HEAT := 900.0 # Seconds a vehicle burns, and
const RUIN_HEAT := 5400.0 # a building.
const WORTH := {"Jet": 300, "Runway": 250, "Warship": 1200, "LongRadar": 600, "SiteRadar": 800}

var war: RefCounted
var field: Field
var game: Node
var looks: Node3D # Of the aircraft types.
var units := {} # Id of a unit -> its stands, in the order of its spots.
var sites := {} # Index of a place -> its stands.
var fires: Node3D
var wanted := func(_stand: Stand) -> bool: return false # Whether the order is about it.
var kills: Array[Dictionary] = [] # Of the player: time, model, title, unit, place.
var _queue: Array[Callable] = []
var _litter := {} # Wrecks of the war: place and time -> node, or null where a stand is the wreck.
var _round := 0


func begin(owner: Node, campaign: RefCounted) -> void:
	game = owner
	war = campaign
	field = game.cannon.training
	Models.prepare()
	tick(0, game.plane.position)
	while not _queue.is_empty():
		_queue.pop_front().call()


func clear() -> void:
	units.clear()
	sites.clear()
	kills.clear()
	_queue.clear()
	for key in _litter:
		if _litter[key]:
			_litter[key].queue_free()
	_litter.clear()


func advance(now: float, eye: Vector3) -> void:
	for i in mini(PACE, _queue.size()):
		_queue.pop_front().call()
	_settle(now)
	# A share of all distances every tick.
	var all := field.targets
	for n in mini(24, all.size()):
		_round = (_round + 1) % all.size()
		var stand := all[_round] as Stand
		if stand:
			stand.near = stand.station.distance_squared_to(eye) < (TALL * TALL if stand.kind == Field.STRUCTURE else SEEN * SEEN)
			stand.visible = stand.near


## After every step of the war.
func tick(now: float, eye: Vector3) -> void:
	var at := Vector2(eye.x, eye.z)
	for list in [war.battalions, war.batteries]:
		for unit in list:
			if units.has(unit.id) or war.spot(unit).distance_to(at) < NEAR:
				_sync(unit, now)
	for id in units:
		if war.unit(id) == null:
			for stand in units[id]:
				_lose(stand, now)
	for i in war.places.size():
		if not sites.has(i) and Theatre.PLACES[i].at.distance_to(at) < NEAR + 1500:
			sites[i] = []
			_build(i)
		elif sites.has(i):
			for stand: Stand in sites[i]:
				if stand.place >= 0 and stand.model != "Runway" and stand.work.health <= 0:
					_lose(stand, now)
				# The field has changed hands: so has everything on it.
				stand.side = war.places[i].side
				stand.friend = stand.side == Theatre.BLUE
	for scar in war.scars:
		var key := Vector3(scar.at.x, scar.time, scar.at.y)
		if _litter.has(key) or scar.at.distance_to(at) > NEAR:
			continue
		_litter[key] = null
		# What has just been lost here stands here as a wreck already.
		if now == 0 or scar.time < war.clock - 2 * war.TICK:
			_queue.append(_dump.bind(key, scar))


# -- Putting up -----------------------------------------------------------------------

## A thing on the ground: level for buildings, along the slope for vehicles.
func frame(at: Vector2, turn: float, level := false) -> Transform3D:
	var y := maxf(0, game.bay.height_at(at.x, at.y))
	var basis := Basis(Vector3.UP, turn)
	if not level and y > 0:
		var up := Vector3(game.bay.height_at(at.x - 3, at.y) - game.bay.height_at(at.x + 3, at.y), 6,
			game.bay.height_at(at.x, at.y - 3) - game.bay.height_at(at.x, at.y + 3)).normalized()
		if up.y > .75:
			basis = Basis(Quaternion(Vector3.UP, up)) * basis
	if game.runway.strip_index(Vector3(at.x, 3, at.y)) >= 0:
		y = maxf(y, 4.2)
	return Transform3D(basis, Vector3(at.x, y, at.y))


func _enroll(stand: Stand, title: String) -> void:
	stand.wanted = wanted.call(stand)
	stand.set_meta("contact_name", title)
	field.enroll(stand, true)


# One spot of a unit per vehicle it has now. The spots of the lost stay empty until the
# workshops send something new.
func _sync(unit: Pieces.Unit, now: float) -> void:
	if not units.has(unit.id):
		var stands: Array[Stand] = []
		units[unit.id] = stands
		for i in unit.vehicles.size():
			_queue.append(_muster.bind(unit.id, unit.vehicles[i], i))
		return
	var list: Array = units[unit.id]
	var alive := list.filter(func(s: Stand) -> bool: return s.destroyed == INF)
	var left := Array(unit.vehicles)
	for stand: Stand in alive.duplicate():
		if stand.model in left:
			left.erase(stand.model)
		elif not _queued(unit.id):
			_lose(stand, now)
			alive.erase(stand)
	if left and not _queued(unit.id):
		var taken := alive.map(func(s: Stand) -> int: return s.slot)
		var slot := 0
		while slot in taken:
			slot += 1
		_queue.append(_muster.bind(unit.id, left[0], slot))
	if alive.is_empty():
		return
	var spots := Grounds.stand(war, unit, alive.reduce(func(n: int, s: Stand) -> int: return maxi(n, s.slot + 1), 0))
	for stand: Stand in alive:
		var spot := spots[stand.slot]
		var hidden := not is_finite(spot.z)
		if stand.model == "Warship":
			_sail(stand, spot, now)
			continue
		var gap := Vector2(spot.x - stand.station.x, spot.y - stand.station.z).length()
		if gap < 2 or hidden:
			continue
		var before := stand.station
		stand.drive(frame(Vector2(spot.x, spot.y), spot.z), now, clampf(gap / 11, 2, war.TICK))
		stand.station = stand.rest.origin
		field.settle(field.targets.find(stand), before)


func _sail(stand: Stand, spot: Vector3, now: float) -> void:
	var before := stand.station
	stand.drive(Transform3D(Basis(Vector3.UP, spot.z), Vector3(spot.x, 0, spot.y)), now, war.TICK)
	stand.station = stand.rest.origin
	field.settle(field.targets.find(stand), before)


func _queued(id: int) -> bool:
	return _queue.any(func(job: Callable) -> bool: return job.get_method() == "_muster" and job.get_bound_arguments()[0] == id)


func _muster(id: int, model: String, slot: int) -> void:
	var unit: Pieces.Unit = war.unit(id)
	if unit == null:
		return
	var spot := Grounds.stand(war, unit, slot + 1)[slot]
	var stand := Stand.new()
	var turn := spot.z if is_finite(spot.z) else 0.0
	stand.fit(model, Transform3D(Basis(Vector3.UP, turn), Vector3(spot.x, 0, spot.y)) if model == "Warship"
		else frame(Vector2(spot.x, spot.y), turn), unit.side)
	stand.unit = id
	stand.slot = slot
	units[id].append(stand)
	_enroll(stand, Roster.VEHICLE_TITLES.get(model, model))


func _build(place: int) -> void:
	var site: Pieces.Site = war.places[place]
	for work in site.works:
		if work.model == "Runway":
			var ahead := Vector2(-sin(work.turn), -cos(work.turn))
			var hit := roundi((1 - work.health) / STRIP)
			for n in AIMS:
				_queue.append(_raise.bind(place, work, work.at + ahead * SPACING * (n - 1), n < hit))
		else:
			_queue.append(_raise.bind(place, work, work.at, work.health <= 0))
	if Theatre.PLACES[place].kind == Theatre.Kind.AIRFIELD:
		_park(place)


func _raise(place: int, work: Dictionary, at: Vector2, gone: bool) -> void:
	var stand := Stand.new()
	stand.fit(work.model, frame(at, work.turn, true), war.places[place].side)
	stand.place = place
	stand.work = work
	sites[place].append(stand)
	_enroll(stand, Roster.VEHICLE_TITLES.get(work.model, work.model))
	if gone:
		stand.ruin()


# Whoever is ready to fly stands in front of the shelters, two and two.
func _park(place: int) -> void:
	var doors: Array = war.places[place].works.filter(func(w): return w.model == "Shelter")
	var n := 0
	for squadron in war.squadrons:
		if squadron.base != place or not looks.Aircraft.PATHS.has(squadron.type):
			continue
		for i in squadron.ready:
			if n >= mini(PARKED, doors.size() * 2):
				return
			var door: Dictionary = doors[n / 2]
			var turn: float = door.turn
			var out := Vector2(-sin(turn), -cos(turn))
			_queue.append(_stable.bind(place, squadron.id, door.at + out * 34 + out.orthogonal() * (9.5 if n % 2 else -9.5), turn))
			n += 1


func _stable(place: int, id: int, at: Vector2, turn: float) -> void:
	var squadron: Pieces.Squadron = war.squadron(id)
	var stand := Stand.new()
	var look = looks.look(game, squadron.type)
	stand.park(look, frame(at, turn, true).translated(Vector3.UP * 1.95), squadron.side)
	looks.hang(look, stand, true)
	stand.squadron = id
	sites[place].append(stand)
	_enroll(stand, Roster.label(squadron.type))


func _dump(key: Vector3, scar: Dictionary) -> void:
	var wreck := MeshInstance3D.new()
	_litter[key] = wreck
	wreck.mesh = Models.find(scar.model).mesh
	wreck.transform = frame(scar.at, scar.turn)
	wreck.visibility_range_end = 4000
	add_child(wreck)
	if war.clock - scar.time < WRECK_HEAT:
		fires.light(wreck.position, 0, (WRECK_HEAT - war.clock + scar.time), false)


# -- Losses ---------------------------------------------------------------------------

## Gone in the tables: here it goes now.
func _lose(stand: Stand, now: float) -> void:
	if stand.destroyed < INF or stand.told:
		return
	stand.told = true
	stand.ours = false
	stand.destroyed = now
	_burn(stand)


func _burn(stand: Stand) -> void:
	if stand.model == "Runway":
		return
	var tall := stand.kind == Field.STRUCTURE or stand.kind == Field.SHIP
	fires.light(stand.station, stand.destroyed, RUIN_HEAT if tall else WRECK_HEAT, tall)


# Gone here: the tables hear of it.
func _settle(now: float) -> void:
	for id in field.fresh:
		var stand := field.targets[id] as Stand
		if stand == null:
			continue
		_burn(stand)
		if stand.told:
			continue
		stand.told = true
		var title: String = stand.get_meta("contact_name")
		if stand.unit:
			var unit: Pieces.Unit = war.unit(stand.unit)
			if unit:
				var place := stand.pose(now)
				war.kill(unit, stand.model, Vector2(place.origin.x, place.origin.z), place.basis.get_euler().y)
				_litter[Vector3(place.origin.x, war.clock, place.origin.z)] = null # The stand itself is the wreck.
		elif stand.squadron:
			var squadron: Pieces.Squadron = war.squadron(stand.squadron)
			squadron.ready = maxi(0, squadron.ready - 1)
			squadron.lost += 1
		else:
			war.wreck(stand.place, stand.work, STRIP if stand.model == "Runway" else 1.0)
		if stand.ours:
			kills.append({"time": now, "model": stand.model, "title": title, "unit": stand.unit, "place": stand.place,
				"friend": stand.side == Theatre.BLUE, "wanted": stand.wanted, "worth": WORTH.get(stand.model, 200 if stand.kind == Field.STRUCTURE else 100)})
	field.fresh.clear()


## Everything of the other side that still stands within a circle, the nearest first.
func about(at: Vector3, radius: float, side: int) -> Array[Stand]:
	var out: Array[Stand] = []
	for target in field.targets:
		var stand := target as Stand
		if stand and stand.side != side and stand.destroyed == INF and stand.station.distance_squared_to(at) < radius * radius:
			out.append(stand)
	out.sort_custom(func(a: Stand, b: Stand) -> bool: return a.station.distance_squared_to(at) < b.station.distance_squared_to(at))
	return out


## The stand of a unit's vehicle that still works, or null.
func crew(unit: int, models: Array) -> Stand:
	for stand: Stand in units.get(unit, []):
		if stand.destroyed == INF and stand.model in models:
			return stand
	return null
