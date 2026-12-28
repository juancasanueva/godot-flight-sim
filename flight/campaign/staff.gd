extends RefCounted
## The two air staffs: what they want to hit, whom they send, by which way and when. The
## plans of the player go through the same hands.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Intel := preload("res://flight/campaign/intel.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const Task := Roster.Task

const PAUSE := 300.0
const LIMIT := [[4, 4, 4], [2, 3, 4]] # Attacks a side prepares at the same time, by skill.
const CELL := 1400.0
const VALLEY := 700.0 # The same between mountains.
const FORMING := 50.0 # Seconds between the brakes and the first leg.
const OVER := 80.0 # Metres that a route keeps above the roofs.
const TRACK := 5000.0 # Length of a racetrack pattern.
const CLEAR := 20.0 # Metres over the ground at the least while climbing or coming down.
const APPROACH := 2500.0 # Metres around a field where everybody may be low.
const CLIMB := 250.0 # Metres of climb that count as much as the way itself.
const MEMORY := 200 # Views of batteries that are kept.
const HEIGHTS := {Task.AWACS: 1250.0, Task.TANKER: 1200.0, Task.CAP: 1100.0, Task.ESCORT: 1050.0, Task.SWEEP: 1100.0, Task.CAS: 700.0, Task.SEAD: 850.0}
const OFFENSIVE := [Task.SWEEP, Task.SEAD, Task.STRIKE, Task.OCA, Task.CAS, Task.INTERDICT, Task.SHIPS, Task.RECON]
static var _views := {} # What batteries see between the mountains, by where they stand and how high one flies.
static var _views_of: Theatre.Plan


static func settle(war) -> void:
	war.plans["calls"] = [0, 0]
	war.plans["codes"] = 0
	war.plans["tasking"] = [PAUSE, PAUSE * 1.5]
	for side in 2:
		_stations(war, side)
		_attacks(war, side, 1100, 7000)
	_own(war, 900, 2700)


## Every minute.
static func step(war) -> void:
	for side in 2:
		if war.clock < war.plans.tasking[side]:
			continue
		war.plans.tasking[side] = war.clock + PAUSE
		_stations(war, side)
		_attacks(war, side, 3600, 9000)
		if side == Theatre.BLUE:
			_own(war, 1500, 3600)


# -- What there is --------------------------------------------------------------------

## Jets of a squadron that nobody has asked for yet.
static func available(war, squadron: Pieces.Squadron) -> int:
	var out := squadron.ready
	for flight in war.flights:
		if flight.squadron == squadron.id and flight.status < 2:
			out -= flight.jets
	return maxi(0, out)


## All jets of a squadron: ready, being serviced and in the air.
static func owned(war, squadron: Pieces.Squadron) -> int:
	var out := squadron.ready + squadron.resting.size()
	for flight in war.flights:
		if flight.squadron == squadron.id and flight.status in [2, 3]:
			out += flight.jets
	return out


static func _pick(war, side: int, task: int, jets: int) -> Pieces.Squadron:
	var best: Pieces.Squadron
	var top := 0.0
	for squadron in war.squadrons:
		if squadron.side != side or not war.open_field(squadron.base):
			continue
		var fit := Roster.fitness(squadron.type, task)
		var free := available(war, squadron) - (2 if task not in [Task.INTERCEPT, Task.CAP] and fit > 0 and Roster.JETS[squadron.type][0] > .7 else 0)
		if fit < .3 or free < jets:
			continue
		var score: float = fit * fit * (.5 + .5 * free / squadron.full) * war.rng.randf_range(.85, 1.15)
		if score > top:
			top = score
			best = squadron
	return best


# -- Ways -----------------------------------------------------------------------------

static func point(name: String, at: Vector2, height: float, time := 0.0, stay := 0.0, track := Vector2.RIGHT) -> Dictionary:
	return {"name": name, "at": at, "height": height, "time": time, "stay": stay, "track": track}


