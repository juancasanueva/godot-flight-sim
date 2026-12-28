extends RefCounted
## The campaign: one clock, two sides, everything that moves and everything that burns.
## Works in steps of a quarter of a minute and never looks at the screen, so it runs as
## well at 120 times the clock as behind a sortie. Same seed, same war.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const Land := preload("res://flight/campaign/land.gd")
const Staff := preload("res://flight/campaign/staff.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Intel := preload("res://flight/campaign/intel.gd")

const VERSION := 1
const TICK := 15.0
const DAWN := 5.0 * 3600 + 40 * 60 # The war begins at twenty to six.
const MONTHS := ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
const CARRIER := -1 # Bases that are no place on the board.
const AWAY := -2
const SCARS := 160
const NEWS := 400
const OPEN := .5 # A runway in better shape than this can be used.
enum { RUNNING, VICTORY, DEFEAT }

var clock := 0.0 # Seconds since the war began.
var skill := 1
var serial := 0
var over := RUNNING
var places: Array[Pieces.Site] = []
var battalions: Array[Pieces.Battalion] = []
var batteries: Array[Pieces.Battery] = []
var squadrons: Array[Pieces.Squadron] = []
var packages: Array[Pieces.Package] = []
var flights: Array[Pieces.Flight] = []
var diary: Array[Dictionary] = [] # time, text, side it is good for (or -1), at
var told := 0 # Entries since the game started; the diary keeps only the last ones.
var scars: Array[Dictionary] = [] # model, at, turn, time
var history: Array[Dictionary] = []
var supply: Array[float] = [1.0, 1.0]
var pilot := {"sorties": 0, "seconds": 0.0, "air": 0, "ground": 0, "lost": 0, "score": 0, "landings": 0}
var plans := {} # What each staff has in mind, see land.gd and staff.gd.
var changed := 0 # Grows with every change of ground, for whoever draws it.
var rng := RandomNumberGenerator.new()
## For tests: no air war, and no orders on the ground but those given by hand.
var quiet_skies := false
var orders := true

var _rest := 0.0


func begin(difficulty: int, own: String, seed := 0) -> void:
	rng.seed = seed if seed else randi()
	skill = difficulty
	for i in Theatre.PLACES.size():
		var plan := Theatre.PLACES[i]
		var site := Pieces.Site.new()
		site.id = i
		site.title = plan.title
		site.side = plan.side
		site.works = Grounds.works(i)
		places.append(site)
	base("Skyline Squadron", own, Theatre.BLUE, Theatre.plan.home, 12).own = true
	var lists := Theatre.plan.squadrons(skill)
	for side in 2:
		for row in lists[side]:
			base(row[0], row[1], side, row[2], row[3])
	lists = Theatre.plan.battalions(skill)
	for side in 2:
		for row in lists[side]:
			raise(row[0], row[1], side, Theatre.index(row[2]))
	lists = Theatre.plan.batteries(skill)
	for side in 2:
		for row in lists[side]:
			emplace(row[0], row[1], side, Theatre.index(row[2]))
	for row in Theatre.plan.fleets:
		var fleet := emplace(row[0], "Fleet", Theatre.RED, Theatre.index(Theatre.plan.fleet_home))
		fleet.round_trip = PackedVector2Array(row[1])
		fleet.spot = row[1][0]
	Land.settle(self)
	Intel.settle(self)
	Staff.settle(self)
	tell(Theatre.plan.opening, -1)
	_survey()


# -- The pieces -----------------------------------------------------------------------

func enlist(piece: Pieces.Piece, title: String, side: int) -> void:
	serial += 1
	piece.id = serial
	piece.title = title
	piece.side = side


func base(title: String, type: String, side: int, at: String, jets: int) -> Pieces.Squadron:
	var squadron := Pieces.Squadron.new()
	enlist(squadron, title, side)
	squadron.type = type
	squadron.base = {"carrier": CARRIER, "away": AWAY}.get(at, -3)
	if squadron.base == -3:
		squadron.base = Theatre.index(at)
	squadron.ready = jets
	squadron.full = jets
	squadrons.append(squadron)
	return squadron


func raise(title: String, kind: String, side: int, at: int) -> Pieces.Battalion:
	var unit := Pieces.Battalion.new()
	enlist(unit, title, side)
	unit.kind = kind
	unit.at = at
	unit.goal = at
	unit.vehicles = Roster.muster(Roster.TROOPS[kind].vehicles, side)
	unit.full = unit.vehicles.size()
	unit.raised = clock
	unit.dug = .5
	battalions.append(unit)
	return unit


func emplace(title: String, kind: String, side: int, at: int) -> Pieces.Battery:
	var unit := Pieces.Battery.new()
	enlist(unit, title, side)
	unit.kind = kind
	unit.at = at
	unit.vehicles = Roster.muster(Roster.DEFENCES[kind].vehicles, side)
	unit.full = unit.vehicles.size()
	unit.rounds = Roster.DEFENCES[kind].rounds
	unit.raised = clock
	batteries.append(unit)
	place_battery(unit, at)
	return unit


func place_battery(unit: Pieces.Battery, at: int) -> void:
	unit.at = at
	unit.spot = Grounds.position(at, batteries.filter(func(b): return b.at == at and b != unit).size())


func send(unit: Pieces.Battalion, place: int) -> bool:
	return Land.send(self, unit, place)


static func _find(list: Array, id: int) -> Pieces.Piece:
	for piece in list:
		if piece.id == id:
			return piece
	return null


func unit(id: int) -> Pieces.Unit:
	var found := _find(battalions, id)
	return found if found else _find(batteries, id)


func squadron(id: int) -> Pieces.Squadron:
	return _find(squadrons, id)


func flight(id: int) -> Pieces.Flight:
	return _find(flights, id)


func package(id: int) -> Pieces.Package:
	return _find(packages, id)


## Where a unit is right now, in metres.
func spot(unit: Pieces.Unit) -> Vector2:
	if unit is Pieces.Battery:
		return unit.spot
	return Grounds.along(unit.at, unit.next, unit.gone) if unit.next >= 0 else Theatre.PLACES[unit.at].at


## Reach of a battery in this moment; none without its radar, on the move or suppressed.
func reach(battery: Pieces.Battery) -> float:
	var sort: Dictionary = Roster.DEFENCES[battery.kind]
	if clock < battery.ready or battery.rounds <= 0 or not battery.vehicles.has(sort.radar):
		return 0.0
	return sort.reach


# -- Places ---------------------------------------------------------------------------

func held(side: int) -> int:
	return places.reduce(func(sum: int, p) -> int: return sum + int(p.side == side), 0)


func runway(place: int) -> float:
	var health := 0.0
	var strips := 0
	for work in places[place].works:
		if work.model == "Runway":
			health += work.health
			strips += 1
	return health / maxi(1, strips)


func open_field(place: int) -> bool:
	if place == CARRIER or place == AWAY:
		return true
	return runway(place) > OPEN


## Every airfield this side holds, open or not.
func airfields(side: int) -> Array[int]:
	var out: Array[int] = []
	for i in places.size():
		if Theatre.PLACES[i].kind == Theatre.Kind.AIRFIELD and places[i].side == side:
			out.append(i)
	return out


## Where a squadron goes that loses its field.
func refuge(side: int, lost: int) -> int:
	var best := CARRIER if side == Theatre.BLUE and Theatre.plan.carrier.is_finite() else AWAY
	var crowd := 1e9
	for i in airfields(side):
		var here := squadrons.filter(func(s): return s.base == i).size() + (0 if open_field(i) else 9)
		if i != lost and here < crowd:
			crowd = here
			best = i
	return best


func base_at(place: int, side: int) -> Vector2:
	if place == CARRIER:
		return Theatre.plan.carrier
	return Theatre.PLACES[place].at if place >= 0 else Theatre.plan.away[side]


func base_title(place: int) -> String:
	return "USS Enterprise" if place == CARRIER else (Theatre.plan.away_title if place == AWAY else Theatre.PLACES[place].title)


## How well a place does its work, 0 to 1.
func effect(place: int) -> float:
	var sum := 0.0
	var full := 0.0
	for row in Theatre.WORKS[Theatre.PLACES[place].kind]:
		for work in places[place].works:
			if work.model == row[0]:
				sum += work.health * row[2]
				full += row[2]
	return sum / full if full else 1.0


## Damage from the air: amount 1 levels it. Tells the diary once something is out of use.
func wreck(place: int, work: Dictionary, amount: float) -> void:
	var before: float = work.health
	if before <= 0:
		return
	var was_open := open_field(place)
	work.health = maxf(0, before - amount)
	if work.health < .02:
		work.health = 0.0
	if work.model == "Runway" and was_open and not open_field(place):
		tell("%s is closed: craters on the runway." % places[place].title, 1 - places[place].side, Theatre.PLACES[place].at)


## One vehicle less, where it was. Without a model any of them.
func kill(unit: Pieces.Unit, model := "", at := Vector2.INF, turn := 0.0) -> bool:
	var i := unit.vehicles.find(model) if model else rng.randi_range(0, unit.vehicles.size() - 1)
	if i < 0 or unit.vehicles.is_empty():
		return false
	var lost := unit.vehicles[i]
	if at == Vector2.INF:
		var stood := Grounds.stand(self, unit)[i]
		at = Vector2(stood.x, stood.y)
		turn = stood.z
	unit.vehicles.remove_at(i)
	if lost != "Warship" and is_finite(turn):
		scar(lost + "Wreck", at, turn)
	if unit.vehicles.is_empty():
		_disband(unit)
	return true


func scar(model: String, at: Vector2, turn: float) -> void:
	scars.append({"model": model, "at": at, "turn": turn, "time": clock})
	if scars.size() > SCARS:
		scars.pop_front()


func _disband(unit: Pieces.Unit) -> void:
	var here := Theatre.name_near(spot(unit))
	if unit is Pieces.Battalion:
		battalions.erase(unit)
	else:
		batteries.erase(unit)
	tell("%s is destroyed near %s." % [unit.title, here], 1 - unit.side, spot(unit))


# -- Time -----------------------------------------------------------------------------

func advance(seconds: float) -> void:
	_rest += seconds
	while _rest >= TICK and over == RUNNING:
		_rest -= TICK
		_tick()


## The flight in which the player has a seat and that has not left yet.
func mine() -> Pieces.Flight:
	for flight in flights:
		if flight.seat >= 0 and flight.status < Skies.OUT:
			return flight
	return null


## Runs the clock for the campaign screen, but never past the player's own take-off.
## True when it is time to go.
func run(seconds: float) -> bool:
	_rest += seconds
	while _rest >= TICK and over == RUNNING:
		var flight := mine()
		if flight and clock + TICK >= flight.leave:
			var home := squadron(flight.squadron)
			if open_field(home.base) and home.ready > 0:
				_rest = 0
				return true
		_rest -= TICK
		_tick()
	return false


func _tick() -> void:
	clock += TICK
	var minute := fmod(clock, 60) < TICK
	Land.step(self, TICK)
	if not quiet_skies:
		Skies.step(self, TICK)
	if minute:
		Intel.step(self)
		if orders and not quiet_skies:
			Staff.step(self)
		if fmod(clock, 300) < TICK:
			_upkeep(300)
		if fmod(clock, 1800) < TICK:
			_survey()


# Depots and ports feed the war; engineers and workshops mend what they can reach.
func _upkeep(dt: float) -> void:
	for side in 2:
		var income := 0.0
		var full := 0.0
		for i in places.size():
			var kind := Theatre.PLACES[i].kind
			if kind in [Theatre.Kind.DEPOT, Theatre.Kind.PORT, Theatre.Kind.POWER]:
				var share := .5 if kind == Theatre.Kind.POWER else 1.0
				if Theatre.PLACES[i].side == side:
					full += share
				if places[i].side == side:
					income += share * effect(i)
		supply[side] = move_toward(supply[side], clampf(income / maxf(full, 1), .25, 1.2), dt / 14400)
	for i in places.size():
		var site := places[i]
		if Land.contested(self, i):
			continue
		var was_open := open_field(i)
		for work in site.works:
			if work.health < 1:
				var hours := 4.0 if work.model == "Runway" else 16.0
				work.health = minf(1, work.health + dt / 3600 / hours * supply[site.side])
		if Theatre.PLACES[i].kind == Theatre.Kind.AIRFIELD and not was_open and open_field(i):
			tell("The runway of %s is open again." % site.title, site.side, Theatre.PLACES[i].at)
	Land.refit(self, dt)
	for squadron in squadrons:
		for i in range(squadron.resting.size() - 1, -1, -1):
			if clock >= squadron.resting[i]:
				squadron.resting.remove_at(i)
				squadron.ready += 1
		# New aircraft come in one by one.
		var strength := Staff.owned(self, squadron)
		if strength < squadron.full:
			squadron.coming += dt / 3600 / 7 * supply[squadron.side]
			if squadron.coming >= 1:
				squadron.coming -= 1
				squadron.resting.append(clock + 1800)
	for battery in batteries:
		var sort: Dictionary = Roster.DEFENCES[battery.kind]
		if clock - battery.last > 1200:
			battery.rounds = mini(sort.rounds, battery.rounds + 2)
		if battery.kind in ["Medium", "Point", "Flak", "Avenger"] and rng.randf() < dt / 3600 / 7:
			_move(battery)
		if battery.vehicles.size() < battery.full and battery.kind != "Fleet":
			battery.spared += dt / 3600 / 5 * supply[battery.side]
			if battery.spared >= 1:
				battery.spared -= 1
				replace(battery, Roster.muster(sort.vehicles, battery.side))


# Batteries that can drive do not stay where they were photographed.
func _move(battery: Pieces.Battery) -> void:
	var open: Array[int] = [battery.at, battery.at]
	for id in Theatre.PLACES[battery.at].ways:
		var i := Theatre.index(id)
		if places[i].side == battery.side and batteries.filter(func(b): return b.at == i).size() < 3:
			open.append(i)
	place_battery(battery, open[rng.randi_range(0, open.size() - 1)])
	battery.ready = clock + 2400


## The first thing missing from the list arrives first: the radar.
func replace(unit: Pieces.Unit, list: PackedStringArray) -> void:
	var left := unit.vehicles.duplicate()
	for model in list:
		var i := left.find(model)
		if i >= 0:
			left.remove_at(i)
		else:
			unit.vehicles.append(model)
			return


func _survey() -> void:
	var row := {"time": clock}
	for side in 2:
		row["places%d" % side] = held(side)
		row["vehicles%d" % side] = battalions.reduce(func(n, u): return n + (u.vehicles.size() if u.side == side else 0), 0)
		row["jets%d" % side] = squadrons.reduce(func(n, s): return n + (s.ready + s.resting.size() if s.side == side and s.base != AWAY else 0), 0)
		row["batteries%d" % side] = batteries.reduce(func(n, b): return n + int(b.side == side and b.vehicles.has(Roster.DEFENCES[b.kind].radar)), 0)
		row["supply%d" % side] = supply[side]
	history.append(row)


func judge() -> void:
	if over != RUNNING:
		return
	var home := Theatre.index(Theatre.plan.home)
	if places[home].side == Theatre.RED:
		over = DEFEAT
		tell(Theatre.plan.lost, Theatre.RED, Theatre.PLACES[home].at)
	elif airfields(Theatre.RED).is_empty():
		over = VICTORY
		tell(Theatre.plan.won, Theatre.BLUE)


# -- Words ----------------------------------------------------------------------------

func tell(text: String, side: int, at := Vector2.INF) -> void:
	diary.append({"time": clock, "text": text, "side": side, "at": at})
	told += 1
	if diary.size() > NEWS:
		diary.pop_front()


static func _date(time: float) -> Dictionary:
	return Time.get_datetime_dict_from_unix_time(Time.get_unix_time_from_datetime_string(Theatre.plan.date) + int(DAWN + time))


static func stamp(time: float) -> String:
	var date := _date(time)
	return "%d %s %02d%02d" % [date.day, MONTHS[date.month - 1].left(3), date.hour, date.minute]


static func day(time: float) -> String:
	var date := _date(time)
	return "%d %s" % [date.day, MONTHS[date.month - 1]]


static func hour(time: float) -> String:
	return stamp(time).right(4)


## Hour of the day, for the light.
func daytime() -> float:
	return fmod((DAWN + clock) / 3600, 24)


# -- Saving ---------------------------------------------------------------------------

const LISTS := {"places": Pieces.Site, "battalions": Pieces.Battalion, "batteries": Pieces.Battery,
	"squadrons": Pieces.Squadron, "packages": Pieces.Package, "flights": Pieces.Flight}
const VALUES := ["clock", "skill", "serial", "over", "diary", "scars", "history", "supply", "pilot", "plans", "changed", "_rest"]


func save() -> Dictionary:
	var data := {"version": VERSION, "city": Theatre.plan.city, "seed": rng.seed, "state": rng.state}
	for key in VALUES:
		var value = get(key)
		data[key] = value.duplicate(true) if value is Array or value is Dictionary else value
	for key in LISTS:
		data[key] = get(key).map(func(piece): return piece.keep())
	return data


func restore(data: Variant) -> bool:
	if not data is Dictionary or data.get("version") != VERSION:
		return false
	for key in VALUES + LISTS.keys() + ["seed", "state"]:
		if not data.has(key):
			return false
	# Wars from before there was a second city are wars for the Bay.
	if str(data.get("city", "bay")) != Theatre.plan.city or data.places.size() != Theatre.PLACES.size():
		return false
	for key in VALUES:
		var old = get(key)
		if old is Array:
			old.assign(data[key].duplicate(true))
		else:
			set(key, data[key].duplicate(true) if data[key] is Dictionary else data[key])
	for key in LISTS:
		var list: Array = get(key)
		list.clear()
		for row in data[key]:
			var piece = LISTS[key].new()
			piece.wake(row.duplicate(true))
			list.append(piece)
	rng.seed = data.seed
	rng.state = data.state
	return true
