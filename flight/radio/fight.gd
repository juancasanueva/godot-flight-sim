extends "res://flight/radio/listener.gd"
## What is said in a fight: the pilot's own shots, the kills, and everything that comes
## back. In a dogfight the controller calls out the enemy too.
const Cannon := preload("res://flight/gunnery/cannon.gd")
const Field := preload("res://flight/gunnery/range.gd")
const SEMI := ["AIM-7", "R-27R", "R-98"] # Missiles that need the radar of the jet to the end.
const BREAK := 3.4 # Seconds before the missile arrives.
const MERGE := 1600.0
const EDGE := 12.0 # Seconds to the end of the area.
const LULL := 20.0 # Seconds of silence before the controller speaks again.
enum { QUIET, LOCK, LAUNCH } # As in alarms.gd.

var _known := {} # Missiles at the player -> what was said about them.
var _warning := QUIET
var _rounds := 0
var _picture := false
var _apart := true
var _holding := false
var _fell := INF # When the pilot left the jet.
var _look := 0.0
var _wave := 1


func begin(game: Node) -> void:
	_known.clear()
	_warning = QUIET
	_rounds = game.cannon.rounds.count
	_picture = false
	_apart = true
	_holding = true
	_fell = INF
	_look = 0
	_wave = 1


func listen(game: Node, from: float, to: float, dt: float) -> void:
	_own(game, from, to)
	_downed(game, from, to)
	_ejection(game, from, to)
	var battle = game.missions.fight
	if battle == null:
		return
	_incoming(game, battle, from, to)
	_damage(game, battle, from, to)
	_look -= dt
	if _look > 0 or not battle.arena.alive:
		return
	_look = .4
	_locks(game, battle)
	_eyes(game, battle)
	if game.missions.id == game.missions.Board.DUEL and game.missions.won == INF:
		_control(game, battle)


# -- The player's weapons -------------------------------------------------------------

func _own(game: Node, from: float, to: float) -> void:
	var cannon = game.cannon
	for shot in cannon.missiles.shots:
		if new_at(shot.start, from, to):
			if not cannon.missiles.follows(shot): # One call for a salvo.
				radio.say("you", [_brevity(cannon)], radio.URGENT, 2.0)
			var stock: Dictionary = cannon.stock
			if cannon.mode != Cannon.Weapon.MAVERICK and stock.has(Cannon.Weapon.SHORT) \
					and stock[Cannon.Weapon.SHORT] + stock.get(Cannon.Weapon.LONG, 0) == 0 and radio.fresh("dry%d" % _wave, INF):
				radio.say("back" if two_seats(game) else "you", ["dry"], radio.NEWS, 12.0)
		elif shot.resolved and shot.lured < INF and shot.target.kind == Field.DRONE and new_at(shot.end, from, to) \
				and shot.target.destroyed > shot.end:
			radio.say("you", ["decoy"], radio.CALL, 3.0)
	if cannon.rounds.count > _rounds and _close(game) and radio.fresh("guns", 15):
		radio.say("you", ["guns"], radio.URGENT, 1.0)
	_rounds = cannon.rounds.count


func _brevity(cannon: Node) -> String:
	match cannon.mode:
		Cannon.Weapon.SHORT:
			return "fox2"
		Cannon.Weapon.LONG:
			return "fox1" if cannon.missile.name in SEMI else "fox3"
	if cannon.missile and cannon.missile.homes:
		return "magnum"
	return "rifle" if cannon.missile and cannon.missile.code in ["AGM65", "AGM88"] else "bomb"


func _close(game: Node) -> bool:
	return game.cannon.training.targets.any(func(target: Field.Target) -> bool:
		return target.kind == Field.DRONE and target.destroyed == INF and target.transform.origin.distance_to(game.plane.position) < 1500)


func _downed(game: Node, from: float, to: float) -> void:
	var war: Node = game.missions.campaign.sortie if game.missions.sortied else null
	if war:
		for kill in war.kills:
			if new_at(kill.time, from, to):
				_scored(game, true, kill.friend, war.kills.filter(func(k: Dictionary) -> bool: return not k.friend and k.time <= kill.time).size())
		for kill in war.ground.kills:
			if new_at(kill.time, from, to):
				_scored(game, false, kill.friend)
	elif game.cannon.training.visible:
		var targets: Array = game.cannon.training.targets
		for target in targets:
			if new_at(target.destroyed, from, to):
				_scored(game, target.kind == Field.DRONE, false, targets.filter(func(t: Field.Target) -> bool: return t.kind == Field.DRONE and t.destroyed <= target.destroyed).size())


