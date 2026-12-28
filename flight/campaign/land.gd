extends RefCounted
## The ground war: battalions on the roads, battles for places, and the two staffs that
## send them. Only functions: everything they know lives in the war itself.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")

const CONTACT := 900.0 # Metres before a defended place where an attack stops and fights.
const BURN := .115 # Vehicles an enemy vehicle of strength one destroys in an hour.
const BROKEN := 5 # A battalion with this many vehicles or fewer gives way.
const COVER := 1.25 # A defender's advantage, and what digging in adds to it.
const TRENCH := .35
const OCCUPY := 1200.0 # Seconds to take a place nobody defends.
const THINK := 1200.0
const CROWD := 4
const REST := 4.5 * 3600 # What a battalion needs after a battle before it attacks again.
const NERVE := [[1.4, 1.6], [1.5, 1.5], [1.6, 1.4]] # Odds a staff wants before it attacks, by skill,
const IMPATIENCE := .06 # and how they come down with every hour of quiet, as far as this:
const RECKLESS := .85
const QUALITY := [.86, 1.0, 1.1] # Of the invasion, by skill.


static func settle(war) -> void:
	war.plans = {"think": [THINK * .5, THINK], "reserve": [0, 0], "attack": [0.0, 0.0],
		"temper": [war.rng.randf_range(-.3, .1), war.rng.randf_range(-.3, .1)],
		"arrival": Roster.RESERVE_PAUSE[war.skill].map(func(hours): return hours * 3600.0 * .8)}


static func step(war, dt: float) -> void:
	_march(war, dt)
	_fight(war, dt)
	_occupy(war, dt)
	if not war.orders:
		return
	for side in 2:
		war.plans.think[side] -= dt
		if war.plans.think[side] <= 0:
			war.plans.think[side] += THINK
			_command(war, side)
		if war.clock >= war.plans.arrival[side]:
			war.plans.arrival[side] += Roster.RESERVE_PAUSE[war.skill][side] * 3600.0
			_reserve(war, side)


## Orders a battalion to a place, through its own ground. False when there is no way.
static func send(war, unit: Pieces.Battalion, place: int) -> bool:
	if place == unit.at:
		if unit.next >= 0: # Turns round.
			_turn(unit)
		unit.goal = place
		return true
	var path := Theatre.way(unit.at, place, func(i): return war.places[i].side == unit.side)
	if path.is_empty():
		return false
	unit.goal = place
	if unit.next >= 0 and unit.next != path[0]:
		_turn(unit)
	elif unit.next < 0:
		unit.next = path[0]
		unit.gone = 0
	return true


static func contested(war, place: int) -> bool:
	if war.places[place].taking > 0:
		return true
	return war.battalions.any(func(u): return u.fighting and (u.next == place or u.next < 0 and u.at == place))


# Back the way it came.
static func _turn(unit: Pieces.Battalion) -> void:
	var from := unit.at
	unit.at = unit.next
	unit.next = from
	unit.gone = 1 - unit.gone


static func _inside(war, place: int) -> Array:
	return war.battalions.filter(func(u): return u.at == place and u.next < 0)


static func _left(unit: Pieces.Battalion) -> float:
	return Theatre.PLACES[unit.at].at.distance_to(Theatre.PLACES[unit.next].at) * (1 - unit.gone)


static func _march(war, dt: float) -> void:
	for unit in war.battalions:
		if unit.next < 0:
			unit.dug = minf(1, unit.dug + dt / 21600)
			if unit.goal != unit.at and unit.goal >= 0 and war.places[unit.at].taking == 0:
				if not send(war, unit, unit.goal):
					unit.goal = unit.at
			continue
		unit.dug = 0.0
		var full := Theatre.PLACES[unit.at].at.distance_to(Theatre.PLACES[unit.next].at)
		var pace: float = Roster.TROOPS[unit.kind].pace * (1.3 if unit.retreating else 1.0)
		var gone: float = unit.gone + pace * dt / full
		if _inside(war, unit.next).any(func(u): return u.side != unit.side):
			gone = minf(gone, maxf(unit.gone, 1 - CONTACT / full))
		unit.gone = gone
		if gone >= 1:
			unit.at = unit.next
			unit.next = -1
			unit.gone = 0
			if unit.at == unit.goal:
				unit.retreating = false