## A way that keeps out of the reach of the batteries a side knows of, as far as it can,
## or behind a mountain at this height.
static func route(war, side: int, from: Vector2, to: Vector2, height := 900.0) -> PackedVector2Array:
	var circles := PackedVector3Array()
	for battery in war.batteries:
		if battery.side != side and (side == Theatre.RED or Intel.known(war, battery) > .1) and battery.kind != "Flak":
			var at := Intel.spot(war, side, battery)
			circles.append(Vector3(at.x, at.y, Roster.DEFENCES[battery.kind].reach + 400))
	if circles.is_empty():
		return PackedVector2Array([from, to])
	var grid := AStarGrid2D.new()
	var side_of := VALLEY if Theatre.plan.mountains else CELL
	var size := Vector2i((Theatre.BOUNDS.size / side_of).floor())
	grid.region = Rect2i(Vector2i.ZERO, size)
	grid.update()
	var danger := _danger.bind(circles)
	if Theatre.plan.mountains:
		var map := _shadows(circles, size, height)
		danger = func(at: Vector2) -> float:
			var cell := _cell(at, size, VALLEY)
			return map[cell.y * size.x + cell.x]
	for y in size.y:
		for x in size.x:
			grid.set_point_weight_scale(Vector2i(x, y), 1 + danger.call(_middle(Vector2i(x, y), side_of)))
	var cells := grid.get_id_path(_cell(from, size, side_of), _cell(to, size, side_of))
	var path := PackedVector2Array([from])
	for i in range(1, cells.size() - 1):
		path.append(_middle(cells[i], side_of))
	path.append(to)
	# Pulled tight: straight on as long as that is no more dangerous.
	var out := PackedVector2Array([from])
	var i := 0
	while i < path.size() - 1:
		var j := path.size() - 1
		while j > i + 1:
			var winding := 0.0
			for k in range(i, j):
				winding += _cost(danger, path[k], path[k + 1])
			if _cost(danger, path[i], path[j]) <= winding * 1.04 + 150:
				break
			j -= 1
		out.append(path[j])
		i = j
	return out


static func _danger(at: Vector2, circles: PackedVector3Array) -> float:
	var out := 0.0
	for c in circles:
		var d := at.distance_to(Vector2(c.x, c.y))
		if d < c.z:
			out += 2.5 + 3 * (1 - d / c.z)
	return out


# The same for every cell, where nobody is in danger behind a mountain. Over a mountain
# everybody sees a jet, and the climb takes time.
static func _shadows(circles: PackedVector3Array, size: Vector2i, height: float) -> PackedFloat32Array:
	if _views_of != Theatre.plan or _views.size() > MEMORY:
		_views_of = Theatre.plan
		_views.clear()
	if not _views.has(height):
		var climbs := PackedFloat32Array()
		for i in size.x * size.y:
			var at := _middle(Vector2i(i % size.x, i / size.x), VALLEY)
			climbs.append(maxf(height, Grounds.ridge(at, at) + OVER))
		_views[height] = climbs
	var over: PackedFloat32Array = _views[height]
	var out := PackedFloat32Array()
	for up in over:
		out.append((up - height) / CLIMB)
	for c in circles:
		var key := Vector4(c.x, c.y, c.z, height)
		if not _views.has(key):
			_views[key] = _view(c, size, over)
		var view: Array = _views[key]
		for i in view[0].size():
			out[view[0][i]] += view[1][i]
	return out


# The cells that a battery sees, and how dangerous it is there.
static func _view(circle: Vector3, size: Vector2i, over: PackedFloat32Array) -> Array:
	var cells := PackedInt32Array()
	var risks := PackedFloat32Array()
	var spot := Vector2(circle.x, circle.y)
	var eye := Grounds.eye(spot)
	var low := _cell(spot - Vector2.ONE * circle.z, size, VALLEY)
	var far := _cell(spot + Vector2.ONE * circle.z, size, VALLEY)
	for y in range(low.y, far.y + 1):
		for x in range(low.x, far.x + 1):
			var at := _middle(Vector2i(x, y), VALLEY)
			var i := y * size.x + x
			if at.distance_squared_to(spot) < circle.z * circle.z and not Grounds.hidden(eye, Vector3(at.x, over[i], at.y)):
				cells.append(i)
				risks.append(_danger(at, PackedVector3Array([circle])))
	return [cells, risks]