# kills: how many jets the pilot has shot down, this one included.
func _scored(game: Node, air: bool, friend: bool, kills := 0) -> void:
	if friend:
		if radio.war.awacs:
			magic(["friendly"], radio.URGENT)
		return
	var witness: String = "back" if two_seats(game) else radio.war.mate()
	if not air:
		if radio.fresh("ground", 7):
			radio.say(witness if witness else "you", ["ground"], radio.CALL, 4.0)
		return
	radio.say("you", ["splash.%d" % kills if kills < 5 else "splash.more"], radio.CALL, 9.0)
	if game.missions.id == game.missions.Board.DUEL:
		var left: int = game.missions.duel.bandits.filter(func(b) -> bool: return b.destroyed == INF).size()
		if left == game.missions.duel.COUNT: # The next wave is here already; this was the end of the last one.
			left = 0
		if witness:
			radio.say(witness, ["splash" if left else "clean"], radio.NEWS, 6.0)
		magic(["left.%d" % left] if left else ["clean"], radio.NEWS, 12.0)
	elif witness:
		radio.say(witness, ["splash" if witness == "back" else "good"], radio.NEWS, 5.0)
	elif radio.war.awacs:
		magic(["splash"], radio.NEWS)


# -- Missiles at the player -----------------------------------------------------------

func _incoming(game: Node, battle: Node, from: float, to: float) -> void:
	var arena = battle.arena
	for shot in battle.threats.shots:
		var line: Vector3 = shot.place - arena.position
		if shot.resolved or shot.fooled or shot.blind:
			if _known.has(shot) and _known[shot] != "over":
				_known[shot] = "over"
				if two_seats(game) and battle.hull.lost == INF and to - battle.hull.struck > .3:
					radio.say("back", ["past" if shot.fooled == null else ("fooled.heat" if shot.heat else "fooled.radar")], radio.CALL, 2.5)
			continue
		if not arena.alive:
			continue
		var closing: float = (arena.velocity - shot.velocity).dot(line.normalized())
		var time := line.length() / maxf(closing, 60)
		if time < BREAK:
			if _known.get(shot) != "break":
				_known[shot] = "break"
				_evade(game, shot, aside(arena.attitude, line))
		elif not _known.has(shot) or new_at(shot.start, from, to) and not _known.has(shot):
			_known[shot] = "seen"
			_launch(game, shot, aside(arena.attitude, line))


func _launch(game: Node, shot: RefCounted, angle: float) -> void:
	var who := caller(game)
	if not radio.fresh("launch", 1.5):
		return
	var line := "missile"
	if who in ["magic", "two", "three", "four"] and not radio.fresh("salvo", 12):
		line = "again"
	elif shot.shooter == null and who != "cockpit":
		line = "sam"
	elif who == "back":
		var turn := absf(angle)
		line += ".ahead" if turn < PI / 4 else (".behind" if turn > PI * .75 else (".right" if angle > 0 else ".left"))
	if who == "magic":
		radio.say(who, radio.hail() + [line], radio.URGENT, 1.5)
	else:
		radio.say(who, [line], radio.URGENT, 1.5)


## Into the missile: it has to turn hardest against a jet that crosses its nose.
func _evade(game: Node, shot: RefCounted, angle: float) -> void:
	var who := caller(game)
	var lean: float = -game.plane.attitude().x.y # Positive while the jet banks to the right.
	var right := angle > 0
	if absf(angle) < .15 or absf(angle) > PI - .15:
		right = lean > 0
	if not radio.fresh("break", 1.2):
		return
	if who == "back" and lean * (1 if right else -1) > .7: # The jet is breaking already.
		if (game.missions.fight.flares if shot.heat else game.missions.fight.chaff) > 0:
			radio.say(who, ["flares" if shot.heat else "chaff"], radio.ALARM, .8)
	elif who == "cockpit":
		radio.say(who, ["missile"])
	else: # No time for names.
		radio.say(who, ["break.right" if right else "break.left"], radio.ALARM, .8)


func _locks(game: Node, battle: Node) -> void:
	var level: int = battle.warning()
	if level == LOCK and _warning == QUIET:
		var site: bool = game.missions.sortied and battle.defences.tracking()
		var who := caller(game)
		if who == "back" and radio.fresh("spike", 22):
			radio.say(who, ["tracked" if site else "spike"], radio.CALL, 2.0)
		elif site and radio.war.awacs and radio.fresh("spike", 40):
			magic(["tracked"], radio.CALL, 4.0)
	_warning = level


