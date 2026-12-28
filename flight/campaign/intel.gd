extends RefCounted
## What our side knows of theirs. Every enemy unit carries when, where and how well it was
## last seen; news grow old. Buildings are believed to stand as they were last seen.
## The invasion knows everything: its spies are better.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")

const FRESH := 3.0 * 3600 # News are good for so long,
const WORTHLESS := 8.0 * 3600 # and are dropped after this.


## How well a unit is known at this moment, 0 to 1.
static func known(war, unit: Pieces.Unit) -> float:
	if unit.side == Theatre.BLUE:
		return 1.0
	if unit.seen == -INF:
		return 0.0
	return unit.known * (1 - clampf((war.clock - unit.seen - FRESH) / (WORTHLESS - FRESH), 0, 1))


## Where a side believes a unit to be.
static func spot(war, side: int, unit: Pieces.Unit) -> Vector2:
	return unit.seen_at if side == Theatre.BLUE and unit.side != side else war.spot(unit)


static func see(war, unit: Pieces.Unit, level: float) -> void:
	unit.known = maxf(level, known(war, unit))
	unit.seen = war.clock
	unit.seen_at = war.spot(unit)


## Everything within a circle, by whoever flies or stands over it.
static func look(war, side: int, at: Vector2, radius: float, level := 1.0) -> void:
	if side != Theatre.BLUE:
		return
	for list in [war.battalions, war.batteries]:
		for unit in list:
			if unit.side != side and war.spot(unit).distance_squared_to(at) < radius * radius:
				see(war, unit, level)
	for i in Theatre.PLACES.size():
		if war.places[i].side != side and Theatre.PLACES[i].at.distance_squared_to(at) < radius * radius:
			inspect(war, i)


static func inspect(war, place: int) -> void:
	war.places[place].scouted = war.clock
	for work in war.places[place].works:
		work.said = work.health


static func settle(war) -> void:
	for i in war.places.size():
		war.places[i].scouted = -war.rng.randf_range(1, 6) * 3600
	for battery in war.batteries:
		if battery.side == Theatre.RED and (battery.kind == "Fleet" or war.rng.randf() < .6):
			battery.seen = -war.rng.randf_range(0, 4) * 3600
			battery.seen_at = battery.spot
			battery.known = .8
	step(war)


## Every minute: the troops at the front, the radars and the crews who look out.
static func step(war) -> void:
	var coast := Theatre.index(Theatre.plan.watch)
	var watch: bool = war.effect(coast) > .3 and war.places[coast].side == Theatre.BLUE
	for i in war.places.size():
		if war.places[i].side == Theatre.BLUE:
			war.places[i].scouted = war.clock
			for work in war.places[i].works:
				work.said = work.health
	for unit in war.battalions:
		if unit.side == Theatre.BLUE:
			continue
		var at: Vector2 = war.spot(unit)
		if unit.fighting:
			see(war, unit, 1.0)
		elif war.battalions.any(func(u): return u.side == Theatre.BLUE and war.spot(u).distance_squared_to(at) < 3500.0 * 3500):
			see(war, unit, .9)
		elif known(war, unit) < .5 and war.rng.randf() < .05:
			if Theatre.PLACES[unit.at].ways.any(func(id): return war.places[Theatre.index(id)].side == Theatre.BLUE):
				see(war, unit, .55)
	for battery in war.batteries:
		if battery.side == Theatre.BLUE:
			continue
		if war.clock - battery.last < 90:
			see(war, battery, .8)
		elif battery.kind == "Fleet" and watch and battery.spot.distance_to(Theatre.PLACES[coast].at) < 24000:
			see(war, battery, .7)
	for flight in war.flights:
		if flight.side == Theatre.BLUE and flight.status in [2, 3] and flight.height < 1200 and war.rng.randf() < .35:
			look(war, flight.side, flight.at, 5000.0 if flight.task == Roster.Task.RECON else 2300.0, .9)


## The enemy batteries a side knows of along a way, those that reach farthest over it first.
## Those that see nothing of it behind their mountains only with all.
static func threats(war, side: int, route: Array, all := false) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for battery in war.batteries:
		if battery.side == side or known(war, battery) <= .05:
			continue
		var at := spot(war, side, battery)
		var reach: float = Roster.DEFENCES[battery.kind].reach
		var inside := 0.0
		var behind := 0.0 # Within its reach, but with a mountain in between.
		var eye := Grounds.eye(at)
		for i in route.size() - 1:
			var from: Vector2 = route[i].at
			var to: Vector2 = route[i + 1].at
			var steps := maxi(1, int(from.distance_to(to) / 250))
			for k in steps:
				var p := from.lerp(to, (k + .5) / steps)
				if p.distance_squared_to(at) >= reach * reach:
					continue
				var height: float = lerpf(route[i].get("height", 130.0), route[i + 1].get("height", 130.0), (k + .5) / steps)
				if Grounds.hidden(eye, Vector3(p.x, height, p.y)):
					behind += from.distance_to(to) / steps
				else:
					inside += from.distance_to(to) / steps
		if inside > 0 or all and behind > 0:
			out.append({"unit": battery.id, "title": Roster.DEFENCES[battery.kind].title, "near": Theatre.name_near(at), "inside": inside,
				"ago": war.clock - battery.seen if battery.seen != -INF else 0.0, "at": at, "floor": Roster.DEFENCES[battery.kind].floor})
	out.sort_custom(func(a, b): return a.inside > b.inside)
	return out