static func _cost(danger: Callable, from: Vector2, to: Vector2) -> float:
	var far := from.distance_to(to)
	var steps := maxi(1, int(far / 500))
	var out := 0.0
	for k in steps:
		out += far / steps * (1 + danger.call(from.lerp(to, (k + .5) / steps)))
	return out


static func _cell(at: Vector2, size: Vector2i, side: float) -> Vector2i:
	return Vector2i(((at - Theatre.BOUNDS.position) / side).floor()).clamp(Vector2i.ZERO, size - Vector2i.ONE)


static func _middle(cell: Vector2i, side: float) -> Vector2:
	return Theatre.BOUNDS.position + (Vector2(cell) + Vector2(.5, .5)) * side


# Out by one way, home by the same: the points of a flight without their times.
static func _points(war, side: int, task: int, home: Vector2, target: Vector2) -> Array[Dictionary]:
	var height: float = HEIGHTS.get(task, 900.0)
	var sneaks := task in [Task.STRIKE, Task.OCA, Task.RECON, Task.INTERDICT]
	var out := route(war, side, home, target, 130.0 if sneaks else height)
	var back := route(war, side, target, home, 130.0 if sneaks else height)
	var points: Array[Dictionary] = [point("Take-off", home, 0.0)]
	var low: bool = sneaks and not Intel.threats(war, side, Array(out).map(func(at): return {"at": at, "height": height})).is_empty()
	for i in range(1, out.size() - 1):
		points.append(point("Turn %d" % i, out[i], 130.0 if low else height))
	if task in OFFENSIVE and task != Task.SWEEP and out[-2].distance_to(target) > 9000:
		points.append(point("Run-in", target.lerp(out[-2], 6000 / target.distance_to(out[-2])), 130.0 if low else height))
	points.append(point({Task.CAP: "Station", Task.AWACS: "Station", Task.TANKER: "Station"}.get(task, "Target"), target, 350.0 if low else height))
	for i in range(1, back.size() - 1):
		points.append(point("Way home %d" % i if back.size() > 3 else "Way home", back[i], 130.0 if low else height))
	points.append(point("Landing", home, 0.0))
	lift(points)
	return points


## Puts the points of a way high enough: both legs of a point lead over the roofs and the
## mountains, and so do the climb, the way down and the track that somebody flies. A point
## that was lifted keeps the height it was meant to have, for when it is moved to lower ground.
static func lift(route: Array, first := 1) -> void:
	for i in range(first, route.size() - 1):
		var point: Dictionary = route[i]
		var meant: float = point.get("meant", point.height)
		var over := maxf(_top(route[i - 1].at, point.at), _top(point.at, route[i + 1].at))
		if point.stay:
			over = maxf(over, Grounds.ridge(point.at, point.at + point.track * TRACK))
		over += OVER
		if i == 1:
			over = maxf(over, _slope(route, 1, true))
		if i == route.size() - 2:
			over = maxf(over, descent(route))
		point.height = maxf(meant, over)
		if point.height > meant:
			point.meant = meant
		else:
			point.erase("meant")


## How high the last point before the landing has to be, so that the way down clears the ground.
static func descent(route: Array) -> float:
	return _slope(route, route.size() - 1, false)