## What a battalion is worth in a battle.
static func strength(war, unit: Pieces.Battalion, defends: bool) -> float:
	var sort: Dictionary = Roster.TROOPS[unit.kind]
	var out: float = unit.vehicles.size() * (sort.defend * (COVER + TRENCH * unit.dug) if defends else sort.attack)
	if unit.side == Theatre.RED:
		out *= QUALITY[war.skill]
	return out * unit.luck * (.55 + .45 * minf(1, war.supply[unit.side]))


# Guns within reach, one place away, that are not in a fight of their own.
static func _support(war, side: int, place: int) -> float:
	var sum := 0.0
	for unit in war.battalions:
		if unit.kind == "Guns" and unit.side == side and unit.next < 0 and not unit.fighting \
				and (unit.at == place or Theatre.PLACES[place].id in Theatre.PLACES[unit.at].ways):
			sum += unit.vehicles.size() * .8 * (.55 + .45 * minf(1, war.supply[side]))
	return sum


static func _fight(war, dt: float) -> void:
	var was := {}
	for unit in war.battalions:
		was[unit.id] = unit.fighting
		unit.fighting = false
	for place in Theatre.PLACES.size():
		var inside := _inside(war, place)
		if inside.is_empty():
			continue
		var holder: int = inside[0].side
		var outside: Array = war.battalions.filter(func(u): return (u.next == place and u.side != holder
			and not u.retreating and _left(u) <= CONTACT + 60))
		if outside.is_empty():
			continue
		var camps := [inside, outside]
		var power := [_support(war, holder, place), _support(war, 1 - holder, place)]
		for i in 2:
			for unit in camps[i]:
				power[i] += strength(war, unit, i == 0)
		if not outside.any(func(u): return was.get(u.id, false)):
			war.tell("Battle for %s: %s attacks." % [Theatre.PLACES[place].title, outside[0].title], -1, Theatre.PLACES[place].at)
		for i in 2:
			var vehicles := 0
			for unit in camps[i]:
				vehicles += unit.vehicles.size()
			for unit in camps[i]:
				if not was.get(unit.id, false):
					unit.luck = war.rng.randf_range(.75, 1.25)
				unit.fighting = true
				unit.rested = war.clock + REST
				unit.spared += power[1 - i] * BURN * dt / 3600 * war.rng.randf_range(.4, 1.6) * unit.vehicles.size() / vehicles
		for unit in inside + outside:
			while unit.spared >= 1 and not unit.vehicles.is_empty():
				unit.spared -= 1
				war.kill(unit)
			if unit.vehicles.size() <= BROKEN and not unit.vehicles.is_empty():
				_give_way(war, unit, outside.has(unit), place)


# An attacker goes back; a defender falls back on a neighbour, or fights to the last.
static func _give_way(war, unit: Pieces.Battalion, attacks: bool, place: int) -> void:
	if attacks:
		if war.places[unit.at].side == unit.side:
			_turn(unit)
			unit.goal = unit.next
			unit.retreating = true
			unit.fighting = false
			war.tell("%s breaks off the attack on %s." % [unit.title, Theatre.PLACES[place].title], -1, war.spot(unit))
		return
	var best := -1
	for id in Theatre.PLACES[place].ways:
		var i := Theatre.index(id)
		if war.places[i].side == unit.side and not war.battalions.any(func(u): return u.side != unit.side and u.at == i and u.next == place):
			if best < 0 or _inside(war, i).size() < _inside(war, best).size():
				best = i
	if best < 0:
		return
	unit.next = best
	unit.goal = best
	unit.gone = 0
	unit.retreating = true
	unit.fighting = false
	war.tell("%s falls back from %s to %s." % [unit.title, Theatre.PLACES[place].title, Theatre.PLACES[best].title], -1, war.spot(unit))


static func _occupy(war, dt: float) -> void:
	for place in Theatre.PLACES.size():
		var site: Pieces.Site = war.places[place]
		var inside := _inside(war, place)
		if inside.is_empty() or inside[0].side == site.side:
			site.taking = maxf(0, site.taking - dt / OCCUPY) if site.taking else 0.0
		elif not inside[0].fighting:
			site.taking += dt / OCCUPY
			if site.taking >= 1:
				take(war, place, inside[0])


