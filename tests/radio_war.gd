extends "res://tests/campaign_sortie.gd"
## The voices of the campaign: wingmen, the other flights of our side, and AWACS while it
## is up there.
const Missiles := preload("res://flight/gunnery/missiles.gd")

var radio


func tick(seconds: float) -> void:
	for i in roundi(seconds * 60):
		game._physics_process(DT)
		game._process(DT)


func said() -> String:
	var out: Array = radio.log.map(func(c) -> String: return "%s: %s" % [c.who, c.text])
	radio.log.clear()
	return "\n".join(out)


func heard(seconds := 8.0) -> String:
	for i in roundi(seconds * 60):
		radio.clock += DT
		radio._next()
	return said()


func calls(text: String, words: Array, what: String) -> void:
	check(words.any(func(w: String) -> bool: return w in text), "%s: %s" % [what, text])


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	Archive.path = "user://test-radio-%d.war" % Time.get_ticks_usec()
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	ops = game.missions
	ops.folder = "user://test-radio-%d" % Time.get_ticks_usec()
	campaign = ops.campaign
	sortie = campaign.sortie
	radio = game.radio
	await opening()
	take_off()
	orders()
	wingmen()
	others()
	controller()
	Archive.discard()
	radio.clear()
	await create_timer(.15).timeout # The mixer lets go of the last call.
	print("RADIO WAR: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func take_off() -> void:
	var flight := ordered(Task.STRIKE, "south")
	campaign.screen.fly.emit(flight.id, 0)
	check(radio.callsign == flight.title and flight.title.get_slice(" ", 0) in Roster.CALLSIGNS[0], "The flight has its call sign: %s" % radio.callsign)
	tick(1)
	var words := said() + heard(12)
	check("bay: %s," % flight.title in words and "Alameda Tower, wind" in words and "cleared for take-off." in words, "Cleared at NAS Alameda: %s" % words)
	hold(KEY_W, true)
	for i in 60 * 40:
		if i == 60 * 5:
			hold(KEY_DOWN, true)
		if game.plane.position.y > 40:
			hold(KEY_DOWN, false)
			climb_out()
		game._physics_process(DT)
		game._process(DT)
	hold(KEY_W, false)
	words = said() + heard()
	calls(words, ["two: Two, airborne.", "two: Two is airborne."], "The first wingman is up")
	check(not game.runway.rolling, "So is the player")


func orders() -> void:
	key(KEY_PERIOD)
	calls(heard(), ["Two, back in formation.", "Two, closing up.", "covering you", "got your back"], "The answer to an order")
	sortie.traffic.cover = true
	sortie.traffic.orders = null
	key(KEY_PERIOD)
	var words := heard()
	calls(words, ["you: Stay in formation.", "you: Close up. Stay with me."], "The order itself")
	calls(words, ["Two, back in formation.", "Two, closing up."], "One answers")
	calls(words, ["Three, back in formation.", "Three, closing up."], "and the next")
	key(KEY_PERIOD)
	calls(heard(), ["Two, covering you.", "Two, I've got your back."], "Cover")
	# Only who drops something says so.
	var three: Airman = sortie.traffic.mates[1]
	var bomb := Missiles.Shot.new()
	bomb.start = game.cannon.rounds.elapsed
	bomb.shooter = three
	sortie.barrage.shots.append(bomb)
	radio.war.order("bomb")
	words = heard()
	calls(words, ["Three, weapon away!", "Three, rifle!"], "The third jet drops")
	check("two: " not in words, "The second does not: %s" % words)
	sortie.barrage.shots.erase(bomb)
	bomb.model.free()


func wingmen() -> void:
	var crew := patrol()
	if crew.is_empty():
		return
	tick(.1)
	said()
	var two: Airman = sortie.traffic.mates[0]
	var foe: Airman = crew[0]
	var shot = sortie.crossfire.fire(two, false, foe.view)
	check(shot.shooter == two, "The missile knows who fired it")
	tick(.05)
	check("two: Two, Fox three!" in said() + heard(3), "Fox three")
	sortie.crossfire.reset()
	var back = sortie.crossfire.fire(foe, true, two.view)
	tick(.05)
	calls(said() + heard(3), ["two: Two is defending!", "two: Two, missile on me!"], "A missile at the wingman")
	back.resolved = true
	sortie.crossfire.reset()
	sortie.traffic.down(foe, game.cannon.rounds.elapsed, two, "a test")
	tick(.05)
	calls(said() + heard(4), ["two: Two, splash one!", "two: Two, I got him! Splash one!"], "A kill of the wingman")
	# The player's own.
	two.frame.origin = game.plane.position + Vector3(120, 0, 0)
	destroy(crew[1])
	tick(.05)
	var words := said() + heard(6)
	check("you: Splash one!" in words, "The player's first: %s" % words)
	calls(words, ["Good kill, lead!", "Nice shot, lead!", "Great shot, lead!"], "with a compliment")
	# A missile at the player: the wingman sees it.
	var pose: Transform3D = game.jet.transform
	two.frame.origin = pose * Vector3(80, 0, 60)
	var from: Vector3 = pose * Vector3(-1500, 0, 0)
	var threat = sortie.threats.loose(from, (pose.origin - from).normalized() * 600, false, 1.0, sortie.arena, null)
	threat.shooter = foe
	tick(.1)
	calls(said() + heard(2), ["two: Lead, break left! Break left!", "two: Break left, lead!"], "The wingman warns")
	sortie.threats.reset()
	sortie.traffic.down(two, game.cannon.rounds.elapsed, null, "a test")
	tick(.05)
	calls(said() + heard(4), ["two: Two is going down! Ejecting!", "two: Two, I'm out! Ejecting!"], "The wingman is lost")
	check(radio.war.mate() != "two", "And silent from now on")


func others() -> void:
	var own: Pieces.Squadron = war.squadrons[0]
	var flight := Pieces.Flight.new()
	war.enlist(flight, "Jackal 3", Theatre.BLUE)
	flight.squadron = own.id
	flight.type = "Falcon"
	flight.task = Task.CAP
	flight.jets = 1
	flight.package = sortie.mine.package
	flight.route = sortie.mine.route.duplicate(true)
	war.flights.append(flight)
	var jet: Airman = sortie.traffic._create(flight, 0, game.jet.transform.translated(Vector3(900, 100, 0)), game.cannon.rounds.elapsed)
	radio._said.clear()
	radio.war._fired(sortie.crossfire.fire(jet, true, jet.view))
	calls(heard(4), ["jack: Jackal 3, Fox two!", "jill: Jackal 3, Fox two!"], "Another flight gives its name")
	sortie.crossfire.reset()
	# Bombs of the other side do not take the place of ours.
	radio._said.clear()
	var foe: Airman = sortie.traffic.jets.filter(func(j) -> bool: return is_instance_valid(j) and j.side == Theatre.RED and j.number == 0)[0]
	for shooter in [foe, jet]:
		var bomb := Missiles.Shot.new()
		bomb.start = 1000
		bomb.shooter = shooter
		sortie.barrage.shots.append(bomb)
	radio.war.listen(game, 999, 1001, 0)
	calls(heard(4), ["Jackal 3, weapons away!", "Jackal 3, bombs away!"], "Our bombs")
	for i in 2:
		sortie.barrage.shots.pop_back().model.free()
	radio._said.clear()
	jet.frame.origin += Vector3(0, 0, 12000)
	radio.war._say(jet, "fox2", radio.CALL, 3.0)
	check(heard(3).is_empty(), "Too far away to be heard")


func controller() -> void:
	for other in war.flights:
		if other.task == Task.AWACS and other.side == Theatre.BLUE:
			other.status = Skies.LANDED if "LANDED" in Skies else 9
	radio.war._look(game)
	check(not radio.war.awacs, "No AWACS on station")
	radio.war._known.clear()
	radio._over = -100
	radio.clear()
	radio.war._look(game)
	check(radio.queue.is_empty(), "Nobody calls out the enemy")
	var eye := Pieces.Flight.new()
	war.enlist(eye, "Magic 1", Theatre.BLUE)
	eye.task = Task.AWACS
	eye.status = Skies.OUT
	eye.on = war.clock - 10
	war.flights.append(eye)
	var red := Pieces.Flight.new()
	war.enlist(red, "Neva 2", Theatre.RED)
	red.jets = 3
	red.status = Skies.OUT
	red.seen = war.clock
	red.height = 900
	var here: Vector3 = sortie.arena.position
	red.at = Vector2(here.x + 18520, here.z)
	red.route = [Staff.point("Take-off", red.at, 900, war.clock - 60), Staff.point("Station", Vector2(here.x, here.z), 900, war.clock + 90, 1800)]
	war.flights = war.flights.filter(func(f) -> bool: return f.side == Theatre.BLUE)
	war.flights.append(red)
	radio.war._look(game)
	check("magic: Magic is on station." in heard(4), "AWACS arrives")
	radio._over = -100
	radio.war._look(game)
	var words := heard(8)
	check("%s, Magic, three bandits, bearing 090, 10 miles," % radio.callsign in words, "Three to the east: %s" % words)
	calls(words, ["hot.", "coming at you."], "They come")
	radio.war._look(game)
	check(radio.queue.is_empty(), "Once is enough for now")
	# Our troops take an airfield.
	var ksfo := Theatre.airfield("KSFO")
	war.places[ksfo].side = Theatre.BLUE if war.places[ksfo].side == Theatre.RED else Theatre.RED
	radio.war._look(game)
	calls(heard(5), ["airfield"], "News of the front")
	# A radar has the player.
	sortie.arena.alive = true
	radio._said.clear()
	radio.fight._warning = 0
	var shot := Missiles.Shot.new()
	radio.fight._launch(game, shot, 1.0)
	shot.model.free()
	calls(heard(3), ["SAM launch!"], "A missile from the ground")
