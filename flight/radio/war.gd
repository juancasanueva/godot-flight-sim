extends "res://flight/radio/listener.gd"
## The voices of the campaign: the player's wingmen, the other flights of our side within
## earshot, and AWACS while it is on station.
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const MATES := ["two", "three", "four"]
const EARSHOT := 9000.0
const SCOPE := 38000.0 # AWACS calls out whoever comes this close,
const ECHO := 45.0 # and was on a radar so many seconds ago.
const LULL := 40.0
const ON_THE_GROUND := [Roster.Task.STRIKE, Roster.Task.OCA, Roster.Task.SEAD, Roster.Task.CAS, Roster.Task.INTERDICT, Roster.Task.SHIPS]

var awacs := false
var _sortie: Node3D
var _here := Vector3.ZERO
var _sides := {} # Airfields and who has them.
var _known := {} # Enemy flights that were called out.
var _shells := {} # Rounds fired by each wingman.
var _second := 0.0
var _joined := 0 # Jets that fly along outside of the campaign.
var _pattern := 0
var _checked := false


func begin(game: Node) -> void:
	_sortie = game.missions.campaign.sortie if game.missions.sortied else null
	awacs = game.missions.id == game.missions.Board.DUEL
	_sides.clear()
	_known.clear()
	_shells.clear()
	_second = 0
	_joined = 0
	_checked = false
	if _sortie:
		awacs = _on_station()
		for i in Theatre.PLACES.size():
			if Theatre.PLACES[i].kind == Theatre.Kind.AIRFIELD:
				_sides[i] = _sortie.war.places[i].side


func listen(game: Node, from: float, to: float, dt: float) -> void:
	if _sortie == null:
		_parade(game)
		return
	_here = _sortie.arena.position
	for jet in _sortie.traffic.jets:
		if is_instance_valid(jet) and jet.side == Theatre.BLUE:
			_ours(jet, from, to)
		elif is_instance_valid(jet) and new_at(jet.destroyed, from, to) and is_instance_valid(jet.slayer):
			_say(jet.slayer, "splash", radio.CALL, 5.0)
	for shot in _sortie.crossfire.shots:
		if new_at(shot.start, from, to):
			_fired(shot)
	for shot in _sortie.barrage.shots:
		if new_at(shot.start, from, to) and is_instance_valid(shot.shooter) and shot.shooter.number == 0 \
				and shot.shooter.side == Theatre.BLUE and radio.fresh("bombs", 20):
			_say(shot.shooter, "bomb", radio.NEWS, 4.0)
	_second -= dt
	if _second <= 0:
		_second = 1.0
		_look(game)


# -- The wingmen and our other flights ------------------------------------------------

## Who of the player's wingmen would speak now, or "": the first one near enough to see.
func mate() -> String:
	if _sortie:
		for jet in _sortie.traffic.mates:
			if is_instance_valid(jet) and jet.here() and jet.number <= MATES.size() and jet.frame.origin.distance_to(_sortie.arena.position) < 5000:
				return MATES[jet.number - 1]
	return ""


# A wingman speaks as such; another flight gives its name first.
func _say(jet: Node3D, line: String, weight: int, life: float) -> void:
	if jet in _sortie.traffic.mates:
		if jet.number <= MATES.size():
			radio.say(MATES[jet.number - 1], [line], weight, life)
		return
	var flight: Pieces.Flight = _sortie.war.flight(jet.flight)
	if flight == null or jet.side != Theatre.BLUE or jet.frame.origin.distance_to(_here) > EARSHOT \
			or not radio.bank("jack").clips.has("call." + flight.title.get_slice(" ", 0)):
		return
	if radio.fresh("others", 9):
		radio.say("jack" if flight.id % 2 else "jill", radio.hail(flight.title) + [line], mini(weight, radio.NEWS), life, " ")


func _ours(jet: Node3D, from: float, to: float) -> void:
	var mine: bool = jet in _sortie.traffic.mates
	if new_at(jet.destroyed, from, to):
		_say(jet, "down", radio.CALL, 6.0)
	if not mine:
		return
	if new_at(jet.lifted, from, to) and jet.number == 1:
		_say(jet, "airborne", radio.NEWS, 8.0)
	if jet.here() and jet.hits and new_at(jet.hits[-1], from, to) and radio.fresh("hit%d" % jet.number, 14):
		_say(jet, "hit", radio.CALL, 3.0)
	if jet.rounds.count > _shells.get(jet, 0) and radio.fresh("guns%d" % jet.number, 18):
		_say(jet, "guns", radio.NEWS, 1.5)
	_shells[jet] = jet.rounds.count


