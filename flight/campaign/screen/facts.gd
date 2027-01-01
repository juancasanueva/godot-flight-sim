extends RefCounted
## What the screen may say, and in which words. Everything about the enemy passes through
## here: units only as intelligence knows them, flights only while a radar has them,
## buildings as they stood on the last pictures.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Intel := preload("res://flight/campaign/intel.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const Task := Roster.Task

const HEARD := .05 # Intelligence below this is no intelligence.
const ECHO := 90.0 # Seconds a radar contact stays on the map.
const COUNTED := 900.0 # So long a count of vehicles is good.
const NAUTICAL := 1852.0
const FOOT := .3048
## What each weapon is. ASRAAM, IRIS-T and Meteor stand in wars saved before the jets got their own names.
const STORES := {"AIM-9": "Heat seeking missile", "AIM-9M": "Heat seeking missile", "AIM-9X": "Heat seeking missile",
	"Magic 2": "Heat seeking missile", "R-60": "Heat seeking missile", "R-60M": "Heat seeking missile", "R-73": "Heat seeking missile", "R-74M2": "Heat seeking missile",
	"ASRAAM": "Heat seeking missile", "IRIS-T": "Heat seeking missile",
	"AIM-7": "Radar guided missile", "AIM-54": "Radar guided missile, long reach", "AIM-120": "Radar guided missile",
	"MICA": "Heat seeking or radar missile", "R-27R": "Radar guided missile", "R-77": "Radar guided missile", "R-77M": "Radar guided missile, long reach",
	"R-98": "Radar guided missile", "R-3R": "Radar guided missile", "Meteor": "Radar guided missile, long reach",
	"AGM-88": "Missile against radars", "GBU-24": "Laser guided bomb", "AASM": "Guided bomb with a rocket motor",
	"FAB-500": "Free falling bomb", "S-24": "Heavy rocket, unguided", "Exocet": "Missile against ships", "AGM-65": "Missile against vehicles", "Camera pod": "For reconnaissance"}


# -- Numbers in words -----------------------------------------------------------------

static func miles(metres: float) -> String:
	return "%.1f nm" % (metres / NAUTICAL)


static func feet(metres: float) -> String:
	var n := int(roundf(metres / FOOT / 50) * 50)
	return "%d,%03d ft" % [n / 1000, n % 1000] if n >= 1000 else "%d ft" % n


static func ago(seconds: float) -> String:
	if seconds < 90:
		return "just now"
	if seconds < 5400:
		return "%d min ago" % roundi(seconds / 60)
	return "%d h ago" % roundi(seconds / 3600)


static func many(n: int, one: String, more := "") -> String:
	return "%d %s" % [n, one if n == 1 else (more if more else one + "s")]


static func listing(words: Array) -> String:
	return ", ".join(PackedStringArray(words))


# -- Seats ----------------------------------------------------------------------------

## How many seats of a flight the player can choose from.
static func open_seats(_war: War, flight: Pieces.Flight) -> int:
	if flight == null or flight.side != Theatre.BLUE or flight.live or flight.status >= Skies.OUT:
		return 0
	return 0 if flight.task in Roster.SUPPORT or Roster.JETS[flight.type][0] == 0 else flight.jets


## One seat in the whole war. False when that one cannot be had.
static func take(war: War, flight: Pieces.Flight, seat: int) -> bool:
	if seat < 0 or seat >= open_seats(war, flight):
		return false
	for other in war.flights:
		if not other.live:
			other.seat = -1
	flight.seat = seat
	return true


# -- Our flights ----------------------------------------------------------------------

static func status(war: War, flight: Pieces.Flight) -> String:
	if flight.status == Skies.OUT and flight.stay > 0 and war.clock >= flight.on:
		return "On station"
	if flight.status == Skies.OUT and flight.task == Task.INTERCEPT:
		return "In pursuit"
	if flight.status < Skies.OUT and flight.delays > 0:
		return "Delayed"
	return Skies.STATUS[flight.status]