# The height of the point in the air at one end of a leg, with a field at the other end.
static func _slope(route: Array, i: int, up: bool) -> float:
	var out := 0.0
	if not Grounds.hilly():
		return out
	var from: Vector2 = route[i - 1].at
	var to: Vector2 = route[i].at
	var steps := int(from.distance_to(to) / 50)
	for k in range(1, steps):
		var w := float(k) / steps
		var at := from.lerp(to, w)
		var share := Pieces.change(route, i, w)
		share = share if up else 1 - share
		if share < 1 and at.distance_to(from if up else to) > APPROACH:
			out = maxf(out, (Grounds.ground(at) + CLEAR) / share)
	return out


static func _top(from: Vector2, to: Vector2) -> float:
	return maxf(Grounds.roof(from, to), Grounds.ridge(from, to))


# Seconds from the brakes to the target.
static func _travel(points: Array[Dictionary]) -> float:
	var out := FORMING
	for i in points.size() - 1:
		if points[i].name in ["Target", "Station"]:
			break
		out += maxf(5, points[i].at.distance_to(points[i + 1].at) / Roster.CRUISE)
	return out


# -- Orders ---------------------------------------------------------------------------

static func _package(war, side: int, task: int, what: String, target: int, at: Vector2) -> Pieces.Package:
	var package := Pieces.Package.new()
	war.enlist(package, "", side)
	war.plans.codes += 1
	package.code = "%s%03d" % ["AB"[side], war.plans.codes % 1000]
	package.task = task
	package.what = what
	package.target = target
	package.at = at
	package.title = Roster.PURPOSE[task] % subject(war, package)
	war.packages.append(package)
	return package


static func subject(war, package: Pieces.Package) -> String:
	if package.what == "work":
		return Theatre.PLACES[package.target].title
	if package.what == "unit":
		var unit: Pieces.Unit = war.unit(package.target)
		return "%s near %s" % [unit.title, Theatre.name_near(package.at)] if unit else Theatre.name_near(package.at)
	return Theatre.name_near(package.at)


static func _flight(war, package: Pieces.Package, squadron: Pieces.Squadron, task: int, jets: int, points: Array[Dictionary], on: float,
		stay: float) -> Pieces.Flight:
	var flight := Pieces.Flight.new()
	war.enlist(flight, _callsign(war, package.side, task), package.side)
	flight.package = package.id
	flight.squadron = squadron.id
	flight.type = squadron.type
	flight.task = task
	flight.jets = jets
	flight.full = jets
	flight.shots = 12 if task in Roster.FIGHTERS else 5
	flight.stores = Roster.stores(squadron.type, task, package.side)
	flight.on = on
	flight.leave = on - _travel(points)
	var time := flight.leave + FORMING
	points[0].time = flight.leave
	for i in range(1, points.size()):
		time += maxf(5, points[i - 1].at.distance_to(points[i].at) / Roster.CRUISE)
		if points[i].name in ["Target", "Station"]:
			time = on
			var lap := 2 * TRACK / Roster.CRUISE
			flight.stay = snappedf(stay, lap) if stay else 0.0
			points[i].stay = flight.stay
			points[i].track = Vector2.UP if task == Task.AWACS else Vector2.RIGHT.rotated(war.rng.randf_range(-.6, .6))
			lift(points)
			points[i].time = time
			time += flight.stay
			continue
		points[i].time = time
	flight.home = points[-1].time
	flight.route = points
	flight.at = points[0].at
	package.flights.append(flight.id)
	package.on = maxf(package.on, on)
	war.flights.append(flight)
	return flight


static func _callsign(war, side: int, task: int) -> String:
	while true:
		var n: int = war.plans.calls[side]
		war.plans.calls[side] += 1
		var names: Array = Roster.CALLSIGNS[side]
		var title: String = "%s %d" % [names[n % names.size()], 1 + n / names.size() % 8]
		if task in Roster.SUPPORT:
			title = "%s %d" % [Roster.SUPPORT_CALLS[task][side], 1 + n % 9]
		if not war.flights.any(func(f): return f.title == title):
			return title
	return ""