## A place changes hands, with what the other side could not carry away.
static func take(war, place: int, unit: Pieces.Battalion) -> void:
	var site: Pieces.Site = war.places[place]
	var loser: int = site.side
	site.side = unit.side
	site.taking = 0.0
	site.since = war.clock
	war.changed += 1
	for work in site.works:
		if war.rng.randf() < .3:
			work.health = maxf(.1, work.health - war.rng.randf_range(.2, .7))
	war.tell("%s takes %s." % [unit.title, site.title], -1, Theatre.PLACES[place].at)
	for battery in war.batteries.duplicate():
		if battery.at == place and battery.side == loser and battery.kind != "Fleet":
			_withdraw(war, battery, place)
	for squadron in war.squadrons:
		if squadron.base == place and squadron.side == loser:
			evacuate(war, squadron, place)
	war.judge()


static func _withdraw(war, battery: Pieces.Battery, place: int) -> void:
	for i in battery.vehicles.size():
		if war.rng.randf() < .4:
			war.kill(battery)
	if battery.vehicles.is_empty():
		return
	var open: Array[int] = []
	for id in Theatre.PLACES[place].ways:
		if war.places[Theatre.index(id)].side == battery.side:
			open.append(Theatre.index(id))
	if open.is_empty():
		while war.kill(battery):
			pass
		return
	war.place_battery(battery, open[war.rng.randi_range(0, open.size() - 1)])
	battery.ready = war.clock + 5400


## The jets that can fly leave for another field; those being serviced are lost.
static func evacuate(war, squadron: Pieces.Squadron, place: int) -> void:
	var left: int = squadron.resting.size() + squadron.ready * 3 / 10
	squadron.lost += left
	squadron.ready -= squadron.ready * 3 / 10
	squadron.resting.clear()
	squadron.base = war.refuge(squadron.side, place)
	war.tell("%s leaves %s for %s, %d aircraft lost on the ground." % [squadron.title, Theatre.PLACES[place].title,
		war.base_title(squadron.base), left], -1, Theatre.PLACES[place].at)


# -- The staffs -----------------------------------------------------------------------

static func _free(unit: Pieces.Battalion) -> bool:
	return unit.next < 0 and not unit.fighting and not unit.retreating


# Enemies that can reach a place next, those already on the road counted in full.
static func _threat(war, side: int, place: int) -> float:
	var sum := 0.0
	for unit in war.battalions:
		if unit.side == side:
			continue
		if unit.next == place or unit.goal == place:
			sum += strength(war, unit, false) * 1.5
		elif unit.next < 0 and Theatre.PLACES[place].id in Theatre.PLACES[unit.at].ways:
			sum += strength(war, unit, false)
	return sum


static func _guard(war, side: int, place: int) -> float:
	var sum := 0.0
	for unit in war.battalions:
		if unit.side == side and (unit.next < 0 and unit.at == place or unit.goal == place):
			sum += strength(war, unit, true)
	return sum


static func _command(war, side: int) -> void:
	_attack(war, side)
	# What stands behind the lines or in excess goes where it is wanted most.
	var line: Array[int] = []
	var want := {}
	for i in Theatre.PLACES.size():
		if war.places[i].side == side and Theatre.PLACES[i].ways.any(func(id): return war.places[Theatre.index(id)].side != side):
			line.append(i)
			want[i] = (_threat(war, side, i) + 6) * (.7 + .3 * Theatre.PLACES[i].worth) - _guard(war, side, i)
	for unit in war.battalions:
		if unit.side != side or not _free(unit) or unit.vehicles.size() * 2 < unit.full or line.is_empty():
			continue
		if war.places[unit.at].side != side:
			continue
		var value := strength(war, unit, true)
		if Theatre.PLACES[unit.at].worth > 2.3 and _guard(war, side, unit.at) - value < 10:
			continue
		var here: float = want.get(unit.at, 1e6)
		if here < 1e6 and here + value > 0: # Needed where it is.
			continue
		var best := -1
		for i in line:
			if war.battalions.filter(func(u): return u.side == side and u.goal == i).size() < CROWD and i != unit.at:
				if best < 0 or want[i] > want[best]:
					best = i
		if best >= 0 and (here == 1e6 or want[best] > here + value) and send(war, unit, best):
			want[best] -= value
			if want.has(unit.at):
				want[unit.at] += value