static func own(war: War) -> Pieces.Squadron:
	for squadron in war.squadrons:
		if squadron.own:
			return squadron
	return null


static func home(war: War, flight: Pieces.Flight) -> String:
	var squadron := war.squadron(flight.squadron)
	return "%s, %s" % [squadron.title, base(war, squadron.base)] if squadron else ""


## Short names for the lists.
static func base(war: War, place: int) -> String:
	return Theatre.plan.short.get(war.base_title(place), war.base_title(place))


static func aircraft(flight: Pieces.Flight) -> String:
	var n := flight.jets if flight.status < Skies.LANDED and flight.jets > 0 else flight.full
	return "%d %s" % [n, Roster.label(flight.type)]


## Our packages with their flights: what is still to come first, what is over last.
static func packages(war: War, test: Callable) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for package in war.packages:
		if package.side != Theatre.BLUE:
			continue
		var flights := []
		var over := true
		var leave := INF
		for id in package.flights:
			var flight := war.flight(id)
			if flight and test.call(flight):
				flights.append(flight)
			if flight:
				over = over and flight.status >= Skies.LANDED
				leave = minf(leave, flight.leave)
		if flights.is_empty():
			continue
		var station := package.task in [Task.CAP, Task.AWACS, Task.TANKER]
		out.append({"id": package.id, "code": package.code, "title": package.title, "flights": flights, "over": over, "ours": package.ours,
			"leave": leave, "when": ("On station " if station else "On target ") + War.hour(package.on)})
	out.sort_custom(func(a, b): return [a.over, -a.leave if a.over else a.leave, a.id] < [b.over, -b.leave if b.over else b.leave, b.id])
	return out


## The legs of a flight: number, name, time, height and miles from the point before.
static func steerpoints(flight: Pieces.Flight) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for i in flight.route.size():
		var point := flight.route[i]
		out.append({"n": i + 1, "name": point.name, "time": War.hour(point.time), "height": feet(point.height) if point.height > 0 else "",
			"leg": miles(point.at.distance_to(flight.route[i - 1].at)) if i else "",
			"stay": "until " + War.hour(point.time + point.stay) if point.stay > 0 else ""})
	return out


## The way as a line of points with height and distance flown, for the profile and the threats.
static func profile(route: Array) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var gone := 0.0
	for i in route.size():
		if i == 0:
			out.append({"at": route[0].at, "height": route[0].height, "far": 0.0, "point": 0})
			continue
		var a: Dictionary = route[i - 1]
		var b: Dictionary = route[i]
		var far: float = a.at.distance_to(b.at)
		var steps := maxi(1, int(far / 400))
		for k in range(1, steps + 1):
			var w := float(k) / steps
			out.append({"at": a.at.lerp(b.at, w), "height": Pieces.height(route, i, w), "far": gone + far * w,
				"point": i if k == steps else -1})
		gone += far
	return out


## The known batteries on a way, in plain words, the worst first.
static func threats(war: War, route: Array) -> Array[Dictionary]:
	var way := profile(route)
	var out: Array[Dictionary] = []
	for row in Intel.threats(war, Theatre.BLUE, route, true):
		var unit := war.unit(row.unit)
		var reach: float = Roster.DEFENCES[unit.kind].reach
		var high := 0.0 # How much of the way inside is high enough for its radar.
		var eye := Grounds.eye(row.at)
		for i in range(1, way.size()):
			if way[i].at.distance_squared_to(row.at) < reach * reach and way[i].height - Grounds.ground(way[i].at) > row.floor \
					and not Grounds.hidden(eye, Vector3(way[i].at.x, way[i].height, way[i].at.y)):
				high += way[i].far - way[i - 1].far
		var words := "%s, you go %s inside its reach" % [row.title, miles(row.inside)]
		if row.inside <= 0:
			words = "%s, the mountains hide you" % row.title
		elif high <= 0:
			words = "%s, you pass below its radar" % row.title
		elif high < row.inside * .7:
			words = "%s, inside its reach, %s of it high" % [row.title, miles(high)]
		out.append({"unit": row.unit, "title": row.title, "words": words, "low": high <= 0, "at": row.at, "reach": reach, "floor": row.floor,
			"news": "%s near %s, seen %s" % [unit.title, row.near, ago(row.ago)], "inside": row.inside})
	out.sort_custom(func(a, b): return [a.low, -a.inside] < [b.low, -b.inside])
	return out


