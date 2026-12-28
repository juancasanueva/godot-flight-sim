extends "res://flight/radio/listener.gd"
## The warnings that the jet itself speaks.
const SINK := -20.0 # As the warning light in the cockpit: this steep, and
const TIME := 3.0 # so many seconds from the ground.
const LOW := 65.0
const FEW := 3 # Decoys.

var _decoys := {}


func begin(_game: Node) -> void:
	_decoys = {}


func listen(game: Node, _from: float, _to: float, _dt: float) -> void:
	var fight = game.missions.fight
	if fight:
		_count("flares", fight.flares)
		_count("chaff", fight.chaff)
	if game.runway.rolling or game.deck.restrained or game.deck.launching or game.deck.arresting or game.deck.landed \
			or game.ejection.active or fight and fight.hull.lost < INF:
		return
	if _closing(game):
		if radio.fresh("pull", 2.4):
			radio.say("cockpit", ["pullup"])
	elif game.clearance < LOW and game.plane.climb < -5 and not game.effects.gear_down and radio.fresh("low", 14):
		radio.say("cockpit", ["altitude"])


func _count(kind: String, left: int) -> void:
	var before: int = _decoys.get(kind, left)
	_decoys[kind] = left
	if left < before and left in [0, FEW]:
		radio.say("cockpit", [kind + ".out" if left == 0 else kind])


# Towards the ground below, or a slope ahead. Near an airfield only a real dive counts.
func _closing(game: Node) -> bool:
	var climb: float = game.plane.climb
	if climb < SINK and game.clearance < -TIME * climb:
		return true
	if game.effects.gear_down:
		return false
	var way: Vector3 = game.plane.path() * game.plane.speed
	for time in [1.0, 2.0, TIME]:
		var there: Vector3 = game.plane.position + way * time
		if game.bay.height_at(there.x, there.z) > maxf(there.y, 1):
			return true
	return false
