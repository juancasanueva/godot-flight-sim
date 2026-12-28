extends "res://flight/radio/listener.gd"
## The ground: tower clearances at every airfield, the crew of the carrier deck, and what
## the airliners say to the tower when there is nothing else on the air.
const Field := preload("res://scenery/airport/field.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const SFO := [["28R", "10L"], ["28L", "10R"], ["01L", "19R"], ["01R", "19L"]] # Like Field.STRIPS.
const KNOT := .514444
const FINAL := Vector2(350, 5200) # Metres before the threshold where a pilot wants a clearance,
const BESIDE := .16 # this far off the centerline for each of them,
const HIGH := 520.0 # and up to this height.
const STAY := 60.0 # Metres that a parallel runway has to be nearer than the one cleared.
const AGAIN := 25.0 # Seconds off the approach; then the next one needs its own clearance.
const CLEAR := 45.0 # Metres after the take-off.
const EARSHOT := 9200.0 # Of the airliners.
const BALL := 1500.0 # Three quarters of a mile.
const SLOPE := .061

var _tower := "bay"
var _strips := [] # Code, near end, direction, length, and the name of the runway from there.
var _asked := false
var _climbing := false # From the brakes to the first turn.
var _cleared := "" # The runway the jet may land on.
var _away := 0.0 # Seconds since it was on the way there.
var _greeted := false
var _talk := 6.0
var _turn := 0
var _look := 0.0
var _calls := 0 # On this approach to the carrier.
var _wire := false
var _shot := false
var _bolters := 0


func begin(game: Node) -> void:
	_tower = "york" if game.nyc else ("paris" if game.paris else ("rio" if game.rio else ("cape" if game.cape else "bay")))
	_strips.clear()
	if not game.regional_city:
		for i in SFO.size():
			_strip("SFO", Field.STRIPS[i] + [0] + SFO[i])
	for site in game.regional_fields:
		for strip in site.strips:
			_strip(site.code, strip)
	_asked = false
	_climbing = false
	_cleared = ""
	_away = 0
	_greeted = false
	_talk = randf_range(5, 11)
	_look = 0
	_calls = 0
	_wire = false
	_shot = false
	_bolters = game.deck.bolters


func _strip(code: String, strip: Array) -> void:
	for end in 2:
		var way: Vector2 = strip[1 - end] - strip[end]
		_strips.append({"code": code, "at": strip[end], "way": way.normalized(), "length": way.length(), "name": strip[3 + end]})


func listen(game: Node, _from: float, _to: float, dt: float) -> void:
	if game.missions.id == game.missions.Board.DUEL:
		return # Nobody comes to land in the middle of a dogfight.
	_look -= dt
	if _look <= 0:
		_look = .25
		if not _afloat(game):
			_runway(game)
		_chatter(game)


func _friendly(game: Node, code: String) -> bool:
	if not game.missions.sortied:
		return true
	var place := Theatre.airfield("KSFO" if code == "SFO" else code)
	return place >= 0 and game.missions.campaign.sortie.war.places[place].side == Theatre.BLUE


# -- The tower ------------------------------------------------------------------------

func _runway(game: Node) -> void:
	var runway = game.runway
	var at := Vector2(game.plane.position.x, game.plane.position.z)
	if runway.rolling:
		if runway.landed:
			if not _greeted and game.plane.speed < 30:
				_greeted = true
				_cleared = ""
				if _friendly(game, runway.code):
					radio.say(_tower, radio.hail() + ["landed"], radio.NEWS, 12.0)
				if two_seats(game):
					radio.say("back", ["landed"], radio.NEWS, 12.0)
			_asked = false
		elif not _asked and radio.clock > .5:
			_asked = true
			_climbing = true
			var strip := _under(at, game.plane.yaw)
			if strip and _friendly(game, strip.code):
				_clearance(game, strip, "off")
		return
	_greeted = false
	if _climbing and game.clearance > CLEAR:
		_climbing = false
		if two_seats(game):
			radio.say("back", ["airborne"], radio.NEWS, 8.0)
		radio.say(_tower, radio.hail() + ["airborne"], radio.NEWS, 12.0)
	var final := _final(game, at)
	_away = _away + .25 if final.is_empty() else 0.0
	if _away > AGAIN or game.clearance > HIGH:
		_cleared = ""
	if final and _cleared != final.code + final.name and _friendly(game, final.code):
		_cleared = final.code + final.name
		_clearance(game, final, "land")


func _clearance(game: Node, strip: Dictionary, what: String) -> void:
	var wind: Vector3 = game.presentation.wind
	var knots := roundi(Vector2(wind.x, wind.z).length() / KNOT / 2) * 2
	var lines: Array = radio.hail() + ["field." + strip.code]
	if knots < 2:
		lines.append("calm")
	else: # The wind has the name of where it comes from.
		lines.append_array(["wind.%03d" % course(-wind), "at.%d" % mini(knots, 40)])
	lines.append(what + "." + strip.name)
	if absf(strip.way.cross(Vector2(wind.x, wind.z))) > 6:
		lines.append("cross")
	radio.say(_tower, lines, radio.CALL, 8.0)
	radio.say("you", [what], radio.CALL, 16.0)


func _heading(yaw: float) -> Vector2:
	return -Vector2(sin(yaw), cos(yaw))


# The runway below the jet, by the end that is behind it.
func _under(at: Vector2, yaw: float) -> Dictionary:
	for strip in _strips:
		var way: Vector2 = at - strip.at
		if strip.way.dot(_heading(yaw)) > .95 and way.dot(strip.way) > -80 and way.dot(strip.way) < strip.length and absf(way.cross(strip.way)) < 45:
			return strip
	return {}


# The runway that the jet comes down to: of two side by side, the nearer one.
func _final(game: Node, at: Vector2) -> Dictionary:
	var best := {}
	if game.clearance > HIGH or game.plane.climb > 3:
		return best
	var least := INF
	for strip in _strips:
		var way: Vector2 = strip.at - at
		var far := way.dot(strip.way)
		var off := absf(way.cross(strip.way))
		if far > FINAL.x and far < FINAL.y and strip.way.dot(_heading(game.plane.yaw)) > .97 and off < maxf(60, far * BESIDE):
			if _cleared == strip.code + strip.name:
				off -= STAY
			if off < least:
				least = off
				best = strip
	return best


# -- The carrier ----------------------------------------------------------------------

func _deck(line: String, weight: int = radio.CALL, life := 2.5, name := "") -> void:
	radio.say("paddles", [line], weight, life, name)


## Whether the ship has the jet; then the towers are silent.
func _afloat(game: Node) -> bool:
	var deck = game.deck
	if game.regional_city:
		return false
	if deck.restrained:
		if not _asked and radio.clock > .5:
			_asked = true
			_shot = true
			_deck("tension", radio.CALL, 4.0, "Deck")
		return true
	if deck.launching:
		return true
	if _shot:
		_shot = false
		_deck("shot", radio.NEWS, 4.0, "Deck")
	if deck.arresting or deck.landed:
		if not _wire:
			_wire = true
			_deck("wire.%d" % (deck.wire + 1), radio.CALL, 6.0)
		_asked = false
		return true
	_wire = false
	if deck.bolters > _bolters:
		_bolters = deck.bolters
		_calls = 0
		_deck("bolter", radio.URGENT, 2.0)
		return true
	return _groove(game, deck)


func _groove(game: Node, deck: RefCounted) -> bool:
	var p: Vector3 = game.plane.position - deck.CENTER
	var far: float = p.z - deck.AIM
	var aside_by: float = p.x - deck.lane(p.z)
	if far < 0 or far > 2600 or p.y > 260 or absf(aside_by) > 260 or cos(game.plane.yaw - deck.angle) < .96:
		_calls = 0
		return false
	if far > BALL:
		return true
	if _calls == 0:
		_calls = 1
		_deck("call")
		radio.say("you", ["ball"], radio.CALL, 5.0)
		_deck("roger", radio.CALL, 6.0)
		return true
	var high: float = p.y - deck.FLOOR - SLOPE * far
	if far < 420 and far > 150 and (absf(aside_by) > 26 or high < -9 or high > 34):
		if radio.fresh("wave", 12):
			_deck("wave", radio.URGENT, 1.5)
		return true
	if far < 200 or radio.busy() or radio.quiet_for() < 1.2:
		return true
	if deck.assist or absf(aside_by) < 7 and absf(high) < 5 + far * .012:
		if radio.fresh("good", 7):
			_deck("good", radio.NEWS, 1.5)
	elif absf(aside_by) >= 7 and absf(aside_by) * 1.4 > absf(high):
		_deck("left" if aside_by > 0 else "right", radio.CALL, 1.0)
	else:
		_deck("high" if high > 0 else "low", radio.CALL, 1.0)
	return true


# -- The airliners --------------------------------------------------------------------

func _chatter(game: Node) -> void:
	if game.missions.id >= 0 or radio.busy() or radio.quiet_for() < 4:
		return
	_talk -= .25
	if _talk > 0:
		return
	var at := Vector2(game.plane.position.x, game.plane.position.z)
	var near: bool = not game.regional_city and at.distance_to(Vector2(9050, 22300)) < EARSHOT
	near = near or game.regional_fields.any(func(site: Dictionary) -> bool: return at.distance_to(site.ramp) < EARSHOT)
	if near:
		_talk = randf_range(9, 20)
		var talks: Array = radio.bank("chatter").clips.keys().filter(func(id: String) -> bool: return id.begins_with(_tower + "."))
		_turn = (_turn + randi_range(1, talks.size() - 1)) % talks.size()
		radio.chat(talks[_turn])