## Who flies for whom: the others of the package, radar planes and tankers on station then.
static func partners(war: War, flight: Pieces.Flight) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var package := war.package(flight.package)
	if package == null:
		return out
	for id in package.flights:
		var other := war.flight(id)
		if other and other != flight:
			out.append({"id": id, "role": {Task.SEAD: "SEAD", Task.ESCORT: "Escort"}.get(other.task, "With you"),
				"words": "%s, %s, on target %s" % [other.title, aircraft(other), War.hour(other.on)]})
	for other in war.flights:
		if other.side == flight.side and other != flight and other.task in Roster.SUPPORT and other.status <= Skies.OUT \
				and other.on < flight.home and other.on + other.stay > flight.leave:
			out.append({"id": other.id, "role": "AWACS" if other.task == Task.AWACS else "Tanker",
				"words": "%s, %s, from %s to %s" % [other.title, aircraft(other), War.hour(other.on), War.hour(other.on + other.stay)]})
	return out


static func awacs(war: War) -> String:
	var next := INF
	for flight in war.flights:
		if flight.side == Theatre.BLUE and flight.task == Task.AWACS and flight.status <= Skies.OUT:
			if flight.status == Skies.OUT and war.clock >= flight.on - 60:
				return "AWACS on station"
			next = minf(next, flight.on)
	return "AWACS from " + War.hour(next) if next < INF else "No AWACS"


# -- The enemy, and our own on the ground ---------------------------------------------

## Radar contacts: where they were last seen, and nothing else.
static func contacts(war: War) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for flight in war.flights:
		if flight.side == Theatre.RED and flight.status in [Skies.OUT, Skies.BACK] and war.clock - flight.seen < ECHO:
			out.append({"id": flight.id, "at": flight.seen_at, "ago": war.clock - flight.seen})
	return out


static func knows(war: War, unit: Pieces.Unit) -> bool:
	return unit.side == Theatre.BLUE or Intel.known(war, unit) > HEARD


## Every unit that may be shown, as it may be shown. Strength is -1 when nobody can count.
static func units(war: War) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for list in [war.battalions, war.batteries]:
		for unit: Pieces.Unit in list:
			if not knows(war, unit):
				continue
			var blue := unit.side == Theatre.BLUE
			var old := 0.0 if blue else war.clock - unit.seen
			var fresh := old < COUNTED
			var row := {"id": unit.id, "side": unit.side, "kind": unit.kind, "title": unit.title, "at": Intel.spot(war, Theatre.BLUE, unit),
				"known": Intel.known(war, unit), "ago": old, "battery": unit is Pieces.Battery, "to": -1, "attack": false, "fighting": false,
				"strength": float(unit.vehicles.size()) / unit.full if fresh else -1.0, "count": unit.vehicles.size() if fresh else -1, "full": unit.full}
			if unit is Pieces.Battalion and fresh and unit.next >= 0:
				row.to = unit.next
				row.attack = war.places[unit.next].side != unit.side
			if unit is Pieces.Battalion and fresh:
				row.fighting = unit.fighting
			out.append(row)
	return out


static func kind_title(kind: String) -> String:
	if Roster.TROOPS.has(kind):
		return Roster.TROOPS[kind].title.capitalize().replace(" Battalion", " battalion")
	return Roster.DEFENCES[kind].title


## What a unit does, for the lists and the tags on the map.
static func doing(war: War, row: Dictionary) -> String:
	if row.fighting:
		return "In battle near " + near(row.at)
	if row.to >= 0:
		return ("Attacks " if row.attack else "On the way to ") + brief(Theatre.PLACES[row.to].title)
	if row.side == Theatre.RED:
		return "Seen near %s" % near(row.at)
	if row.battery:
		var battery: Pieces.Battery = war.unit(row.id)
		if war.clock < battery.ready:
			return "On the move, ready at " + War.hour(battery.ready)
		if war.reach(battery) == 0:
			return "Out of action"
		return "Ready, " + many(battery.rounds, "missile")
	return "Holds " + near(row.at)