func _fired(shot: RefCounted) -> void:
	if is_instance_valid(shot.shooter) and shot.shooter.side == Theatre.BLUE:
		_say(shot.shooter, "fox2" if shot.heat else "fox3", radio.CALL, 2.0)
	for jet in _sortie.traffic.jets:
		if is_instance_valid(jet) and shot.arena == jet.view and jet.side == Theatre.BLUE and radio.fresh("defend%d" % jet.get_instance_id(), 12):
			_say(jet, "defend", radio.CALL, 2.5)


## What the pilot orders and the wingmen answer: "attack", "cover", "form", "bomb" or "unable".
func order(answer: String) -> void:
	if answer.is_empty():
		return
	radio.say("you", [answer if answer in ["cover", "form"] else "attack"], radio.CALL, 3.0)
	var replies := 0
	var bombs: Array = _sortie.barrage.shots
	for jet in _sortie.traffic.mates:
		# Whoever is out of range has dropped nothing.
		if answer == "bomb" and not bombs.any(func(shot) -> bool: return shot.shooter == jet and shot.start == bombs[-1].start):
			continue
		if jet.here() and jet.number <= MATES.size() and replies < 2:
			radio.say(MATES[jet.number - 1], [answer], radio.CALL, 6.0)
			replies += 1


# The two jets that fly along for the picture answer too.
func _parade(game: Node) -> void:
	var jets: int = game.formation.wingmen.jets.size()
	var pattern: int = game.formation.wingmen.pattern
	if jets > _joined:
		for i in mini(jets, 2):
			radio.say(MATES[i], ["in"], radio.CALL, 6.0)
	elif jets and pattern != _pattern:
		radio.say("two", ["form"], radio.CALL, 4.0)
	_joined = jets
	_pattern = pattern


# -- AWACS ----------------------------------------------------------------------------

func _on_station() -> bool:
	var war = _sortie.war
	return war.flights.any(func(f: Pieces.Flight) -> bool:
		return f.side == Theatre.BLUE and f.task == Roster.Task.AWACS and f.status == Skies.OUT and war.clock >= f.on)


# Every second: what has changed around the pilot.
func _look(game: Node) -> void:
	if not _checked and radio.clock > 6:
		_checked = true
		for jet in _sortie.traffic.mates.slice(0, 2):
			_say(jet, "in", radio.NEWS, 10.0)
	var before := awacs
	awacs = _on_station()
	if awacs and not before:
		radio.say("magic", ["station"], radio.NEWS, 20.0)
	for i in _sides:
		var side: int = _sortie.war.places[i].side
		if side != _sides[i]:
			_sides[i] = side
			if awacs:
				radio.say("magic", ["taken" if side == Theatre.BLUE else "fallen"], radio.NEWS, 20.0)
	if not awacs or not _sortie.arena.alive or game.runway.rolling or game.deck.restrained:
		return
	if game.clearance > 150 and radio.fresh("radar", INF):
		magic(["radar"], radio.NEWS, 15.0)
	if not Theatre.BOUNDS.has_point(Vector2(_here.x, _here.z)):
		if radio.fresh("edge", 14):
			magic(["edge"])
	elif _sortie.guide._achieved() >= 1 and radio.fresh("done", INF):
		magic(["effect", "done"] if _sortie.mine.task in ON_THE_GROUND else ["done"], radio.NEWS, 15.0)
	else:
		_picture()


func _picture() -> void:
	var near: Pieces.Flight
	var fresh := false
	for flight: Pieces.Flight in _sortie.war.flights:
		if flight.side != Theatre.RED or flight.jets == 0 or not flight.status in [Skies.OUT, Skies.BACK] \
				or _sortie.war.clock - flight.seen > ECHO or _far(flight) > SCOPE:
			continue
		var news := not _known.has(flight.id)
		# Somebody new comes before somebody near.
		if near == null or news and not fresh or news == fresh and _far(flight) < _far(near):
			near = flight
			fresh = news
	if near == null or radio.busy() or radio.quiet_for() < (8.0 if fresh else LULL):
		return
	_known[near.id] = true
	var later := Skies.where(near, _sortie.war.clock + _sortie.war._rest + 4)
	var at := Vector3(near.at.x, near.height, near.at.y)
	magic(contact(near.jets, _here, at, Vector3(later.x - at.x, 0, later.z - at.z)), radio.NEWS, 6.0)


func _far(flight: Pieces.Flight) -> float:
	return Vector2(_here.x, _here.z).distance_to(flight.at)
