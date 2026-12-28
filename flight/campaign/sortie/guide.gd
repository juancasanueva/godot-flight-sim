extends RefCounted
## Leads the player along the route, keeps an eye on the task and writes the report.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Intel := preload("res://flight/campaign/intel.gd")
const Field := preload("res://flight/gunnery/range.gd")
const Task := Roster.Task

const TURN := 1300.0 # A steerpoint is reached within this distance,
const CLOSE := 2600.0 # and the target of an attack is within sight.
const LEFT := 6500.0 # From here the target lies behind.
const LENS := 2200.0 # Radius that the camera of a reconnaissance jet covers,
const CEILING := 2600.0 # up to this height.
const COVER := 10000.0 # Radars this near the target of the others matter to them.
const CALLS := 5.0 # Seconds between two messages.

var sortie: Node3D
var leg := 1
var over := false # The flight has been at its target.
var pictures := 0 # Places and units photographed.
var taken := false # The target is on film.
var text := ""
var _value := 0.0 # What the target was worth before.
var _count := 0
var _radar := false
var _quiet := 0.0
var _calls: Array[String] = []
var _lens := 0.0
var _seen := {}
var _near := false # At the target since the pilot flies to it.
var _chosen := false # The pilot wants to go to a station whose time is up.


func begin(owner: Node3D) -> void:
	sortie = owner
	leg = 1
	over = false
	pictures = 0
	taken = false
	text = ""
	_quiet = 4
	_calls.clear()
	_seen.clear()
	_near = false
	_chosen = false
	var package := _package()
	_value = 0
	_count = 0
	if package.what == "work":
		_value = sortie.war.effect(package.target)
	elif package.what == "unit":
		var unit: Pieces.Unit = sortie.war.unit(package.target)
		_count = unit.vehicles.size() if unit else 0
		_radar = unit is Pieces.Battery and sortie.war.reach(unit) > 0
	_calls.append(package.title)


func clear() -> void:
	_calls.clear()


func _package() -> Pieces.Package:
	return sortie.war.package(sortie.mine.package)


## Whether the order is about this thing on the ground.
func wants(stand: Node3D) -> bool:
	var package := _package()
	if sortie.mine.task == Task.SEAD and package.task != Task.SEAD: # Clears the way for others.
		return stand.kind == Field.RADAR and stand.unit and stand.station.distance_to(Vector3(package.at.x, stand.station.y, package.at.y)) < COVER
	match package.what:
		"work":
			return stand.place == package.target and stand.squadron == 0 and package.task != Task.RECON \
				and (package.task != Task.OCA or stand.model == "Runway")
		"unit":
			var unit: Pieces.Unit = sortie.war.unit(package.target) if stand.unit == package.target else null
			return unit != null and (package.task != Task.SEAD or not _radar or stand.model == Roster.DEFENCES[unit.kind].radar)
	return false


## Another point of the route is the next one: the pilot wants it so.
func steer(point: int) -> void:
	leg = clampi(point, 1, sortie.mine.route.size() - 1)
	_near = false
	_chosen = sortie.traffic.clock() > sortie.mine.on + sortie.mine.stay


## Something the pilot hears over the radio.
func radio(words: String) -> void:
	if _calls.size() < 3 and words not in _calls:
		_calls.append(words)


func camera() -> bool:
	return sortie.mine.stores.any(func(row: Array) -> bool: return row[0] == "Camera pod")


func advance(game: Node, now: float, dt: float) -> void:
	_quiet -= dt
	if _quiet <= 0 and _calls and game.cinema.hint_time <= 0:
		game.cinema.notice(_calls.pop_front())
		_quiet = CALLS
	var route: Array = sortie.mine.route
	var place: Vector3 = sortie.arena.position
	var at := Vector2(place.x, place.z)
	if not Theatre.BOUNDS.has_point(at) and _quiet < CALLS - 2:
		game.cinema.notice("Turn back    /    You are leaving %s" % Theatre.plan.name)
		_quiet = CALLS
	if leg < route.size():
		var far := at.distance_to(route[leg].at)
		var target: bool = route[leg].name in ["Target", "Station"]
		if target and far < CLOSE:
			over = true
			_near = true
		var done := far < TURN and not target
		if target:
			# On station until the time is up; an attack is over when the pilot turns away.
			done = sortie.traffic.clock() > sortie.mine.on + sortie.mine.stay if sortie.mine.stay and not _chosen else _near and far > LEFT
			done = done or _near and _achieved() >= 1 and far > CLOSE
		if done and leg < route.size() - 1:
			leg += 1
			_near = false
			_chosen = false
		text = "%d/%d  %s   %.1f KM" % [leg + 1, route.size(), route[leg].name.to_upper(), at.distance_to(route[leg].at) / 1000]
	if camera():
		_film(game, place, dt)