static func near(at: Vector2) -> String:
	return brief(Theatre.name_near(at))


## A name for a narrow column.
static func brief(title: String) -> String:
	return title.replace("International", "Intl")


## An airfield as we know it: open, how good its runways are, and how old that is.
static func airfield(war: War, place: int) -> Dictionary:
	var site := war.places[place]
	var strip := 0.0
	var strips := 0
	for work in site.works:
		if work.model == "Runway":
			strip += work.said
			strips += 1
	strip /= maxi(1, strips)
	return {"place": place, "side": site.side, "open": strip > War.OPEN, "runway": strip, "ago": maxf(0, war.clock - site.scouted)}


## How much of a place stands, as far as we know, and in words.
static func stands(war: War, place: int) -> float:
	var full := 0.0
	var sum := 0.0
	for work in war.places[place].works:
		full += 1
		sum += work.said
	return sum / full if full else 1.0


## The parts of a place that are damaged or gone on the last pictures.
static func damage(war: War, place: int) -> String:
	var gone := {}
	for work in war.places[place].works:
		if work.said < .5 and work.model != "Runway":
			gone[work.model] = gone.get(work.model, 0) + 1
	var words := []
	if Theatre.PLACES[place].kind == Theatre.Kind.AIRFIELD:
		var field := airfield(war, place)
		words.append("Runway open" if field.open else "Runway closed")
	if gone:
		words.append(Skies.score(gone) + " destroyed")
	elif war.places[place].works:
		words.append("no buildings lost" if words else "No buildings lost")
	return listing(words)


# -- News -----------------------------------------------------------------------------

## The diary without what only they know. Good, bad or neither, for the colour.
static func news(war: War, since := -1.0) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for row in war.diary:
		if row.side != Theatre.RED and row.time > since:
			out.append({"time": row.time, "text": row.text, "at": row.at, "good": tone(war, row)})
	return out


static func tone(war: War, row: Dictionary) -> int:
	if war.over == War.DEFEAT and row.text == Theatre.plan.lost:
		return -1
	var who: String = row.text.get_slice(" ", 0)
	var side := -1
	if who in Roster.CALLSIGNS[0] or who in ["Magic", "Texaco"]:
		side = Theatre.BLUE
	elif who in Roster.CALLSIGNS[1] or who in ["Mainstay", "Bakinets"]:
		side = Theatre.RED
	else:
		for one in 2:
			if _titles(one).any(func(title): return row.text.begins_with(title)):
				side = one
	var bad: bool = " loses " in row.text or " is destroyed" in row.text or " breaks off" in row.text or " falls back" in row.text \
		or " leaves " in row.text or " is cancelled" in row.text
	var good: bool = " strikes " in row.text or " destroys " in row.text or " takes " in row.text or " pictures " in row.text
	if side < 0:
		# A place: closed is only told to whom it helps, open only to its owner.
		return 1 if " is closed" in row.text or " open again" in row.text else 0
	if not bad and not good:
		return 0
	return (1 if good else -1) * (1 if side == Theatre.BLUE else -1)


static var _names := [[], []]
static var _city := ""

# The titles of all units that can appear, longest first.
static func _titles(side: int) -> Array:
	if _city != Theatre.plan.city:
		_city = Theatre.plan.city
		_names = [[], []]
	if _names[side].is_empty():
		for list in [Theatre.plan.battalions(2), Theatre.plan.batteries(2), Theatre.plan.reserves, Theatre.plan.squadrons(2)]:
			for row in list[side]:
				_names[side].append(row[0])
		if side == Theatre.RED:
			_names[side].append_array(Theatre.plan.fleets.map(func(f): return f[0]))
	return _names[side]
