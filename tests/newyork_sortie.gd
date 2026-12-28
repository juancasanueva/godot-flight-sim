extends "res://tests/campaign_sortie.gd"
## The campaign in New York: from the board to the runway of Newark, over the towers of
## Manhattan, the armies in Brooklyn, and down again at Teterboro.
const Grounds := preload("res://flight/campaign/grounds.gd")


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	Archive.path = "user://test-newyork-%d.war" % Time.get_ticks_usec()
	game = load("res://flight/destinations/new_york.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	ops = game.missions
	ops.folder = "user://test-newyork-%d" % Time.get_ticks_usec()
	campaign = ops.campaign
	check(campaign != null, "New York has a war")
	if campaign == null:
		quit(1)
		return
	sortie = campaign.sortie
	board()
	await opening()
	check(war.base_title(war.squadrons[0].base) == "Newark Liberty", "The own squadron lies at Newark")
	routes()
	await take_off()
	towers()
	passage()
	brooklyn()
	edge()
	touch_down()
	teterboro()
	Archive.discard()
	Node.print_orphan_nodes()
	print("NEW YORK SORTIE: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func board() -> void:
	check(Theatre.plan.city == "york", "The board of the war is New York")
	check(ops.board.choices == [ops.Board.DUEL, ops.Board.WAR], "The Dogfight and the campaign: %s" % [ops.board.choices])
	key(KEY_F3)
	check(ops.modal and "New York" in Theatre.plan.title and "No war yet" in ops.board.standing, "Nothing has begun: %s" % ops.board.standing)
	key(KEY_ESCAPE)
	if ops.modal:
		ops._leave()


## Whoever flies low goes over the roofs, not through them.
func routes() -> void:
	var low := 0
	var over := 0
	var other := War.new() # So that nobody has flown yet in the one that follows.
	other.begin(1, "Falcon", 3)
	for i in 4:
		other.advance(1200)
		for flight in other.flights:
			var route := flight.route
			if route.size() < 4:
				continue
			low += int(route[1].height < 500)
			var from: float = lerpf(route[0].time + route[0].stay, route[1].time, .4)
			var to: float = lerpf(route[-2].time + route[-2].stay, route[-1].time, .55)
			for k in 60:
				var at := Skies.where(flight, lerpf(from, to, k / 59.0))
				over += int(Grounds.roof(Vector2(at.x, at.z), Vector2(at.x, at.z)) > 250)
				check(not game._contact(at), "%s over %s, %d m high" % [flight.title, Theatre.name_near(Vector2(at.x, at.z)), at.y])
	print("low flights ", low, "   moments over the towers ", over)
	check(low > 0 and over > 0, "Some fly low and some over Manhattan: %d and %d" % [low, over])


func take_off() -> void:
	var flight := ordered(Task.STRIKE, "hook")
	campaign.screen.fly.emit(flight.id, 0)
	check(ops.id == ops.Board.WAR and game.state == game.FLYING and not ops.modal, "In the cockpit")
	check(game.runway.rolling and game.runway.code == "KEWR", "On the runway of Newark: %s" % game.runway.code)
	check(sortie.traffic.mates.size() == flight.jets - 1, "With wingmen: %d" % sortie.traffic.mates.size())
	for jet in sortie.traffic.mates:
		check(game.runway.strip_index(jet.frame.origin) >= 0, "On the pavement")
	await process_frame
	game._process(DT)
	check(sortie.ground.sites.has(Theatre.index("kewr")), "The base stands around the runway")
	hold(KEY_W, true)
	for i in 60 * 45:
		if i == 60 * 5:
			hold(KEY_DOWN, true)
		if game.plane.position.y > 40:
			hold(KEY_DOWN, false)
			climb_out()
		game._physics_process(DT)
	hold(KEY_W, false)
	fly(10)
	check(game.state == game.FLYING and game.plane.position.y > 200, "In the air: %s" % game.plane.position)
	for jet in sortie.traffic.mates:
		check(jet.here() and jet.frame.origin.distance_to(game.plane.position) < 700, "The wingmen follow: %d m" % jet.frame.origin.distance_to(game.plane.position))


## A flight that is on its way right now, with this route.
func sent(side: int, type: String, task: int, jets: int, route: Array[Dictionary], stay := 0.0) -> Pieces.Flight:
	var squadron: Pieces.Squadron
	for other in war.squadrons:
		if other.side == side and other.base >= 0 and other.type == type:
			squadron = other
	var package := Pieces.Package.new()
	war.enlist(package, "Test", side)
	package.what = "work"
	package.target = Theatre.index_near(route[1].at)
	package.at = route[1].at
	var flight := Pieces.Flight.new()
	war.enlist(flight, "Test 1", side)
	flight.package = package.id
	flight.squadron = squadron.id
	flight.type = type
	flight.task = task
	flight.jets = jets
	flight.full = jets
	flight.leave = war.clock
	flight.on = route[1].time
	flight.stay = stay
	flight.home = route[-1].time
	flight.route = route
	package.flights = [flight.id]
	war.packages.append(package)
	war.flights.append(flight)
	Skies.depart(war, flight)
	return flight


## Everybody in the air on every tick, while the player circles. How often a jet was in a building.
func watch(at: Vector2, high: float, seconds: float, seen: Dictionary) -> int:
	var inside := 0
	for i in roundi(seconds * 60):
		var angle := i * DT * 200 / 1500
		var spot := at + Vector2(cos(angle), sin(angle)) * 1500
		game.plane.position = Vector3(spot.x, high, spot.y)
		game.plane.yaw = -angle + PI
		game.plane.pitch = 0
		game.plane.roll = 0
		game.plane.speed = 200
		sortie.hull.health = 100
		game._physics_process(DT)
		for jet: Airman in sortie.traffic.jets:
			if not jet.here() or jet.born > game.cannon.rounds.elapsed - 3:
				continue
			seen.looks = seen.get("looks", 0) + 1
			seen.fought = seen.get("fought", false) or jet.foe != null
			var p := jet.frame.origin
			if Grounds.roof(Vector2(p.x, p.z), Vector2(p.x, p.z)) > 250:
				seen.over = seen.get("over", 0) + 1
			seen.lowest = minf(seen.get("lowest", INF), p.y)
			if game._contact(p):
				inside += 1
				if inside < 4:
					print("%s in a building at %s, foe %s" % [jet.get_meta("contact_name"), p, jet.foe != null])
	print("%s   in a building %d" % [seen, inside])
	return inside


## No jet of either side flies through a building when it fights,
func towers() -> void:
	var midtown := Theatre.place("midtown").at
	check(Grounds.roof(midtown, midtown) > 300, "Towers around Midtown")
	sent(Theatre.RED, "Fulcrum", Task.CAP, 2, [Staff.point("Take-off", midtown + Vector2(0, 1500), 150, war.clock - 60),
		Staff.point("Station", midtown, 150, war.clock + 60, 1800), Staff.point("Landing", Theatre.place("klga").at, 0, war.clock + 2400)], 1800)
	var seen := {}
	var inside := watch(midtown, 620, 45, seen)
	check(game.state == game.FLYING, "The player is alive")
	check(seen.looks > 5000 and seen.fought, "They were there and fought")
	check(inside == 0, "%d times in a building" % inside)


## nor when its route leads low over Manhattan.
func passage() -> void:
	var midtown := Theatre.place("midtown").at
	war.orders = false
	for flight in war.flights:
		if flight != sortie.mine:
			flight.status = Skies.LANDED
			flight.live = false
	for jet in sortie.traffic.jets:
		if jet.here() and not jet in sortie.traffic.mates:
			sortie.traffic.leave(jet, game.cannon.rounds.elapsed)
	sortie.traffic.crews.clear()
	var time: float = war.clock
	var flight := sent(Theatre.BLUE, "Strike", Task.STRIKE, 4, [Staff.point("Take-off", midtown + Vector2(-5500, 500), 130, time - 1),
		Staff.point("Turn 1", midtown + Vector2(5000, -400), 130, time + 50), Staff.point("Turn 2", midtown + Vector2(-4500, 900), 130, time + 100),
		Staff.point("Landing", Theatre.place("kewr").at, 0, time + 900)])
	flight.on = time + 800
	circle(midtown, 1500, 900, 10, func() -> bool: return flight.live)
	check(flight.live and sortie.traffic.crews.get(flight.id, []).size() == 4, "Four jets low over the Hudson: %s" % sortie.traffic.crews.keys())
	var seen := {}
	var inside := watch(midtown, 900, 80, seen)
	check(seen.over > 1000, "Over the towers: %s" % seen)
	check(inside == 0, "%d times in a building on the way" % inside)


## The armies of Brooklyn stand on its ground, and what is hit is missing in the war.
func brooklyn() -> void:
	var hook := Theatre.index("hook")
	circle(Theatre.PLACES[hook].at, 2500, 900, 16)
	game._process(DT)
	var stands: Array = sortie.ground.sites[hook]
	check(stands.size() == war.places[hook].works.size(), "The port stands as the war has it")
	var depot: Stand = stands.filter(func(s): return s.destroyed == INF)[0]
	var before: int = sortie.progress()
	destroy(depot)
	fly(.1)
	check(depot.work.health == 0 and sortie.progress() == before + 1, "Blown up in the war as well")
	var many := 0
	for list in [sortie.ground.units, sortie.ground.sites]:
		for id in list:
			for stand in list[id]:
				var p: Vector3 = stand.rest.origin
				many += 1
				check(absf(p.y - maxf(0, game.bay.height_at(p.x, p.z))) < 2.5, "%s on the ground: %.1f over %.1f" % [stand.model, p.y, game.bay.height_at(p.x, p.z)])
				if stand.unit and is_finite(p.y):
					check(not game._contact(p + Vector3.UP * 4), "%s stands in a building at %s" % [stand.model, p])
	print("things on the ground ", many)
	check(many > 60, "An army: %d" % many)


func edge() -> void:
	sortie.guide._calls.clear()
	sortie.guide._quiet = 0
	put(Vector3(Theatre.BOUNDS.position.x - 200, 900, 0), 270)
	fly(1)
	check(game.cinema.hint == "Turn back    /    You are leaving New York", "The edge of the map: %s" % game.cinema.hint)


func touch_down() -> void:
	var field: int = game.regional_fields.find_custom(func(f): return f.code == "KTEB")
	game.runway.start(game.plane, false, field)
	game.runway.landed = true
	for i in 60 * 8:
		game.plane.speed = 0
		game.plane.throttle = 0
		game._physics_process(DT)
	check(campaign.screen.visible and campaign.screen.page == "debrief", "The report")
	check(campaign.screen.debriefing.report.outcome == "Landed at Teterboro", "Where: %s" % campaign.screen.debriefing.report.outcome)
	var saved := Archive.fetch()
	check(saved != null and saved.pilot.sorties == 1, "Saved")
	check(saved != null and saved.save().city == "york", "As the war of New York")


## A seat in another squadron, at another field.
func teterboro() -> void:
	campaign.screen.open(war)
	var other: Pieces.Squadron = war.squadrons[war.squadrons.find_custom(func(s): return s.side == Theatre.BLUE and s.base == Theatre.index("kteb") and s.ready >= 2)]
	var made = Staff.order(war, {"task": Task.CAS if other.type == "Warthog" else Task.CAP, "what": "area", "at": Theatre.place("harlem").at,
		"target": Theatre.index("harlem"), "squadron": other.id, "jets": 2, "leave": war.clock + 600, "helpers": []})
	check(made is Pieces.Package, "The order is accepted: %s" % made)
	if not made is Pieces.Package:
		return
	var flight := war.flight(made.flights[0])
	flight.seat = 0
	for i in 200:
		if war.run(15):
			break
	campaign.screen.fly.emit(flight.id, 0)
	check(game.runway.rolling and game.runway.code == "KTEB" and game.effects.trim.airframe == other.type, "%s from %s" % [game.effects.trim.airframe, game.runway.code])
	fly(5)
	campaign.abandon()
	check(not campaign.flying, "Over")
