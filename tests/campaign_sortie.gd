extends "res://tests/controls.gd"
## A sortie of the campaign from the board to the report: the flight on its runway, the
## armies around it, batteries and fighters, and what of it all reaches the war.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Staff := preload("res://flight/campaign/staff.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Archive := preload("res://flight/campaign/archive.gd")
const Field := preload("res://flight/gunnery/range.gd")
const Stand := preload("res://flight/campaign/sortie/stand.gd")
const Airman := preload("res://flight/campaign/sortie/airman.gd")
const Task := Roster.Task
const DT := 1.0 / 60

var ops
var campaign
var sortie
var war: War


func fly(seconds: float) -> void:
	for i in roundi(seconds * 60):
		game._physics_process(DT)


func hold(code: Key, down: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()


## Straight and level from here, as if the pilot had come this way.
func put(at: Vector3, degrees := 0.0) -> void:
	game.runway.reset()
	game.plane.spawn(at, degrees)
	game.place_jet()
	fly(DT)


## In a wide circle around a point, whatever is shot at the jet. True as soon as done() is.
func circle(at: Vector2, radius: float, high: float, seconds: float, done := func() -> bool: return false) -> bool:
	for i in roundi(seconds * 60):
		var angle := i * DT * 200 / radius
		var spot := at + Vector2(cos(angle), sin(angle)) * radius
		game.plane.position = Vector3(spot.x, maxf(0, game.bay.height_at(spot.x, spot.y)) + high, spot.y)
		game.plane.yaw = -angle + PI
		game.plane.pitch = 0
		game.plane.roll = 0
		game.plane.speed = 200
		sortie.hull.health = 100
		game._physics_process(DT)
		if done.call():
			return true
	return false


func destroy(target) -> void:
	for i in target.armor:
		game.cannon.training.strike(game.cannon.training.targets.find(target), game.cannon.rounds.elapsed)


## A flight of the player's own squadron with the player in it, at its take-off.
func ordered(task: int, target: String, jets := 4) -> Pieces.Flight:
	var own: Pieces.Squadron = war.squadrons[0]
	var made = Staff.order(war, {"task": task, "what": "area" if task == Task.CAP else "work",
		"at": Theatre.place(target).at, "target": Theatre.index(target), "squadron": own.id,
		"jets": jets, "leave": war.clock + 600, "helpers": []})
	check(made is Pieces.Package, "The order is accepted: %s" % made)
	var flight := war.flight(made.flights[0])
	flight.seat = 0
	for i in 200:
		if war.run(15):
			break
	return flight


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	Archive.path = "user://test-campaign-%d.war" % Time.get_ticks_usec()
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	ops = game.missions
	ops.folder = "user://test-campaign-%d" % Time.get_ticks_usec()
	campaign = ops.campaign
	sortie = campaign.sortie
	await opening()
	await departure()
	await chart()
	armies()
	batteries()
	fighters()
	await replay()
	news()
	landing()
	parachute()
	again()
	Archive.discard()
	Node.print_orphan_nodes()
	print("CAMPAIGN SORTIE: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func opening() -> void:
	key(KEY_F3)
	ops.board._id = ops.Board.WAR
	key(KEY_ENTER)
	await process_frame
	check(campaign.screen.visible and campaign.screen.page == "start" and ops.modal, "The board leads to the campaign")
	check(screen.disable_3d, "Nothing is drawn behind the page")
	campaign.screen.begin.emit(1, "Falcon")
	war = campaign.war
	check(war != null and campaign.screen.page == "campaign" and Archive.exists(), "A new war is saved at once")
	check(war.squadrons[0].own and war.squadrons[0].type == "Falcon", "The own squadron flies what the player chose")


## Away from the runway and level at 500 m.
func climb_out() -> void:
	game.plane.pitch = lerpf(game.plane.pitch, .12 if game.plane.position.y < 500 else 0.0, .05)
	game.plane.roll = 0
	game.plane.speed = minf(game.plane.speed, 230)


func departure() -> void:
	var flight := ordered(Task.STRIKE, "south")
	var began := Time.get_ticks_msec()
	campaign.screen.fly.emit(flight.id, 0)
	print("start of the sortie: %d ms" % (Time.get_ticks_msec() - began))
	print("flight status %d live %s seat %d jets %d mates %d; war %s same %s" % [flight.status, flight.live, flight.seat, flight.jets, sortie.traffic.mates.size(), campaign.war == war, sortie.mine == flight])
	check(ops.id == ops.Board.WAR and game.state == game.FLYING and not ops.modal and not screen.disable_3d, "In the cockpit")
	check(game.effects.trim.airframe == "Falcon", "In the aircraft of the flight")
	check(game.runway.rolling and game.runway.code == "KNGZ", "On the runway of NAS Alameda: %s" % game.runway.code)
	check(flight.status == Skies.OUT and flight.live and flight.seat == 0, "The flight has left the tables")
	check(sortie.traffic.mates.size() == flight.jets - 1, "With wingmen: %d" % sortie.traffic.mates.size())
	for jet in sortie.traffic.mates:
		check(jet.duty == Airman.Duty.ROLL and jet.frame.origin.distance_to(game.plane.position) < 200, "Beside the player")
		check(game.runway.strip_index(jet.frame.origin) >= 0, "On the pavement")
	var loaded := {}
	for row in flight.stores:
		loaded[row[0]] = row[1]
	print("stores ", flight.stores, " stock ", game.cannon.stock, " ", game.cannon.profile(game.cannon.Weapon.MAVERICK).label)
	check(game.cannon.stock[game.cannon.Weapon.MAVERICK] > 0, "Bombs for the strike")
	game.cannon.combat._stores(game.cannon, sortie)
	check(game.cannon.combat.rows.slice(1, 4).map(func(row): return row[0]) == flight.stores.map(func(row): return row[0].to_upper()),
		"The HUD names what the briefing names: %s" % [game.cannon.combat.rows])
	await process_frame
	game._process(DT)
	print("targets ", game.cannon.training.targets.size(), " units ", sortie.ground.units.size(), " sites ", sortie.ground.sites.keys())
	check(sortie.ground.sites.has(Theatre.index("kngz")), "The base stands around the runway")
	for stand in sortie.ground.sites[Theatre.index("kngz")]:
		check(stand.friend, "Ours")
	# Full power: the wingmen follow off the runway and into formation.
	hold(KEY_W, true)
	for i in 60 * 45:
		if i == 60 * 5:
			hold(KEY_DOWN, true)
		if game.plane.position.y > 40:
			hold(KEY_DOWN, false)
			climb_out()
		game._physics_process(DT)
	hold(KEY_W, false)
	check(not game.runway.rolling and game.state == game.FLYING and game.plane.position.y > 200, "In the air: %s" % game.plane.position)
	for jet in sortie.traffic.mates:
		var far: float = jet.frame.origin.distance_to(game.plane.position)
		check(jet.here() and jet.lifted < INF and far < 700, "The wingmen follow: %d m, %d m high" % [far, jet.frame.origin.y])
	fly(10)
	for jet in sortie.traffic.mates:
		var far: float = jet.frame.origin.distance_to(game.plane.position)
		check(far < 180, "Into formation: %d m" % far)


## What stands there is a target, and what is hit is missing in the war.
## The map of the war in the air: the flight waits, and goes on where it was.
func chart() -> void:
	var page = campaign.screen.aloft
	var seconds: float = game.cannon.rounds.elapsed
	var at: Vector3 = game.plane.position
	key(KEY_M)
	await process_frame
	check(campaign.screen.visible and campaign.screen.page == "flight" and not game.chart.visible, "M opens the map of the campaign")
	check(ops.modal and screen.disable_3d, "Nothing is drawn behind it")
	fly(1)
	check(game.cannon.rounds.elapsed == seconds and game.plane.position == at, "The flight waits")
	check(page.map.leg == sortie.guide.leg and page.map.ship == Vector2(at.x, at.z), "It shows where the jet is and where it goes")
	var ahead: Vector3 = -game.jet.global_basis.z
	check(absf(angle_difference(page.map.course, Vector2(ahead.x, ahead.z).angle())) < .01, "And its heading")
	var goal: int = sortie.mine.route.find_custom(func(p): return p.name == "Target")
	page.pick(goal)
	key(KEY_M)
	check(not campaign.screen.visible and not ops.modal and not screen.disable_3d and game.state == game.FLYING, "The stick closes it")
	fly(.1)
	check(sortie.guide.leg == goal and "TARGET" in sortie.guide.text, "Off to the point that was chosen: %s" % sortie.guide.text)
	check(sortie.guide.text.begins_with("%d/%d " % [goal + 1, sortie.mine.route.size()]), "With the number that it has on the map: %s" % sortie.guide.text)
	sortie.guide.over = true # Been there before, and now from far away once more.
	fly(1)
	check(sortie.guide.leg == goal, "It stays chosen")
	sortie.guide.steer(1)
	sortie.guide.over = false
	# A patrol station that is chosen keeps the time that is left there.
	var here := Vector2(at.x, at.z)
	var mine: Pieces.Flight = sortie.mine
	var before := [mine.route.duplicate(true), mine.on, mine.stay]
	mine.route[goal].name = "Station"
	mine.route[goal].at = here + Vector2(1500, 0)
	mine.on = sortie.traffic.clock() - 100
	mine.stay = 1000.0
	sortie.guide.steer(goal)
	fly(.1)
	mine.route[goal].at = here + Vector2(8000, 0)
	fly(.1)
	check(sortie.guide.leg == goal, "On station until its time is up")
	mine.stay = 50
	fly(.1)
	check(sortie.guide.leg == goal + 1, "And then home")
	sortie.guide.steer(goal)
	fly(.1)
	check(sortie.guide.leg == goal, "Unless the pilot goes back")
	mine.route.assign(before[0])
	mine.on = before[1]
	mine.stay = before[2]
	sortie.guide.steer(1)
	sortie.guide.over = false
	key(KEY_ENTER)
	key(KEY_M)
	check(game.state == game.PAUSED and campaign.screen.visible, "Also in pause")
	campaign.screen._input(_press(KEY_ESCAPE))
	check(game.state == game.PAUSED and not campaign.screen.visible, "Which stays")
	key(KEY_ESCAPE)
	check(game.state == game.FLYING and ops.id == ops.Board.WAR, "Flying again")


func _press(code: Key) -> InputEventKey:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	return event


func armies() -> void:
	var south := Theatre.index("south")
	var at: Vector2 = Theatre.PLACES[south].at
	circle(at, 2500, 900, 16)
	game._process(DT)
	var stands: Array = sortie.ground.sites[south]
	check(stands.size() == war.places[south].works.size(), "The depot stands as the war has it")
	var tank: Stand = stands.filter(func(s): return s.model == "FuelTank" and s.destroyed == INF)[0]
	var before: float = tank.work.health
	check(before > 0 and not tank.friend and tank.kind == Field.STRUCTURE, "A tank full of fuel")
	destroy(tank)
	fly(.1)
	check(tank.work.health == 0 and sortie.progress() == 1, "Blown up in the war as well")
	var unit: Pieces.Unit
	for id in sortie.ground.units:
		var other := war.unit(id)
		if other and other.side == Theatre.RED and other is Pieces.Battalion and other.vehicles.size() > 3 and sortie.ground.units[id].size() == other.vehicles.size():
			unit = other
			break
	check(unit != null, "Troops of the invasion near the front")
	if unit:
		var count := unit.vehicles.size()
		destroy(sortie.ground.units[unit.id][0])
		fly(.1)
		check(unit.vehicles.size() == count - 1 and sortie.progress() == 2, "One vehicle less: %d of %d" % [unit.vehicles.size(), count])
		war.kill(unit)
		circle(at, 2500, 900, 16)
		var left: int = sortie.ground.units[unit.id].filter(func(s): return s.destroyed == INF).size()
		check(left == unit.vehicles.size() and sortie.progress() == 2, "What the war destroys burns here too, for somebody else: %d and %d" % [left, unit.vehicles.size()])
	# Things that stand on the ground, not in it and not above it.
	for id in sortie.ground.units:
		for stand in sortie.ground.units[id]:
			var p: Vector3 = stand.rest.origin
			check(absf(p.y - maxf(0, game.bay.height_at(p.x, p.z))) < 2.5, "%s on the ground: %.1f over %.1f" % [stand.model, p.y, game.bay.height_at(p.x, p.z)])
	print("targets ", game.cannon.training.targets.size(), " units ", sortie.ground.units.size())


## A battery sees who flies high, and nobody below its floor.
func batteries() -> void:
	var battery: Pieces.Battery
	for other in war.batteries:
		if other.side == Theatre.RED and other.kind in ["Medium", "Long"] and war.reach(other) > 4000:
			battery = other
			break
	check(battery != null, "A battery in service")
	for list in [war.batteries, war.battalions]:
		for other in list.duplicate():
			if other != battery and other.side == Theatre.RED:
				list.erase(other)
	war.orders = false
	for flight in war.flights:
		if flight != sortie.mine:
			flight.status = Skies.LANDED
			flight.live = false
	for jet in sortie.traffic.jets:
		if jet.here() and jet.side == Theatre.RED:
			sortie.traffic.leave(jet, game.cannon.rounds.elapsed)
	sortie.traffic.crews.clear()
	var reach: float = war.reach(battery)
	var seen := {}
	for high in [900.0, 60.0]:
		sortie.threats.reset()
		sortie.defences.posts.clear()
		battery.rounds = 4
		var launched := INF
		var locked := false
		var began: float = game.cannon.rounds.elapsed
		if circle(battery.spot, reach * .55, high, 14, func() -> bool: return sortie.warning() == sortie.LOCK):
			locked = true
			if circle(battery.spot, reach * .55, high, 14, func() -> bool: return sortie.warning() == sortie.LAUNCH):
				launched = game.cannon.rounds.elapsed - began
		seen[high] = [locked, launched]
	check(seen[900.0][0] and seen[900.0][1] < 13, "%s sees a high jet and shoots: %s" % [battery.title, seen])
	check(seen[60.0][1] == INF, "Low flight stays below the radar: %s" % seen)
	check(sortie.hull.health > 0, "Alive")
	# Without its radar it is blind.
	for i in battery.vehicles.count(Roster.DEFENCES[battery.kind].radar):
		war.kill(battery, Roster.DEFENCES[battery.kind].radar)
	check(war.reach(battery) == 0, "Without a radar no reach")
	print(battery.title, " ", battery.kind, " ", seen)


## A flight of the enemy leaves the tables near the player, fights and is gone for good.
## Two fighters of the other side on patrol near the player: the ones that fly here now.
func patrol() -> Array:
	sortie.threats.reset()
	check(game.state == game.FLYING, "Still flying")
	circle(Vector2(13000, 12000), 1500, 800, .1)
	var red: Pieces.Squadron
	for squadron in war.squadrons:
		if squadron.side == Theatre.RED and squadron.base >= 0 and squadron.type in ["Flanker", "Fulcrum"]:
			red = squadron
	var package := Pieces.Package.new()
	war.enlist(package, "Test patrol", Theatre.RED)
	package.what = "work"
	package.target = Theatre.index("mission")
	package.at = Vector2(13000, 17000)
	var flight := Pieces.Flight.new()
	war.enlist(flight, "Molot 1", Theatre.RED)
	flight.package = package.id
	flight.squadron = red.id
	flight.type = red.type
	flight.task = Task.CAP
	flight.jets = 2
	flight.leave = war.clock
	flight.on = war.clock + 60
	flight.stay = 1800
	flight.home = war.clock + 2400
	flight.route = [Staff.point("Take-off", Vector2(13000, 17500), 700, war.clock - 60), Staff.point("Station", Vector2(13000, 17000), 700, war.clock + 60, 1800),
		Staff.point("Landing", Theatre.PLACES[red.base].at, 0, war.clock + 2400)]
	package.flights = [flight.id]
	war.packages.append(package)
	war.flights.append(flight)
	Skies.depart(war, flight)
	circle(Vector2(13000, 12000), 1500, 800, 1.5)
	var crew: Array = sortie.traffic.crews.get(flight.id, [])
	check(flight.live and crew.size() == 2, "They fly here now")
	return crew


func fighters() -> void:
	var crew := patrol()
	if crew.is_empty():
		return
	var flight := war.flight(crew[0].flight)
	var red := war.squadron(flight.squadron)
	var lost := red.lost
	var turned := false
	var chased := false
	turned = circle(Vector2(13000, 12000), 1500, 800, 25, func() -> bool: return crew.any(func(j): return j.foe != null))
	chased = circle(Vector2(13000, 12000), 1500, 800, 15, func() -> bool: return sortie.traffic.mates.any(func(j): return j.foe != null and j.prey in crew))
	check(turned, "They attack")
	# The displays of the cockpit tell the ones that hunt the jet from everything else over the war.
	var after := circle(Vector2(13000, 12000), 1500, 800, 20, func() -> bool: return not sortie.bandits.is_empty())
	key(KEY_I)
	game._process(DT)
	var picture = game.panel.dashboard.picture
	var ground: Array = picture.contacts.filter(func(c): return c.kind == picture.SURFACE)
	check(after and game.panel.visible and not ground.is_empty(), "Hunted over the front, in the cockpit: %d on the ground" % ground.size())
	check(ground.all(func(c): return not c.hunting), "Nobody on the ground hunts the jet")
	key(KEY_I)
	game._process(DT)
	check(chased, "The wingmen take them on")
	var kills: int = sortie.kills.size()
	var target = crew.filter(func(j): return j.here())
	if target:
		destroy(target[0])
		fly(.1)
		check(sortie.kills.size() == kills + 1 and red.lost > lost and flight.jets < 2, "A kill for the player: %s" % [sortie.kills])
	print("ours ", sortie.traffic.mates.map(func(j): return [j.here(), j.missiles]), " theirs ", crew.map(func(j): return [j.here(), j.missiles, j.hits.size()]))
	circle(Vector2(13000, 12000), 1500, 800, 3)


func replay() -> void:
	var now: float = game.cannon.rounds.elapsed
	var jet: Airman = sortie.traffic.jets.back()
	var here: Vector3 = jet.pose(now).origin
	var there: Vector3 = jet.pose(now - 8).origin
	game._process(DT)
	key(KEY_L)
	check(game.cinema.replay, "The replay starts")
	for i in 5:
		game._process(DT)
		await process_frame
	check(here != there, "Everybody flies again where they have been")
	key(KEY_L)
	check(not game.cinema.replay, "And back")


## What happens nearby is passed on, also when the diary of a long war is full.
func news() -> void:
	var before: Array[Dictionary] = war.diary.duplicate()
	var here := Vector2(sortie.arena.position.x, sortie.arena.position.z)
	for i in war.NEWS:
		war.tell("Old news", -1)
	sortie._listen()
	check(war.diary.size() == war.NEWS, "A full diary")
	for text in ["A bridge is down", "The bridge is open again"]:
		sortie.guide._calls.clear()
		war.tell("Far away", -1, here + Vector2(20000, 0))
		war.tell(text, -1, here + Vector2(500, 0))
		sortie._listen()
		check(sortie.guide._calls.size() == 1 and text in str(sortie.guide._calls[0]), "News from nearby: %s" % [sortie.guide._calls])
	sortie.guide._calls.clear()
	sortie._listen()
	check(sortie.guide._calls.is_empty(), "Once")
	war.diary = before


## Home again: the jet stands, and the war has its result.
func landing() -> void:
	var clock: float = war.clock
	game.runway.start(game.plane, false, 0) # Oakland.
	game.runway.landed = true
	game.plane.speed = 0
	game.plane.throttle = 0
	var sorties: int = war.pilot.sorties
	for i in 60 * 8:
		game.plane.speed = 0
		game.plane.throttle = 0
		game._physics_process(DT)
	check(campaign.screen.visible and campaign.screen.page == "debrief", "The report")
	check(war.pilot.sorties == sorties + 1 and war.pilot.landings == 1 and war.pilot.air >= 1 and war.pilot.ground >= 2, "In the logbook: %s" % war.pilot)
	var report: Dictionary = campaign.screen.debriefing.report
	check(report.outcome == "Landed at Oakland International", "Where: %s" % report.outcome)
	print(report)
	var mine: Pieces.Flight = sortie.mine
	check(not mine.live and mine.status == Skies.LANDED and war.clock >= clock, "The flight is in the tables again")
	check(war.flights.all(func(f): return not f.live), "So are all the others")
	var saved := Archive.fetch()
	check(saved != null and saved.pilot.sorties == war.pilot.sorties, "Saved")
	check(game.runway.rolling, "The world stands still behind the page")


## A key that would throw the sortie away does nothing the first time but ask.
func slip() -> void:
	var clock: float = war.clock
	var seconds: float = game.cannon.rounds.elapsed
	for row in [[KEY_R, "Press R again to start this sortie over"], [KEY_3, "Press 3 again to leave this sortie"],
			[KEY_0, "Press 0 again to leave this sortie"], [KEY_O, "Press O again to leave this sortie"], [KEY_R, "Press R again to start this sortie over"]]:
		key(row[0])
		check(ops.id == ops.Board.WAR and war.clock == clock and game.cannon.rounds.elapsed == seconds and game.cinema.hint == row[1],
			"Still flying after %s: %s" % [OS.get_keycode_string(row[0]), game.cinema.hint])
	campaign._asked_at -= 3000 # Long ago: it asks again.
	key(KEY_R)
	check(game.cannon.rounds.elapsed == seconds, "A question that has gone counts for nothing")
	campaign._asked_at -= 3000
	var event := _press(KEY_6)
	event.shift_pressed = true
	game._unhandled_input(event)
	check(ops.id == ops.Board.WAR and game.cannon.rounds.elapsed == seconds and game.cinema.hint == "Press 6 again to leave this sortie", "The cold start asks too: %s" % game.cinema.hint)
	campaign._asked_at -= 3000
	# With another key for it the question names that one, once and not twice translated.
	var settings = game.settings
	var keys: Array = settings.keys.duplicate()
	settings.assign(settings.ACTIONS.keys().find(KEY_R), KEY_K)
	key(KEY_K)
	check(settings.hints(game.cinema.hint) == "Press K again to start this sortie over", "The key as it is bound: %s" % settings.hints(game.cinema.hint))
	settings.keys = keys
	campaign._asked_at -= 3000
	# In the cockpit the HUD is away, but not the question.
	key(KEY_I)
	game._process(DT)
	campaign.notice._process(DT)
	check(not game.hud.visible and game.panel.visible, "In the cockpit")
	key(KEY_R)
	campaign.notice._process(DT)
	check(campaign.notice.visible and "Press R again" in campaign.notice.text, "The question can be read there: %s" % campaign.notice.text)
	key(KEY_H)
	campaign.notice._process(DT)
	check(campaign.notice.visible, "Also without instruments")
	campaign._asked_at -= 3000
	game.cinema.notice("Pictures of a place")
	campaign.notice._process(DT)
	check(not campaign.notice.visible, "But nothing else then")
	key(KEY_H)
	campaign.notice._process(DT)
	check(campaign.notice.visible, "The radio is heard in the cockpit as well")
	key(KEY_I)
	game._process(DT)
	campaign.notice._process(DT)
	check(game.hud.visible and not campaign.notice.visible, "Outside the HUD says it, once")


## While the jet falls and the pilot hangs on the parachute the sortie is not over yet.
func fall(what: String) -> void:
	check(game.state == game.CRASH and not ops.finished, "%s: down" % what)
	var seconds: float = game.cannon.rounds.elapsed
	for code in [KEY_SPACE, KEY_SPACE, KEY_ESCAPE, KEY_ENTER, KEY_ENTER, KEY_R, KEY_3]:
		key(code)
		check(ops.id == ops.Board.WAR and game.state == game.CRASH and game.cannon.rounds.elapsed == seconds, "%s: %s takes nothing away" % [what, OS.get_keycode_string(code)])
	campaign._asked_at -= 3000
	key(KEY_M)
	check(campaign.screen.visible and campaign.screen.page == "flight" and not game.chart.visible, "%s: the map of the war" % what)
	key(KEY_M)
	check(game.state == game.CRASH and not ops.modal, "%s: and back" % what)


func parachute() -> void:
	campaign.screen.open(war)
	var flight := ordered(Task.CAP, "treasure", 2)
	campaign.screen.fly.emit(flight.id, 0)
	put(Vector3(8000, 1500, 0), 0)
	fly(1)
	hold(KEY_BACKSPACE, true)
	for i in 400:
		game._physics_process(DT)
		if game.ejection.active:
			break
	hold(KEY_BACKSPACE, false)
	fly(1.5)
	fall("Ejected")
	var lost: int = war.pilot.lost
	key(KEY_F3)
	ops._briefed(ops.Board.WAR)
	check(campaign.screen.debriefing.report.outcome == "Ejected safely" and war.pilot.lost == lost + 1, "Nobody brings that jet home: %s" % campaign.screen.debriefing.report.outcome)
	campaign.screen.leave.emit()


## Another sortie that ends in the water, and the same one once more.
func again() -> void:
	campaign.screen.open(war)
	var flight := ordered(Task.CAP, "treasure", 2)
	campaign.screen.fly.emit(flight.id, 0)
	check(ops.id == ops.Board.WAR and not ops.finished, "Off again")
	var clock: float = war.clock
	fly(20)
	slip()
	key(KEY_R)
	key(KEY_R)
	war = campaign.war
	check(war.clock == clock and sortie.mine.id == flight.id and sortie.mine.live and game.runway.rolling and not ops.finished, "Another try starts from the same moment")
	var jets: int = war.squadron(sortie.mine.squadron).lost
	var lost: int = war.pilot.lost
	put(Vector3(8000, 30, 0), 0)
	game.plane.pitch = -.5
	fly(2)
	fall("In the water")
	for i in 100:
		game._process(DT)
	check(campaign.screen.visible and campaign.screen.page == "debrief" and campaign.screen.debriefing.report.outcome == "Aircraft lost", "The report of a loss")
	check(war.squadron(sortie.mine.squadron).lost == jets + 1 and war.pilot.lost == lost + 1, "One jet less")
	campaign.screen.leave.emit()
	check(ops.id == -1 and game.state != game.CRASH and not ops.modal and not screen.disable_3d, "Back in the game")
	check(game.cannon.training.targets.size() < 40, "Without the armies")