# What the others see and the pilot may not: a jet on the tail, and one within sight.
func _eyes(game: Node, battle: Node) -> void:
	var who := caller(game)
	var near: Node3D = null
	for bandit in battle.bandits:
		if not is_instance_valid(bandit) or bandit.destroyed < INF:
			continue
		var line: Vector3 = bandit.frame.origin - battle.arena.position
		if line.length() < 1400 and absf(aside(battle.arena.attitude, line)) > 2.4 and bandit.velocity.normalized().dot(-line.normalized()) > .9:
			if who != "cockpit" and radio.fresh("six", 25):
				if who == "magic":
					magic(["six"], radio.CALL, 2.0)
				else:
					radio.say(who, ["six"], radio.CALL, 2.0)
		if near == null or line.length() < near.frame.origin.distance_to(battle.arena.position):
			near = bandit
	if who == "back" and near and near.frame.origin.distance_to(battle.arena.position) < 3200 and not radio.busy() and radio.fresh("tally", 26):
		var hour := posmod(roundi(aside(battle.arena.attitude, near.frame.origin - battle.arena.position) / (PI / 6)), 12)
		radio.say(who, ["tally.%d" % (hour if hour else 12)], radio.NEWS, 1.5)


# -- Damage ---------------------------------------------------------------------------

func _damage(game: Node, battle: Node, from: float, to: float) -> void:
	var hull = battle.hull
	var two := two_seats(game)
	if new_at(hull.lost, from, to):
		radio.queue.clear() # Nothing else matters now.
		radio.say("cockpit", ["eject"])
		if two:
			radio.say("back", ["doomed"], radio.URGENT, 3.0)
		return
	if hull.lost < INF:
		return
	if new_at(hull.struck, from, to) and radio.fresh("hit", 8):
		radio.say("back" if two else "you", ["hit"], radio.URGENT, 1.5)
	for blaze in hull.blazes:
		if new_at(blaze[0], from, to):
			radio.say("cockpit", ["fire"])
			var mate: String = radio.war.mate()
			if two:
				radio.say("back", ["fire"], radio.CALL, 5.0)
			elif mate:
				radio.say(mate, ["smoke"], radio.CALL, 5.0)
			elif radio.war.awacs:
				magic(["hit"], radio.CALL, 6.0)
		elif new_at(blaze[1], from, to) and two:
			radio.say("back", ["out"], radio.CALL, 4.0)


func _ejection(game: Node, from: float, to: float) -> void:
	if game.ejection.active and _fell == INF:
		_fell = radio.clock
		radio.say("you", ["bail"], radio.URGENT, 1.0)
	elif game.ejection.active and radio.clock > _fell + 4 and radio.fresh("chute", INF):
		var mate: String = radio.war.mate()
		if mate:
			radio.say(mate, ["lost"], radio.CALL)
		if radio.war.awacs:
			magic(["chute"], radio.CALL, 12.0)


# -- The controller of a dogfight -----------------------------------------------------

func _control(game: Node, duel: Node) -> void:
	if game.strain.to_edge(game) < EDGE and radio.fresh("edge", 14):
		magic(["edge"], radio.CALL, 3.0)
	if duel.wave != _wave: # A new picture for the next ones.
		_wave = duel.wave
		_picture = false
		_holding = true
		_apart = true
	var there: Array = duel.bandits.filter(func(b) -> bool: return b.destroyed == INF)
	if there.is_empty():
		return
	var me: Vector3 = duel.arena.position
	there.sort_custom(func(a, b) -> bool: return a.frame.origin.distance_squared_to(me) < b.frame.origin.distance_squared_to(me))
	var first: Node3D = there[0]
	var far: float = first.frame.origin.distance_to(me)
	var group := there.filter(func(b) -> bool: return b.frame.origin.distance_to(first.frame.origin) < NEAR_BY)
	var report := contact(group.size(), me, first.frame.origin, first.velocity)
	if not _picture:
		_picture = radio.clock > 1.2
		if _picture:
			magic(report + (["more"] if group.size() < there.size() else []), radio.CALL, 10.0)
		return
	# The reserve has been called in.
	var holding: bool = there.any(func(b) -> bool: return b.mode == b.HOLD)
	if _holding and not holding:
		var second: Array = duel.bandits.slice(2).filter(func(b) -> bool: return b.destroyed == INF)
		if second:
			var line := contact(1, me, second[0].frame.origin, second[0].velocity)
			magic(["second", line[1], line[2], line[3]], radio.CALL, 8.0)
	_holding = holding
	if far > 3500:
		_apart = true
	elif _apart and far < MERGE:
		_apart = false
		magic(["merged"], radio.CALL, 2.0)
	if far > 3000 and not radio.busy() and radio.quiet_for() > LULL:
		magic(report, radio.NEWS, 3.0)