## An order in words: task, what ("work", "unit" or "area"), target (index of a place, id
## of a unit) or at, squadron, jets, leave (not before), helpers (tasks). Gives the
## package, or the reason why not.
static func order(war, wish: Dictionary) -> Variant:
	var squadron: Pieces.Squadron = war.squadron(wish.squadron)
	if squadron == null:
		return "There is no such squadron."
	var side := squadron.side
	if Roster.fitness(squadron.type, wish.task) <= 0:
		return "The %s cannot fly this task." % Roster.label(squadron.type)
	if wish.jets < 1 or available(war, squadron) < wish.jets:
		return "%s has %d aircraft ready." % [squadron.title, available(war, squadron)]
	if not war.open_field(squadron.base):
		return "The runway of %s is closed." % war.base_title(squadron.base)
	var at: Vector2 = wish.get("at", Vector2.ZERO)
	if wish.what == "work":
		if war.places[wish.target].side == side:
			return "%s is ours." % Theatre.PLACES[wish.target].title
		at = Theatre.PLACES[wish.target].at
	elif wish.what == "unit":
		var unit: Pieces.Unit = war.unit(wish.target)
		if unit == null or side == Theatre.BLUE and Intel.known(war, unit) == 0:
			return "Nobody knows where they are."
		if unit.side == side:
			return "They are ours."
		at = Intel.spot(war, side, unit)
	var points := _points(war, side, wish.task, war.base_at(squadron.base, side), at)
	var on: float = maxf(war.clock + 60, wish.leave) + _travel(points)
	# Whoever comes along may live farther away.
	var party := []
	var package := _package(war, side, wish.task, wish.what, wish.get("target", -1), at)
	package.ours = wish.get("ours", false)
	var stay := 1500.0 if wish.task == Task.CAP else (300.0 if wish.task == Task.SWEEP else 0.0)
	var main := _flight(war, package, squadron, wish.task, wish.jets, points, on, stay)
	for task in wish.helpers:
		var helper := _pick(war, side, task, 2)
		if helper:
			var way := _points(war, side, task, war.base_at(helper.base, side), at)
			party.append([helper, task, way])
			on = maxf(on, war.clock + 120 + _travel(way))
	if on > main.on:
		_shift(main, on - main.on)
		package.on = on
	for row in party:
		var early := 60.0 if row[1] == Task.SEAD else 30.0
		_flight(war, package, row[0], row[1], 2, row[2], on - early, 90.0)
	return package


static func _shift(flight: Pieces.Flight, by: float) -> void:
	flight.leave += by
	flight.on += by
	flight.home += by
	for place in flight.route:
		place.time += by


## Takes a package back, as far as it is still on the ground.
static func cancel(war, package: Pieces.Package) -> void:
	for id in package.flights.duplicate():
		var flight: Pieces.Flight = war.flight(id)
		if flight.status < 2 and not flight.live:
			war.flights.erase(flight)
			package.flights.erase(id)
	if package.flights.is_empty():
		war.packages.erase(package)


## Two or more fighters against an intruder, at once.
static func scramble(war, side: int, prey: Pieces.Flight) -> bool:
	var squadron := _pick(war, side, Task.INTERCEPT, 2)
	if squadron == null or war.base_at(squadron.base, side).distance_to(prey.at) > 32000:
		return false
	var home: Vector2 = war.base_at(squadron.base, side)
	var package := _package(war, side, Task.INTERCEPT, "flight", prey.id, prey.at)
	var points: Array[Dictionary] = [point("Take-off", home, 0.0), point("Target", prey.at, 900.0), point("Landing", home, 0.0)]
	var jets := 4 if prey.jets > 2 and available(war, squadron) >= 6 else 2
	var flight := _flight(war, package, squadron, Task.INTERCEPT, jets, points, war.clock + 90 + _travel(points), 0.0)
	war.tell("%s scrambles from %s against %s." % [flight.title, war.base_title(squadron.base),
		prey.title if side == Theatre.RED else "a contact near " + Theatre.name_near(prey.at)], side, home)
	return true


