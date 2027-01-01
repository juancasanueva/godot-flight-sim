extends "res://tests/controls.gd"
## The HUD that replaces the flight instruments while a weapon is selected.
const Stroke := preload("res://flight/gunnery/stroke.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const DT := 1.0 / 60
## What the HUD calls the heat seeker and the long missile of each jet; every other jet has the first pair.
const PAIRS := {"": ["AIM-9X", "AIM-120"], "Barak": ["AIM-9", "AIM-120"], "Typhoon": ["AIM-9", "AIM-120"],
	"Warthog": ["AIM-9M", "AIM-120"], "Tomcat": ["AIM-9", "AIM-54"], "Kurnass": ["AIM-9", "AIM-7"],
	"Mirage": ["MAGIC 2", "MICA"], "Rafale": ["MICA", "METEOR"], "Flanker": ["R-73", "R-77"], "Fulcrum": ["R-73", "R-27R"],
	"Felon": ["R-74M2", "R-77M"], "Flagon": ["R-60", "R-98"], "Fishbed": ["R-60M", "R-3R"]}

var combat
var duel


func fly(seconds: float) -> void:
	for i in roundi(seconds * 60):
		game._physics_process(DT)
	game._process(0)


func row(label: String) -> Array:
	for item in combat.rows:
		if item[0] == label:
			return item
	return []


func test() -> void:
	screen.size = Vector2i(1600, 900)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	combat = game.cannon.combat
	duel = game.missions.duel
	key(KEY_SPACE)
	fly(.1)
	check(not combat.visible, "Weapons safe: the flight instruments stay")
	key(KEY_Z)
	fly(.1)
	check(combat.visible and row("GUN") == ["GUN", "4800", true], "Guns selected: %s" % [combat.rows])
	check(not row("AIM-9X").is_empty() and row("AIM-9X")[1] == "∞" and not row("AIM-9X")[2], "Unlimited missiles in free flight")
	check(not row("AGM-65").is_empty(), "The Maverick by its name: %s" % [combat.rows])
	check(row("FLR").is_empty() and row("DMG").is_empty() and combat.blips.is_empty(), "Nothing to fight")
	for i in 4:
		key(KEY_Z)
	game._process(0)
	check(not combat.visible, "Safe again")
	_names()
	_radar()
	_warnings()
	_messages()
	_views()
	_range()
	for text in ["TIME SCORE TARGET SPEED ALT GUN AGM GBU FLR CHF DMG 0123456789 % : . - + / > < ∞",
			"MISSILE ALERT WARNING SHOOT HIT DESTROYED MISSED ENGINE FIRE THROTTLE IDLE WAVE KILLS BEST NEW RECORD SU-57 MIG-29 KM"]:
		for i in text.length():
			check(text[i] == " " or Stroke.GLYPHS.has(text[i]), "The stroke font draws '%s'" % text[i])
	print("Combat HUD: ", "FAILED" if failed else "OK")
	quit(int(failed))


## Every jet names its own missiles, in letters that the font has and the column holds.
func _names() -> void:
	var cannon = game.cannon
	for model in Aircraft.LABELS:
		cannon.reset(model, false)
		cannon.rounds.model = "Falcon" # The jet on screen has no gun pods of the Su-15.
		combat._stores(cannon, null)
		var names: Array = combat.rows.map(func(item): return item[0])
		check(names == ["GUN"] + PAIRS.get(model, PAIRS[""]) + ["AGM-65"], "Weapons of %s: %s" % [model, names])
		for item in combat.rows:
			check(Stroke.width(item[0], 13) + Stroke.width("  6000" if item[0] == "GUN" else "  4", 13) < 148, "Room for " + item[0])
			for letter in item[0]:
				check(letter == " " or Stroke.GLYPHS.has(letter), "The stroke font draws '%s'" % letter)
	cannon.reset(game.effects.trim.airframe, false)


func _radar() -> void:
	game.missions.board.skill = 2
	duel.seed = 4
	game.missions.launch(game.missions.board.DUEL)
	fly(.1)
	check(combat.visible and combat.blips.size() == 4, "Every bandit is on the radar")
	var lead: Dictionary = combat.blips[0]
	check(lead.at.y < -.5 and absf(lead.at.x) < .1, "Ahead is up: %s" % lead.at)
	check(absf(absf(lead.heading) - PI) < .2, "Its nose points at us: %s" % lead.heading)
	var yaw: float = game.plane.yaw
	game.plane.yaw = yaw - PI / 2
	game.place_jet()
	game._process(0)
	check(combat.blips[0].at.x < -.5, "Turn right and it moves to the left: %s" % combat.blips[0].at)
	game.plane.yaw = yaw
	game.place_jet()
	duel.bandits[3].frame.origin += Vector3(0, 0, 40000)
	duel.bandits[3].track[-1].origin += Vector3(0, 0, 40000)
	game._process(0)
	var far: Dictionary = combat.blips.filter(func(b): return b.beyond).back()
	check(maxf(absf(far.at.x), absf(far.at.y)) <= 1, "Out of range it waits at the edge: %s" % far.at)
	check(combat.blips.filter(func(b): return b.locked).size() == 1, "The locked one is marked")
	game.cannon.mode = game.cannon.Weapon.SAFE
	game._process(0)
	check(combat.visible and combat.blips.size() == 4, "The radar works with weapons safe")
	game.cannon.mode = game.cannon.Weapon.LONG


func _warnings() -> void:
	var calm: Color = combat.ink
	check(combat.alert == "" and calm.g > calm.r, "Green and quiet")
	duel.bandits[0].locking = 2.2
	game._process(0)
	check(combat.alert == "WARNING" and combat.ink.r > combat.ink.g, "Red when an enemy locks on")
	check(game.cannon.sight.color == combat.ink, "The whole sight turns")
	duel.threats.fire(duel.bandits[0], false, duel.arena)
	game._process(0)
	check(combat.alert == "MISSILE ALERT" and combat.incoming.size() == 1, "Missile in the air")
	check(combat.blips.filter(func(b): return b.missile).size() == 1, "And on the radar")
	check(absf(angle_difference(combat.incoming[0], 0)) < .4, "From the front: %s" % combat.incoming)
	duel.threats.shots[0].fooled = duel.decoys.release(1, 0, game.jet.transform, Vector3.ZERO)
	duel.bandits[0].locking = 0
	game._process(0)
	check(combat.alert == "" and combat.incoming.is_empty(), "Decoyed: no longer a threat")
	check(row("FLR")[1] == "12" and row("CHF")[1] == "12" and row("AIM-120")[1] == "4", "Stores: %s" % [combat.rows])
	duel.hull.hit(38, game.cannon.rounds.elapsed)
	game._process(0)
	check(row("DMG")[1] == "38%", "Damage: %s" % [row("DMG")])
	duel.hull.hit(30, game.cannon.rounds.elapsed)
	game._process(0)
	check(combat.caution == "ENGINE FIRE   THROTTLE IDLE", "Fire drill")


func _messages() -> void:
	game.missions.launch(game.missions.board.DUEL)
	fly(.1)
	check(combat.message == "", "No news yet")
	var gun = game.cannon.rounds
	gun.journal({"surface": "metal", "time": gun.elapsed, "target_id": 0, "position": Vector3.ZERO, "normal": Vector3.UP, "velocity": Vector3.UP})
	game._process(0)
	check(combat.message == "HIT", "Hit")
	gun.journal({"surface": "metal", "time": gun.elapsed, "enemy": true, "position": Vector3.ZERO, "normal": Vector3.UP, "velocity": Vector3.UP})
	game._process(0)
	check(combat.message == "HIT", "Their hits are not ours")
	gun.journal({"surface": "explosion", "time": gun.elapsed, "target_id": 0, "position": Vector3.ZERO, "normal": Vector3.UP, "velocity": Vector3.UP})
	game._process(0)
	check(combat.message == "DESTROYED", "Kill")
	fly(2)
	check(combat.message == "", "Then it clears")
	key(KEY_SPACE)
	check(game.cannon.missiles.shots.size() == 1, "Launch")
	var shot = game.cannon.missiles.shots[0]
	shot.lure(gun.elapsed, game.plane.position + Vector3(0, 0, -3000))
	duel._answered[shot] = true
	fly(shot.end - gun.elapsed + .1)
	check(combat.message == "MISSED", "A decoyed missile: %s" % combat.message)
	# Two at the same jet: what the second one does after the kill is no news.
	game.missions.launch(game.missions.board.DUEL)
	fly(.1)
	for bandit in duel.bandits:
		bandit.decoys = 0
	for i in 2:
		game._process(0)
		key(KEY_SPACE)
		game.cannon._held.fill(false) # The finger is off it again.
		fly(.1)
	var pair: Array = game.cannon.missiles.shots
	check(pair.size() == 2 and pair[0].target == pair[1].target, "Two in a row: %d" % pair.size())
	if pair.size() < 2:
		return
	pair[1].lure(gun.elapsed, game.plane.position + Vector3(0, 0, -3000))
	pair[1].end = pair[0].end + .3
	fly(pair[1].end - gun.elapsed + .1)
	check(pair[1].resolved and combat.message == "DESTROYED", "The kill counts: %s" % combat.message)
	game.missions.tops.fill(0)


func _views() -> void:
	game.missions.launch(game.missions.board.DUEL)
	fly(.1)
	check(combat.time.begins_with("00:00") and combat.tally == "WAVE 1   KILLS 0", "Clock and tally: %s %s" % [combat.time, combat.tally])
	check(combat.extra == "", "No record to beat yet: %s" % combat.extra)
	game.missions.previous = 3
	game._process(0)
	check(combat.extra == "BEST 3", "The record: %s" % combat.extra)
	for i in 4:
		duel.bandits[i].destroyed = 0
	game._process(0)
	check(combat.tally == "WAVE 1   KILLS 4" and combat.extra == "NEW RECORD", "Beaten: %s %s" % [combat.tally, combat.extra])
	game.missions.board.unlimited = true
	game.missions.launch(game.missions.board.DUEL)
	game._process(0)
	for item in ["GUN", "AIM-9X", "AIM-120", "FLR", "CHF"]:
		check(row(item)[1] == "∞", "Without end: %s" % [row(item)])
	game.missions.board.unlimited = false
	game.missions.launch(game.missions.board.DUEL)
	fly(.1)
	check(combat.target.begins_with("SU-57"), "Target: %s" % combat.target)
	check(combat.instruments, "Speed and altitude beside the centre")
	key(KEY_I)
	game._process(0)
	check(combat.visible and not combat.instruments, "The cockpit has its own")
	key(KEY_I)
	key(KEY_H)
	game._process(0)
	check(not combat.visible, "H hides everything")
	key(KEY_H)
	for code in [KEY_P, KEY_L, KEY_ESCAPE]:
		key(code)
		game._process(0)
		check(not combat.visible, "Not in photos, replays or the pause screen")
		key(code)
	game._process(0)
	check(combat.visible, "And back")


func _range() -> void:
	game.start(game.RANGE, game.FLYING)
	fly(.1)
	check(not combat.visible, "The range starts safe")
	key(KEY_Z)
	game._process(0)
	check(combat.tally == "RANGE   0 / 22" and combat.time.begins_with("00:00"), "Range: %s %s" % [combat.time, combat.tally])
	check(combat.blips.size() == 22 and combat.blips.any(func(b): return b.surface) and combat.blips.any(func(b): return not b.surface),
		"Surface and air targets")