# The most promising attack, if any is good enough.
static func _attack(war, side: int) -> void:
	var best := {}
	var nerve: float = maxf(RECKLESS, NERVE[war.skill][side] + war.plans.temper[side] - (war.clock - war.plans.attack[side]) / 3600 * IMPATIENCE)
	for place in Theatre.PLACES.size():
		if war.places[place].side == side:
			continue
		var against := 5.0 + _support(war, 1 - side, place) * .6
		for unit in war.battalions:
			if unit.side != side and (unit.at == place and unit.next < 0 or unit.goal == place):
				against += strength(war, unit, true)
		var force: Array[Pieces.Battalion] = []
		var power := _support(war, side, place) * .6
		for unit in war.battalions: # Those already sent count too.
			if unit.side == side and unit.goal == place:
				power += strength(war, unit, false)
		for unit in _ready_for(war, side, place):
			if power / against > 2.2:
				break
			force.append(unit)
			power += strength(war, unit, false)
		if force.is_empty():
			continue
		var odds: float = power / against
		if odds < nerve:
			continue
		var score: float = Theatre.PLACES[place].worth * minf(odds, 2.5) * war.rng.randf_range(.8, 1.2)
		if best.is_empty() or score > best.score:
			best = {"score": score, "place": place, "force": force}
	if best.is_empty():
		return
	war.plans.attack[side] = war.clock
	war.plans.temper[side] = war.rng.randf_range(-.3, .2)
	for unit in best.force:
		send(war, unit, best.place)


# Whole battalions next door that their own place can spare, the strongest first.
static func _ready_for(war, side: int, place: int) -> Array:
	var out := []
	for id in Theatre.PLACES[place].ways:
		var from := Theatre.index(id)
		if war.places[from].side != side:
			continue
		var here: Array = _inside(war, from).filter(func(u): return (u.kind != "Guns" and _free(u)
			and war.clock >= u.rested and u.vehicles.size() * 10 >= u.full * 7))
		# Whoever could come in behind them. The enemy they go for is busy.
		var danger := 0.0
		for unit in war.battalions:
			if unit.side != side and unit.next < 0 and unit.at != place and id in Theatre.PLACES[unit.at].ways:
				danger += strength(war, unit, false)
		var stays := _guard(war, side, from)
		if Theatre.PLACES[from].worth > 2.3: # Never left open.
			danger = maxf(danger, 14.0)
		here.sort_custom(func(a, b): return strength(war, a, false) > strength(war, b, false))
		for unit in here:
			stays -= strength(war, unit, true)
			if stays < danger * .7:
				stays += strength(war, unit, true)
				continue
			out.append(unit)
	return out


static func _reserve(war, side: int) -> void:
	var n: int = war.plans.reserve[side]
	if n >= Theatre.plan.reserves[side].size():
		return
	var entry := -1
	for id in Theatre.plan.entries[side]:
		var place := Theatre.index(id)
		if war.places[place].side == side and not contested(war, place):
			if entry < 0 or _inside(war, place).size() < _inside(war, entry).size():
				entry = place
	if entry < 0:
		return
	war.plans.reserve[side] += 1
	var row: Array = Theatre.plan.reserves[side][n]
	war.raise(row[0], row[1], side, entry)
	war.tell("%s arrives at %s." % [row[0], Theatre.PLACES[entry].title], side, Theatre.PLACES[entry].at)


## Fresh vehicles for battalions out of the fight.
static func refit(war, dt: float) -> void:
	for unit in war.battalions:
		if unit.fighting or unit.next >= 0 or unit.vehicles.size() >= unit.full or war.places[unit.at].side != unit.side:
			continue
		unit.spared -= dt / 3600 * .9 * war.supply[unit.side]
		if unit.spared <= -1:
			unit.spared += 1
			war.replace(unit, Roster.muster(Roster.TROOPS[unit.kind].vehicles, unit.side))