# -- The tasking order ----------------------------------------------------------------

static func _stations(war, side: int) -> void:
	for n in Theatre.plan.stations[side].size():
		var row: Array = Theatre.plan.stations[side][n]
		if side == Theatre.RED and war.skill == 0 and n == 1:
			continue
		var end := -1.0
		for flight in war.flights:
			if flight.side == side and flight.task == row[0] and flight.status <= 2 and war.package(flight.package).target == n \
					and not war.package(flight.package).ours:
				end = maxf(end, flight.on + flight.stay)
		if end > war.clock + 2700:
			continue
		var squadron := _pick(war, side, row[0], 1 if row[0] in Roster.SUPPORT else 2)
		if squadron == null:
			continue
		var points := _points(war, side, row[0], war.base_at(squadron.base, side), row[1])
		var on: float = maxf(end - 60, war.clock + 240 + _travel(points))
		if end < 0 and row[0] == Task.CAP:
			on += war.rng.randf_range(300, 1500)
		var package := _package(war, side, row[0], "area", n, row[1])
		_flight(war, package, squadron, row[0], 1 if row[0] in Roster.SUPPORT else 2, points, on, row[2])


## Everything worth an attack as one side sees it: task, what, target, at, value.
static func ideas(war, side: int) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for i in Theatre.PLACES.size():
		var site: Pieces.Site = war.places[i]
		if site.side == side:
			continue
		var plan := Theatre.PLACES[i]
		var good: float = said(war, i) if side == Theatre.BLUE else war.effect(i)
		match plan.kind:
			Theatre.Kind.AIRFIELD:
				var jets: int = war.squadrons.reduce(func(n, s): return n + (s.ready + s.resting.size() if s.base == i else 0), 0)
				var strip: float = war.runway(i) if side == Theatre.RED else _strip(war, i)
				if strip > .5 and jets:
					out.append(_idea(Task.OCA, "work", i, plan.at, 1.0 + jets * .06))
				elif good > .3:
					out.append(_idea(Task.STRIKE, "work", i, plan.at, 1.1 * good))
			Theatre.Kind.RADAR: out.append(_idea(Task.STRIKE, "work", i, plan.at, 2.1 * good if good > .35 else 0.0))
			Theatre.Kind.HEADQUARTERS, Theatre.Kind.DEPOT, Theatre.Kind.PORT: out.append(_idea(Task.STRIKE, "work", i, plan.at, 1.5 * good * good))
			Theatre.Kind.POWER: out.append(_idea(Task.STRIKE, "work", i, plan.at, .9 * good * good))
		if side == Theatre.BLUE:
			out.append(_idea(Task.RECON, "work", i, plan.at, .35 + clampf((war.clock - site.scouted) / 3600 / 8, 0, 1) * .9 * sqrt(plan.worth)))
	for unit in war.battalions:
		if unit.side == side or side == Theatre.BLUE and Intel.known(war, unit) < .3:
			continue
		var share: float = float(unit.vehicles.size()) / unit.full
		var near: bool = unit.fighting or unit.next >= 0 and war.places[unit.next].side == side
		out.append(_idea(Task.CAS if near else Task.INTERDICT, "unit", unit.id, Intel.spot(war, side, unit), share * (2.3 if near else 1.2)))
	for battery in war.batteries:
		if battery.side == side or side == Theatre.BLUE and Intel.known(war, battery) < .15:
			continue
		var value: float = {"Long": 2.5, "Medium": 1.9, "Point": 1.1, "Flak": .5, "Fleet": 1.7, "Patriot": 2.0, "Avenger": .8}[battery.kind]
		if war.reach(battery) == 0 and side == Theatre.RED:
			value *= .3
		out.append(_idea(Task.SHIPS if battery.kind == "Fleet" else Task.SEAD, "unit", battery.id, Intel.spot(war, side, battery), value))
	out.append(_idea(Task.SWEEP, "area", -1, Theatre.plan.sweeps[side], .9))
	return out


