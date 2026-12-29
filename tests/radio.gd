extends "res://tests/controls.gd"
## Who speaks when: the banks, the one frequency, fights, airfields, the carrier and the
## warnings of the cockpit. The campaign has its own test.
const Radio := preload("res://flight/radio/radio.gd")
const Listener := preload("res://flight/radio/listener.gd")
const Fields := preload("res://flight/radio/fields.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const DT := 1.0 / 60
const CITIES := {
	"york": preload("res://scenery/nyc/airports/sites.gd"), "paris": preload("res://scenery/paris/airports/sites.gd"),
	"rio": preload("res://scenery/rio/airports/sites.gd"), "cape": preload("res://scenery/cape/airports/sites.gd")}

var radio
var ops


func fly(seconds: float) -> void:
	for i in roundi(seconds * 60):
		game._physics_process(DT)
		game._process(DT)


## What has been said since the last question, by whom: ["magic: Skyline 1, Magic, ..."].
func said() -> Array:
	var out: Array = radio.log.map(func(c) -> String: return "%s: %s" % [c.who, c.text])
	radio.log.clear()
	return out


## Lets everybody finish, and tells what they said.
func heard(seconds := 6.0) -> String:
	for i in roundi(seconds * 60):
		radio.clock += DT
		radio._next()
	return "\n".join(said())


func calls(text: String, words: Array, what: String) -> void:
	check(words.any(func(w: String) -> bool: return w in text), "%s: %s" % [what, text])


func test() -> void:
	banks()
	compass()
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	ops = game.missions
	ops.folder = "user://test-radio-%d" % Time.get_ticks_usec()
	radio = game.radio
	frequency()
	setting()
	dogfight()
	missiles()
	back_seat()
	runway()
	every_runway()
	around()
	carrier()
	warnings()
	alone_up_there()
	chatter()
	radio.clear()
	await create_timer(.15).timeout # The mixer lets go of the last call.
	print("RADIO: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func has(who: String, id: String) -> void:
	check(Radio.bank(who).clips.has(id), "%s can say %s" % [who, id])


func banks() -> void:
	var clips := 0
	for file in DirAccess.get_files_at("res://flight/radio/banks"):
		var who := file.get_slice(".", 0)
		var bank := Radio.bank(who)
		for id in bank.clips:
			check(bank.texts[id].size() == bank.clips[id].size(), "A text for every clip of %s %s" % [who, id])
			for i in bank.clips[id].size():
				var clip: AudioStreamWAV = bank.clips[id][i]
				clips += 1
				check(clip and clip.get_length() > .04 and clip.get_length() < 9, "%s %s has a sound" % [who, id])
				check(who == "static" or not bank.texts[id][i].is_empty(), "%s %s has words" % [who, id])
	check(clips > 900, "All the clips: %d" % clips)
	# Every airfield and both ends of every runway.
	for ends in Fields.SFO:
		for end in ends:
			has("bay", "off." + end)
			has("bay", "land." + end)
	var towns := {"bay": preload("res://scenery/airport/sites.gd").FIELDS}
	for city in CITIES:
		towns[city] = CITIES[city].fields()
	has("bay", "field.SFO")
	for city in towns:
		for site in towns[city]:
			has(city, "field." + site.code)
			for strip in site.strips:
				for end in [strip[3], strip[4]]:
					has(city, "off." + end)
					has(city, "land." + end)
		for b in 36:
			has(city, "wind.%03d" % (b * 10))
		for n in range(2, 42, 2):
			has(city, "at.%d" % n)
	for name in Roster.CALLSIGNS[0]:
		for who in ["magic", "bay", "jack", "jill"]:
			has(who, "call." + name)
	# Any of the three may be the one who sees it.
	for who in ["two", "three", "four"]:
		for id in ["in", "airborne", "attack", "cover", "form", "bomb", "unable", "fox2", "fox3", "guns", "splash", "defend", "hit",
				"down", "good", "ground", "missile", "sam", "again", "break.left", "break.right", "six", "smoke", "lost"]:
			has(who, id)
	for n in range(1, 9):
		for who in ["magic", "bay", "jack", "jill"]:
			has(who, "num.%d" % n)
	for b in 36:
		has("magic", "bear.%03d" % (b * 10))
	for n in range(1, 41):
		has("magic", "range.%d" % n)


func compass() -> void:
	check(Listener.course(Vector3(0, 0, -5)) == 0 and Listener.course(Vector3(5, 0, 0)) == 90, "North is ahead, east to the right")
	check(Listener.course(Vector3(-5, 0, .1)) == 270 and Listener.course(Vector3(-.01, 9, -5)) == 0, "West, and all around")
	check(is_equal_approx(Listener.aside(Basis.IDENTITY, Vector3(3, 0, 0)), PI / 2), "The right is positive")
	var east := Basis(Vector3.UP, -PI / 2)
	check(is_equal_approx(Listener.aside(east, Vector3(0, 0, -3)), -PI / 2), "Heading east, north is to the left")
	var line := Listener.contact(2, Vector3.ZERO, Vector3(0, 100, -9260), Vector3(0, 0, 200))
	check(line == ["count.2", "bear.000", "range.5", "hot"], "Two of them, five miles north, inbound: %s" % [line])
	check(Listener.contact(7, Vector3.ZERO, Vector3(2000, 0, 0), Vector3(200, 0, 0)) == ["count.many", "bear.090", "range.1", "cold"], "Many, running")


func frequency() -> void:
	game.start(4, game.FLYING)
	check(radio.mode == radio.SUBTITLES and not radio.busy(), "On with subtitles, and silent")
	radio.say("magic", ["clean"], radio.NEWS)
	radio.say("magic", ["radar"], radio.CALL)
	check(not radio.say("magic", ["station"], radio.CHAT), "Small talk does not queue")
	radio._next()
	check(radio.now.text in ["radar contact.", "I have you on radar."], "What matters more goes first")
	check(radio._net.playing and radio.now.length > .5, "It sounds")
	radio.say("magic", ["missile"], radio.URGENT, 1.5)
	radio._next()
	check("issile" in radio.now.text, "An urgent call cuts the other one short")
	check(radio.queue.is_empty(), "and drops the news")
	radio.say("magic", ["clean"], radio.NEWS, .5)
	check("clean" not in heard(4), "What comes too late is not said")
	radio.say("magic", ["taken"], radio.NEWS)
	check(not radio.say("magic", ["station"]) or radio.queue.size() == 2, "Two different calls wait")
	check(not radio.say("magic", ["station"]), "The same call waits only once")
	radio._next()
	radio.say("cockpit", ["pullup"])
	check(radio._speaker.playing and radio._net.playing and radio.warning.text == "Pull up! Pull up!", "The cockpit speaks over the radio")
	var at: float = radio.clock
	key(KEY_ESCAPE)
	game._process(DT)
	check(radio._held and radio._net.stream_paused and radio.clock == at, "Nobody speaks in the pause")
	key(KEY_ESCAPE)
	game._process(DT)
	check(not radio._held and radio.clock > at and radio.now, "It goes on afterwards")
	key(KEY_P)
	game._process(DT)
	check(radio._held, "Not on a photo")
	key(KEY_P)
	key(KEY_F2)
	game._process(DT)
	check(radio._held, "Not under the settings")
	key(KEY_ESCAPE)
	game._process(DT)
	check(not radio._held, "But after them")
	game.start(4, game.FLYING)
	check(radio.now == null and radio.queue.is_empty() and radio.log.is_empty(), "A new flight starts in silence")


func setting() -> void:
	var page = game.settings
	check(page.TITLES[5] == "Radio" and page.RADIO.size() == 3, "The row of the radio")
	for value in [0, 1, 2]:
		page.values[5] = value
		page.apply()
		check(radio.mode == value and radio.enabled == (value > 0), "Setting %d" % value)
	key(KEY_N)
	check(radio.mode == radio.OFF and not radio.say("you", ["fox2"]), "N switches it off")
	key(KEY_N)
	check(radio.mode == radio.SOUND, "and back to what it was")
	fly(DT)
	check(not radio.visible, "Voices without text")
	page.values[5] = 1
	page.apply()
	fly(DT)
	check(radio.visible, "Voices with text")


func duel() -> Node:
	ops.board.skill = 0
	ops.launch(ops.Board.DUEL)
	game.state = game.FLYING
	ops.duel.threats.rng.seed = 5
	return ops.duel


## Threats and bandits stay away while something else is tried.
func alone(fight: Node) -> void:
	for bandit in fight.bandits:
		bandit.missiles = 0
	fight._launched = INF


func dogfight() -> void:
	var fight := duel()
	alone(fight)
	fly(2)
	var words := "\n".join(said())
	calls(words, ["two bandits", "pair of bandits"], "The controller has two of them")
	check("Skyline 1, Magic," in words and "miles," in words, "with bearing and range: %s" % words)
	check(words.contains("behind them"), "and there are more: %s" % words)
	heard(8)
	# The first missile, by the kind that is loaded.
	var gun = game.cannon
	for shot in [[gun.Weapon.SHORT, "Fox two!"], [gun.Weapon.LONG, "Fox three!"]]:
		gun.mode = shot[0]
		gun.missiles.reset()
		check(gun.missiles.launch(fight.bandits[0], gun.rounds.elapsed, game.jet.transform, gun.missile), "A launch")
		fly(.1)
		check("you: " + shot[1] in "\n".join(said()) + heard(2), shot[1])
		gun.missiles.reset()
	gun.missile.name = "AIM-7"
	gun.missiles.launch(fight.bandits[0], gun.rounds.elapsed, game.jet.transform, gun.missile)
	fly(.1)
	check("you: Fox one!" in "\n".join(said()) + heard(2), "A missile that needs the radar is Fox one")
	gun.missiles.reset()
	heard()
	for i in 4:
		var target: Node3D = fight.bandits[i]
		for n in target.armor:
			gun.training.strike(gun.training.targets.find(target), gun.rounds.elapsed)
		fly(.1)
		words = "\n".join(said()) + heard(9)
		check("Splash %s!" % ["one", "two", "three", "four"][i] in words, "Kill %d: %s" % [i + 1, words])
		calls(words, [["three bandits left"], ["two bandits left"], ["one bandit left"], ["picture clean", "sky is clear"]][i], "What is left")
	# The next wave.
	heard(12)
	fly(fight.LULL)
	alone(fight)
	heard(4)
	fly(.6)
	words = "\n".join(said()) + heard(9)
	check(fight.wave == 2 and "Skyline 1, Magic," in words and "behind them" in words, "The controller sees the next wave: %s" % words)
	calls(words, ["two bandits", "pair of bandits"], "with its first pair")
	# One call for a salvo.
	fight = duel()
	alone(fight)
	fly(2)
	heard(8)
	gun.mode = gun.Weapon.LONG
	gun.missile.name = "AIM-120"
	for i in 3:
		check(gun.missiles.launch(fight.bandits[0], gun.rounds.elapsed, game.jet.transform, gun.missile), "Missile %d" % i)
		fly(.2)
	words = "\n".join(said()) + heard(6)
	check(words.count("Fox three!") == 1, "Three missiles, one call: %s" % words)
	gun.mode = gun.Weapon.SHORT
	gun.missiles.launch(fight.bandits[0], gun.rounds.elapsed, game.jet.transform, gun.missile)
	fly(.1)
	check("Fox two!" in "\n".join(said()) + heard(2), "But another kind behind them is called")
	# Whoever switches the radio off keeps the score.
	fight = duel()
	alone(fight)
	fly(2)
	radio.enabled = false
	for i in 2:
		if i == 1:
			radio.enabled = true
			heard(8)
		for n in fight.bandits[i].armor:
			gun.training.strike(gun.training.targets.find(fight.bandits[i]), gun.rounds.elapsed)
		fly(.1)
	words = "\n".join(said()) + heard(9)
	check("Splash two!" in words and "Splash one!" not in words, "The second one, though nobody heard of the first: %s" % words)
	# The own kill waits for a long report.
	fight = duel()
	alone(fight)
	fly(.1)
	radio.clear()
	radio.say("magic", ["hail", "count.many", "bear.040", "range.12", "hot", "more"])
	radio._next()
	said()
	for n in fight.bandits[0].armor:
		gun.training.strike(gun.training.targets.find(fight.bandits[0]), gun.rounds.elapsed)
	fly(.1)
	check("Splash one!" in heard(12), "The pilot's own kill is not lost behind a report")
	# A site that switches off its radar has no decoys.
	const Range := preload("res://flight/gunnery/range.gd")
	for kind in [Range.DRONE, Range.RADAR]:
		var lost := preload("res://flight/gunnery/missiles.gd").Shot.new()
		lost.target = Range.Target.new()
		lost.target.kind = kind
		lost.start = gun.rounds.elapsed - 5
		lost.end = gun.rounds.elapsed
		lost.lured = lost.end - 1
		lost.resolved = true
		radio.clear()
		radio._over = -10
		gun.missiles.shots.append(lost)
		radio.fight._own(game, lost.end - .1, lost.end + .1)
		words = heard(3)
		check(words.is_empty() == (kind == Range.RADAR), "Decoys of target kind %d: %s" % [kind, words])
		gun.missiles.shots.erase(lost)
		for node in [lost.model, lost.target.fire, lost.target.glow, lost.target]:
			node.free()
	# A dogfight above an airport is nobody's approach.
	fight = duel()
	alone(fight)
	var strip: Dictionary = radio.fields._strips[0]
	var before: Vector2 = strip.at - strip.way * 3000
	game.plane.position = Vector3(before.x, 400, before.y)
	game.plane.yaw = atan2(-strip.way.x, -strip.way.y)
	fly(.6)
	words = "\n".join(said()) + heard(9)
	check("cleared to land" not in words, "No clearance in a dogfight: %s" % words)


func missiles() -> void:
	# From the left, from the right, and the third one is fooled.
	for side in [-1, 1]:
		var fight := duel()
		alone(fight)
		fly(.5)
		said()
		var pose: Transform3D = game.jet.transform
		var from: Vector3 = pose * Vector3(2400 * side, 0, -300)
		var shot = fight.threats.loose(from, (pose.origin - from).normalized() * 500, false, 1.0, fight.arena, null)
		shot.shooter = fight.bandits[0]
		fly(.1)
		var words := "\n".join(said())
		calls(words, ["issile"], "The launch is called")
		fly(3)
		words = "\n".join(said())
		check(("Break left" if side < 0 else "Break right") in words, "Break towards it, side %d: %s" % [side, words])
		check(not ("Break right" if side < 0 else "Break left") in words, "and only there: %s" % words)
	# Two missiles, one right after the other.
	var salvo := duel()
	alone(salvo)
	fly(.5)
	heard()
	for i in 2:
		var pose: Transform3D = game.jet.transform
		var from: Vector3 = pose * Vector3(900, 0, -5200)
		salvo.threats.loose(from, (pose.origin - from).normalized() * 300, false, 1.0, salvo.arena, null).shooter = salvo.bandits[0]
		fly(1.8)
	var both := "\n".join(said()) + heard()
	check(both.count("missile in the air!") + both.count("missile launch!") == 1, "The first launch is called: %s" % both)
	calls(both, ["another missile!", "another launch!"], "and the next one in short")
	var fight := duel()
	fly(.1)
	said()
	fight._hurt(30, game.cannon.rounds.elapsed)
	fly(.1)
	calls("\n".join(said()), ["I'm hit!", "I've taken a hit!"], "A hit hurts")
	fight._hurt(45, game.cannon.rounds.elapsed)
	fly(.1)
	check("cockpit: Warning. Engine fire." in said(), "The fire warning")
	calls(heard(), ["trailing smoke"], "The controller sees it")
	fight._hurt(100, game.cannon.rounds.elapsed)
	fly(.1)
	check("cockpit: Eject! Eject!" in said(), "The jet is lost")


func back_seat() -> void:
	game.change_aircraft("Strike")
	check(Listener.two_seats(game), "Two people in an F-15E")
	var fight := duel()
	alone(fight)
	fly(.5)
	said()
	var pose: Transform3D = game.jet.transform
	var from: Vector3 = pose * Vector3(0, 0, 2600)
	var shot = fight.threats.loose(from, (pose.origin - from).normalized() * 500, true, 1.0, fight.arena, null)
	shot.shooter = fight.bandits[0]
	fly(.1)
	calls("\n".join(said()), ["back: Missile! On our six!", "back: Missile, behind us!"], "The back seat looks behind")
	shot.fooled = fight.decoys.release(0, game.cannon.rounds.elapsed, pose, Vector3.ZERO)
	fly(.1)
	calls("\n".join(said()) + heard(2), ["took the flares", "flares worked"], "and sees the flares work")
	# The jet breaks already: only the decoys are missing, if there are any.
	for left in [3, 0]:
		fight.flares = left
		radio._said.clear()
		var lean: float = game.plane.roll
		game.plane.roll = -1.2
		radio.fight._evade(game, shot, 1.0 if -game.plane.attitude().x.y > 0 else -1.0)
		game.plane.roll = lean
		var call := heard(2)
		check(("lares!" in call) == (left > 0), "%d flares left: %s" % [left, call])
	fight._hurt(75, game.cannon.rounds.elapsed)
	fly(.1)
	fight._hurt(100, game.cannon.rounds.elapsed)
	fly(.1)
	var last := "\n".join(said()) + heard()
	check("Eject!" in last and "hrottle back" not in last.get_slice("cockpit: Eject! Eject!", 1), "Nobody talks about the fire of a lost jet: %s" % last)
	game.change_aircraft("Falcon")


func runway() -> void:
	game.start(5, game.FLYING)
	fly(.8)
	var words := "\n".join(said()) + heard(12)
	check("bay: Skyline 1, San Francisco Tower," in words and "runway 28R, cleared for take-off." in words, "Cleared for take-off: %s" % words)
	calls(words, ["you: Cleared for take-off.", "you: Rolling."], "The pilot answers")
	game.runway.rolling = false
	game.plane.position.y += 60
	game.plane.speed = 120
	game.plane.pitch = .1
	fly(.4)
	calls("\n".join(said()) + heard(), ["good flight", "good day"], "Good bye")
	game.start(6, game.FLYING)
	fly(.6)
	words = "\n".join(said()) + heard(12)
	check("runway 28R, cleared to land." in words and "wind" in words, "Cleared to land: %s" % words)
	fly(3)
	check("cleared to land" not in "\n".join(said()) + heard(), "Once is enough")
	# Every other field from its own approach.
	for i in game.regional_fields.size():
		var site: Dictionary = game.regional_fields[i]
		game.start(game.REGIONAL + 2 * i + 1, game.FLYING)
		fly(.6)
		words = "\n".join(said()) + heard(12)
		check(Radio.bank("bay").texts["field." + site.code][0] in words and Radio.bank("bay").texts["land." + site.strips[0][3]][0] in words, "%s: %s" % [site.code, words])


## On the centerline of every runway of the five cities the tower means that one.
func every_runway() -> void:
	game.start(6, game.FLYING)
	var fields = radio.fields
	var own: Array = fields._strips
	var towns := {"bay": []}
	for site in game.regional_fields:
		towns.bay.append(site)
	for city in CITIES:
		towns[city] = CITIES[city].fields()
	var ends := 0
	for city in towns:
		fields._strips = own.duplicate() if city == "bay" else []
		if city != "bay":
			for site in towns[city]:
				for strip in site.strips:
					fields._strip(site.code, strip)
		for strip in fields._strips:
			ends += 1
			for far in [5000, 3000, 1500, 500]:
				game.clearance = far * .06
				game.plane.climb = -4
				game.plane.yaw = atan2(-strip.way.x, -strip.way.y)
				fields._cleared = ""
				var found: Dictionary = fields._final(game, strip.at - strip.way * far)
				check(found and found.code == strip.code and found.name == strip.name, "%s %s from %d m, not %s" % [strip.code, strip.name, far, found.get("name")])
	check(ends > 60, "All the ends: %d" % ends)
	# The two at Santos Dumont are close together. Changing over is noticed all the same.
	fields._strips = []
	for site in towns.rio:
		for strip in site.strips:
			fields._strip(site.code, strip)
	for pair in [["20L", "20R"], ["20R", "20L"]]:
		var other: Dictionary = fields._strips.filter(func(strip) -> bool: return strip.code == "SBRJ" and strip.name == pair[1])[0]
		game.clearance = 60
		game.plane.yaw = atan2(-other.way.x, -other.way.y)
		fields._cleared = "SBRJ" + pair[0]
		check(fields._final(game, other.at - other.way * 800).name == pair[1], "From %s over to %s" % pair)
	fields._cleared = ""
	# Between two of them the tower does not change its mind at every gust.
	fields._strips = own
	var left: Dictionary = own.filter(func(strip) -> bool: return strip.name == "28L")[0]
	var right: Dictionary = own.filter(func(strip) -> bool: return strip.name == "28R")[0]
	game.plane.yaw = atan2(-left.way.x, -left.way.y)
	var gap: float = (left.at - right.at).dot(left.way.orthogonal())
	for name in ["28L", "28R"]:
		fields._cleared = "SFO" + name
		for off in [-8, 8]:
			var at: Vector2 = left.at - left.way * 3000 - left.way.orthogonal() * (gap * .5 + off)
			check(fields._final(game, at).name == name, "Halfway, %d m off: %s stays" % [off, name])


## Another try at the same runway is another clearance.
func around() -> void:
	for wait in [3.0, 40.0]:
		game.start(6, game.FLYING)
		fly(.6)
		heard(12)
		var pose := [game.plane.position, game.plane.yaw]
		var field = radio.fields
		check(field._cleared == "SFO28R", "Cleared")
		game.plane.yaw += PI
		for i in roundi(wait * 60):
			field.listen(game, 0, 0, DT)
		game.plane.position = pose[0]
		game.plane.yaw = pose[1]
		game.clearance = 200
		radio.clear()
		for i in 60:
			field.listen(game, 0, 0, DT)
		var words := heard(12)
		check(("cleared to land." in words) == (wait > 30), "After %d s away: %s" % [wait, words])


func carrier() -> void:
	game.start(game.LAUNCH, game.FLYING)
	fly(.8)
	calls("\n".join(said()), ["paddles: You're in tension", "paddles: Catapult is ready"], "On the catapult")
	game.deck.restrained = false
	game.deck.launching = true
	fly(2.4)
	calls("\n".join(said()) + heard(), ["Good shot", "Good luck"], "Off the bow")
	game.start(game.RECOVERY, game.FLYING)
	game.deck.assist = true
	var words := ""
	for i in 60 * 40:
		game._physics_process(DT)
		game._process(DT)
		if game.deck.landed:
			break
	fly(.4)
	words = "\n".join(said()) + heard()
	check(game.deck.landed and "Call the ball." in words and "Roger ball." in words, "The approach: %s" % words)
	check("the %s wire" % ["one", "two", "three", "four"][game.deck.wire] in words, "Wire %d: %s" % [game.deck.wire + 1, words])
	check("Tower" not in words, "The towers have nothing to do with it")
	# The crew of the deck is there in a dogfight too.
	alone(duel())
	fly(.1)
	heard(12)
	var end: float = game.deck.AIM + 900
	game.plane.position = game.deck.CENTER + Vector3(game.deck.lane(end), game.deck.FLOOR + 55, end)
	game.plane.yaw = game.deck.angle
	fly(.4)
	words = "\n".join(said()) + heard(9)
	check("Call the ball." in words, "The ship in a dogfight: %s" % words)
	# Too far right, and too low.
	for row in [[Vector3(18, 40, 700), ["ome left", "Left for"]], [Vector3(-18, 40, 700), ["ome right", "Right for"]], [Vector3(0, 20, 800), ["low"]]]:
		game.start(game.RECOVERY, game.FLYING)
		fly(.1)
		radio.fields._calls = 1
		var z: float = game.deck.AIM + row[0].z
		game.plane.position = game.deck.CENTER + Vector3(game.deck.lane(z) + row[0].x, game.deck.FLOOR + row[0].y, z)
		radio._over = -10
		fly(.4)
		calls("\n".join(said()), row[1], "The signal officer at %s" % row[0])
	game.deck.bolters += 1
	fly(.3)
	check("paddles: Bolter! Bolter! Bolter!" in said(), "A bolter")


func warnings() -> void:
	game.start(4, game.FLYING)
	game.plane.position = Vector3(-3000, 900, 5000)
	fly(.2)
	said()
	game.plane.pitch = -.8
	game.plane.speed = 220
	game.plane.position.y = 420
	fly(.2)
	check("cockpit: Pull up! Pull up!" in said(), "Pull up!")
	# A shallow way into the sea ends there just the same.
	for steep in [-.05, -.1]:
		game.start(4, game.FLYING)
		game.plane.spawn(Vector3(-9000, 120, 14000), 180)
		game.place_jet()
		fly(.1)
		said()
		for i in 60 * 30:
			game.plane.pitch = steep
			game.plane.roll = 0
			fly(DT)
			if game.state != game.FLYING:
				break
		check(game.state == game.CRASH and "cockpit: Pull up! Pull up!" in said(), "Pull up over the water, pitch %.2f" % steep)
	game.start(4, game.FLYING)
	game.plane.position = Vector3(-3000, 55, 5000)
	game.plane.pitch = -.06
	fly(.1)
	check("cockpit: Altitude. Altitude." in said(), "Low over the water")
	game.start(4, game.FLYING)
	game.plane.position = Vector3(-3000, 45, 5000)
	game.plane.pitch = 0
	fly(1)
	check(not said().any(func(s: String) -> bool: return s.begins_with("cockpit")), "Level and low is fine")
	# A landing by the assist, from the start of the approach to the wheels on the ground.
	game.start(6, game.FLYING)
	game.runway.assist = true
	for i in 60 * 50:
		game._physics_process(DT)
		game._process(DT)
		if game.runway.landed:
			break
	fly(6)
	var words := "\n".join(said()) + heard()
	check(game.runway.landed and "cockpit" not in words, "No warnings on a landing: %s" % words)
	calls(words, ["welcome back. Exit when able.", "nice landing. Welcome to the Bay."], "Welcome")


## Without a controller nobody sees the parachute.
func alone_up_there() -> void:
	for mission in [-1, ops.Board.DUEL]:
		if mission < 0:
			game.start(4, game.FLYING)
		else:
			alone(duel())
		fly(.5)
		said()
		game.ejection._leave(game, -game.plane.attitude().z * game.plane.speed)
		fly(6)
		var words := "\n".join(said()) + heard()
		check("you: Ejecting! Ejecting!" in words, "Out: %s" % words)
		check(("chute" in words) == (mission >= 0), "The controller of a dogfight sees it: %s" % words)


func chatter() -> void:
	game.start(6, game.FLYING)
	radio.log.clear()
	radio.clear()
	radio.fields._talk = 0
	radio.fields._cleared = "SFO28R"
	radio._over = -10
	fly(.6)
	check(radio.now and radio.now.who == "chatter" and "/" in radio.now.text, "Airliners near the field")
	radio.clear()
	game.start(3, game.FLYING)
	game.plane.position = Vector3(-9000, 900, -4000)
	radio.fields._talk = 0
	fly(.6)
	check(radio.now == null, "Not out over the sea")