# The camera looks down while the jet is about level and not too high.
func _film(game: Node, place: Vector3, dt: float) -> void:
	_lens -= dt
	if _lens > 0 or absf(game.plane.roll) > .9 or place.y - sortie.arena.height_at(place) > CEILING:
		return
	_lens = 1.0
	var war = sortie.war
	var at := Vector2(place.x, place.z)
	Intel.look(war, Theatre.BLUE, at, LENS)
	for i in war.places.size():
		if war.places[i].side == Theatre.RED and Theatre.PLACES[i].at.distance_to(at) < LENS and not _seen.has(-i - 1):
			_seen[-i - 1] = true
			pictures += 1
			radio("Pictures of %s" % war.places[i].title)
	for unit in war.battalions + war.batteries:
		if unit.side == Theatre.RED and war.spot(unit).distance_to(at) < LENS and not _seen.has(unit.id):
			_seen[unit.id] = true
			pictures += 1
	if not taken and _package().at.distance_to(at) < LENS * 1.15:
		taken = true
		Intel.look(war, Theatre.BLUE, _package().at, 4000)
		sortie.note("Pictures of %s taken" % Theatre.name_near(_package().at))


## Where to fly next: the steerpoint, or the target as far as we know where it is.
func marker() -> Vector3:
	var route: Array = sortie.mine.route
	if leg >= route.size():
		return Vector3.INF
	var at: Vector2 = route[leg].at
	var height := maxf(0, sortie.arena.ground.call(at.x, at.y)) + 40
	if route[leg].name != "Target":
		height = maxf(sortie.arena.position.y, height + 250)
	return Vector3(at.x, height, at.y)


# -- The report -----------------------------------------------------------------------

func _air() -> int:
	return sortie.kills.filter(func(k: Dictionary) -> bool: return not k.friend).size()


func _ground() -> Array:
	return sortie.ground.kills.filter(func(k: Dictionary) -> bool: return not k.friend)


## How much of the task is done: 0 nothing, 1 all of it.
func _achieved() -> float:
	var package := _package()
	var war = sortie.war
	match sortie.mine.task:
		Task.RECON:
			return float(taken)
		Task.STRIKE, Task.OCA:
			if sortie.mine.task == Task.OCA and not war.open_field(package.target):
				return 1.0
			return clampf((_value - war.effect(package.target)) / maxf(.05, minf(.45, _value)), 0, 1)
		Task.SEAD when package.task != Task.SEAD:
			var radars := _ground().filter(func(k: Dictionary) -> bool: return k.get("wanted", false)).size()
			return clampf(radars + (.6 if over else 0.0), 0, 1)
		Task.SEAD:
			var battery: Pieces.Unit = war.unit(package.target)
			if battery == null or _radar and not battery.vehicles.has(Roster.DEFENCES[battery.kind].radar):
				return 1.0
			return clampf(float(_count - battery.vehicles.size()) / 3, 0, .9)
		Task.CAS, Task.INTERDICT, Task.SHIPS:
			var goal := 1.0 if sortie.mine.task == Task.SHIPS else 4.0
			return clampf(_ground().size() / goal, 0, 1)
	# Fighters: time on station or whoever they stopped.
	return clampf(_air() / 2.0 + (.6 if over and sortie.traffic.clock() > sortie.mine.on + minf(300, sortie.mine.stay) else 0.0), 0, 1)


func report(outcome: String, lost: bool, safe: bool) -> Dictionary:
	var war = sortie.war
	var mine: Pieces.Flight = sortie.mine
	var share := _achieved()
	var grade := 0
	if share >= .5:
		grade = maxi(1, (3 if share >= 1 else 2) - int(lost) - int(not safe))
	elif share > .1 or _air() + _ground().size() > 0:
		grade = 1
	var rows := []
	if _air():
		rows.append(["Aircraft shot down", str(_air())])
	var counts := {}
	for kill in _ground():
		counts[kill.title] = counts.get(kill.title, 0) + 1
	for title in counts:
		rows.append([title, str(counts[title])])
	if pictures:
		rows.append(["Pictures", str(pictures)])
	var friends: int = (sortie.kills + sortie.ground.kills).filter(func(k: Dictionary) -> bool: return k.friend).size()
	if friends:
		rows.append(["Own side hit", str(friends)])
	if mine.lost + int(lost):
		rows.append(["Aircraft lost", str(mine.lost + int(lost))])
	rows.append(["Time in the air", "%d min" % maxi(1, roundi((war.clock + war._rest - sortie.began) / 60))])
	return {"flight": mine.title, "task": _package().title, "outcome": outcome, "grade": grade, "rows": rows, "log": sortie.log.duplicate(true),
		"note": ["The task is not done.", "Some damage, but the task is open.", "The task is mostly done.", "The task is done."][grade]}