static func _idea(task: int, what: String, target: int, at: Vector2, value: float) -> Dictionary:
	return {"task": task, "what": what, "target": target, "at": at, "value": value}


## How much of a place stands according to the last pictures.
static func said(war, place: int) -> float:
	var sum := 0.0
	var full := 0.0
	for work in war.places[place].works:
		sum += work.said
		full += 1
	return sum / full if full else 0.0


static func _strip(war, place: int) -> float:
	var strips: Array = war.places[place].works.filter(func(w): return w.model == "Runway")
	return strips.reduce(func(n, w): return n + w.said, 0.0) / maxi(1, strips.size())


static func _attacks(war, side: int, soonest: float, latest: float) -> void:
	var due: Array = war.packages.filter(func(p): return p.side == side and p.task in OFFENSIVE and p.on > war.clock and not p.ours)
	var left: int = LIMIT[side][war.skill] - due.size()
	if left <= 0:
		return
	var list := ideas(war, side)
	for idea in list:
		idea.value *= war.rng.randf_range(.65, 1.35)
	for n in left:
		_launch(war, side, list, null, soonest, latest)


# Sends whoever fits against the best idea left; a squadron given goes itself.
static func _launch(war, side: int, list: Array, own: Pieces.Squadron, soonest: float, latest: float) -> bool:
	list = list.filter(func(i): return i.value > .3 and not war.packages.any(func(p): return (p.side == side and p.task == i.task
		and p.what == i.what and p.target == i.target and p.on > war.clock - 900)))
	list.sort_custom(func(a, b): return a.value > b.value)
	for idea in list.slice(0, 12):
		var jets := 1 if idea.task == Task.RECON else (4 if idea.task in [Task.STRIKE, Task.OCA, Task.SEAD] else 2)
		var squadron := own
		if own:
			if Roster.fitness(own.type, idea.task) < .5:
				continue
			jets = mini(jets, available(war, own))
		else:
			squadron = _pick(war, side, idea.task, jets)
			if squadron == null and jets > 2:
				jets = 2
				squadron = _pick(war, side, idea.task, jets)
		if squadron == null or jets < 1:
			continue
		var helpers := []
		if idea.task in [Task.STRIKE, Task.OCA]:
			var straight := [{"at": war.base_at(squadron.base, side), "height": 900.0}, {"at": idea.at, "height": 900.0}]
			if not war.airfields(1 - side).is_empty():
				helpers.append(Task.ESCORT)
			if not Intel.threats(war, side, straight).filter(func(t): return t.floor > 40).is_empty():
				helpers.append(Task.SEAD)
		var made = order(war, {"task": idea.task, "what": idea.what, "target": idea.target, "at": idea.at, "squadron": squadron.id, "jets": jets,
			"leave": war.clock + war.rng.randf_range(soonest, latest), "helpers": helpers})
		if made is Pieces.Package:
			list.erase(idea)
			return true
	return false


# The player's squadron always has something in the book.
static func _own(war, soonest: float, latest: float) -> void:
	for squadron in war.squadrons:
		if not squadron.own or not war.open_field(squadron.base):
			continue
		var due: int = war.flights.filter(func(f): return f.squadron == squadron.id and f.status == 0).size()
		if due >= 2 or available(war, squadron) < 2:
			continue
		if not _launch(war, squadron.side, ideas(war, squadron.side), squadron, soonest, latest) and Roster.fitness(squadron.type, Task.CAP) > 0:
			var row: Array = Theatre.plan.stations[squadron.side][war.rng.randi_range(0, 1)]
			order(war, {"task": Task.CAP, "what": "area", "target": -1, "at": row[1] + Vector2(1500, 1500), "squadron": squadron.id, "jets": 2,
				"leave": war.clock + war.rng.randf_range(soonest, latest), "helpers": []})
