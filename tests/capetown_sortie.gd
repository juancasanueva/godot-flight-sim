extends "res://tests/newyork_sortie.gd"
## The campaign in Cape Town: from the board to the runway of Ysterplaat, around and over
## Table Mountain, behind it out of sight, the armies of the Cape Flats, and down again at
## Wingfield.
const Intel := preload("res://flight/campaign/intel.gd")


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	Archive.path = "user://test-capetown-%d.war" % Time.get_ticks_usec()
	game = load("res://flight/destinations/cape.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	ops = game.missions
	ops.folder = "user://test-capetown-%d" % Time.get_ticks_usec()
	campaign = ops.campaign
	check(campaign != null, "Cape Town has a war")
	if campaign == null:
		quit(1)
		return
	sortie = campaign.sortie
	board()
	await opening()
	check(war.base_title(war.squadrons[0].base) == "Ysterplaat", "The own squadron lies at Ysterplaat")
	surveyed()
	routes()
	await take_off()
	cliffs()
	passage()
	shadow()
	flats()
	edge()
	touch_down()
	wingfield()
	Archive.discard()
	Node.print_orphan_nodes()
	print("CAPE TOWN SORTIE: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func board() -> void:
	check(Theatre.plan.city == "cape", "The board of the war is Cape Town")
	check(ops.board.choices == [ops.Board.DUEL, ops.Board.WAR], "The Dogfight and the campaign: %s" % [ops.board.choices])
	key(KEY_F3)
	check(ops.modal and "Cape Town" in Theatre.plan.title and "No war yet" in ops.board.standing, "Nothing has begun: %s" % ops.board.standing)
	key(KEY_ESCAPE)
	if ops.modal:
		ops._leave()


func high(at: Vector2) -> float:
	return maxf(0, game.bay.height_at(at.x, at.y))


## The war knows the mountains that the pilot sees.
func surveyed() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var above := 0
	for i in 4000:
		var at := Theatre.BOUNDS.position + Theatre.BOUNDS.size * Vector2(rng.randf(), rng.randf())
		above += int(high(at) > Grounds.ridge(at, at) + 1)
	check(above == 0, "%d of 4000 points above the ridge of the survey" % above)
	var top: float = Grounds.ridge(Vector2(-13000, 3000), Vector2(-9500, 3000))
	check(top > 1000 and top <= Theatre.plan.ridge + Grounds.STEP, "Table Mountain is %d m high" % top)
	check(Grounds.ground(Theatre.place("fact").at) < 60, "The Cape Flats are flat")


## Whoever flies low goes around the mountains, and whoever has to cross them goes over.
func routes() -> void:
	var low := 0
	var crossed := 0
	var under := 0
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
				var ground := high(Vector2(at.x, at.z))
				crossed += int(ground > 300)
				if at.y < ground + 30:
					under += 1
					if under < 4:
						print("%s over %s, %d m high over ground at %d m" % [flight.title, Theatre.name_near(Vector2(at.x, at.z)), at.y, ground])
	print("low flights ", low, "   moments over the mountains ", crossed, "   too low ", under)
	check(low > 0 and crossed > 0, "Some fly low and some over the mountains: %d and %d" % [low, crossed])
	check(under == 0, "%d times in the ground" % under)


func take_off() -> void:
	var flight := ordered(Task.STRIKE, "belhar")
	campaign.screen.fly.emit(flight.id, 0)
	check(ops.id == ops.Board.WAR and game.state == game.FLYING and not ops.modal, "In the cockpit")
	check(game.runway.rolling and game.runway.code == "FAYP", "On the runway of Ysterplaat: %s" % game.runway.code)
	check(sortie.traffic.mates.size() == flight.jets - 1, "With wingmen: %d" % sortie.traffic.mates.size())
	for jet in sortie.traffic.mates:
		check(game.runway.strip_index(jet.frame.origin) >= 0, "On the pavement")
	await process_frame
	game._process(DT)
	check(sortie.ground.sites.has(Theatre.index("fayp")), "The base stands around the runway")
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


## Everybody in the air on every tick, while the player circles. How often a jet was in the ground.
func watch(at: Vector2, height: float, seconds: float, seen: Dictionary) -> int:
	var inside := 0
	for i in roundi(seconds * 60):
		var angle := i * DT * 200 / 1500
		var spot := at + Vector2(cos(angle), sin(angle)) * 1500
		game.plane.position = Vector3(spot.x, maxf(height, high(spot) + 150), spot.y)
		game.plane.yaw = -angle + PI
		game.plane.pitch = 0
		game.plane.roll = 0
		game.plane.speed = 200
		sortie.hull.health = 100
		game._physics_process(DT)
		for jet: Airman in sortie.traffic.jets:
			if not jet.here() or jet.born > game.cannon.rounds.elapsed - 3 or jet.duty in [Airman.Duty.ROLL, Airman.Duty.LAND]:
				continue
			seen.looks = seen.get("looks", 0) + 1
			seen.fought = seen.get("fought", false) or jet.foe != null
			var p := jet.frame.origin
			var ground := high(Vector2(p.x, p.z))
			if ground > 300:
				seen.over = seen.get("over", 0) + 1
			seen.room = minf(seen.get("room", INF), p.y - ground)
			if p.y < ground + 3 or game._contact(p):
				inside += 1
				if inside < 4:
					print("%s in the ground at %s, foe %s, mate %s" % [jet.get_meta("contact_name"), p, jet.foe != null, jet in sortie.traffic.mates])
	print("%s   in the ground %d" % [seen, inside])
	return inside


func alone() -> void:
	war.orders = false
	for flight in war.flights:
		if flight != sortie.mine:
			flight.status = Skies.LANDED
			flight.live = false
	for jet in sortie.traffic.jets:
		if jet.here() and not jet in sortie.traffic.mates:
			sortie.traffic.leave(jet, game.cannon.rounds.elapsed)
	sortie.traffic.crews.clear()


## No jet of either side flies into the mountain when it fights at its foot,
func cliffs() -> void:
	var foot := Theatre.place("newlands").at + Vector2(-1500, 0)
	sent(Theatre.RED, "Fulcrum", Task.CAP, 2, [Staff.point("Take-off", foot + Vector2(1500, 1500), 250, war.clock - 60),
		Staff.point("Station", foot, 250, war.clock + 60, 1800), Staff.point("Landing", Theatre.place("fact").at, 0, war.clock + 2400)], 1800)
	var seen := {}
	var inside := watch(foot, 420, 60, seen)
	check(game.state == game.FLYING, "The player is alive")
	check(seen.looks > 5000 and seen.fought, "They were there and fought")
	check(inside == 0, "%d times in the ground" % inside)


## nor when its route leads low from one side to the other.
func passage() -> void:
	alone()
	var top := Vector2(-12400, 3600)
	var time: float = war.clock
	var flight := sent(Theatre.BLUE, "Strike", Task.STRIKE, 4, [Staff.point("Take-off", top + Vector2(6500, -500), 130, time - 1),
		Staff.point("Turn 1", top + Vector2(-6000, 400), 130, time + 60), Staff.point("Turn 2", top + Vector2(5500, 900), 130, time + 125),
		Staff.point("Landing", Theatre.place("wing").at, 0, time + 900)])
	flight.on = time + 800
	circle(top + Vector2(4500, 0), 1200, 900, 10, func() -> bool: return flight.live)
	check(flight.live and sortie.traffic.crews.get(flight.id, []).size() == 4, "Four jets low towards the mountain: %s" % sortie.traffic.crews.keys())
	var seen := {}
	var inside := watch(top, 1300, 110, seen)
	check(seen.get("over", 0) > 1000, "Over the mountain: %s" % seen)
	check(inside == 0, "%d times in the ground on the way" % inside)


## Behind the mountain no battery sees the jet, above it every one in reach does.
func shadow() -> void:
	alone()
	var battery: Pieces.Battery = war.batteries[war.batteries.find_custom(func(b): return b.side == Theatre.RED and b.kind == "Medium" and b.at == Theatre.index("young"))]
	var eye: Vector3 = sortie.defences._eye(battery)
	for id in ["camps", "hout"]:
		var place := Theatre.place(id).at
		var at := Vector3(place.x, high(place) + 130, place.y)
		check(not sortie.defences.clear(eye, at), "Seen at %s" % at)
		check(Grounds.hidden(Grounds.eye(battery.spot), at), "Seen on the map at %s" % at)
		at.y = 2800
		check(sortie.defences.clear(eye, at) and not Grounds.hidden(Grounds.eye(battery.spot), at), "Not seen at %s" % at)


## The armies stand on their ground, and what is hit is missing in the war.
func flats() -> void:
	var belhar := Theatre.index("belhar")
	circle(Theatre.PLACES[belhar].at, 2500, 900, 2 * War.TICK, func() -> bool: return sortie.ground.sites.has(belhar))
	circle(Theatre.PLACES[belhar].at, 2500, 900, 3)
	game._process(DT)
	var stands: Array = sortie.ground.sites[belhar]
	check(stands.size() == war.places[belhar].works.size(), "The depot stands as the war has it")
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
				check(absf(p.y - high(Vector2(p.x, p.z))) < 2.5, "%s on the ground: %.1f over %.1f" % [stand.model, p.y, game.bay.height_at(p.x, p.z)])
				if stand.unit and is_finite(p.y):
					check(not game._contact(p + Vector3.UP * 4), "%s stands in a building at %s" % [stand.model, p])
	print("things on the ground ", many)
	check(many > 60, "An army: %d" % many)


func edge() -> void:
	sortie.guide._calls.clear()
	sortie.guide._quiet = 0
	put(Vector3(Theatre.BOUNDS.position.x - 200, 900, 0), 270)
	fly(1)
	check(game.cinema.hint == "Turn back    /    You are leaving Cape Town", "The edge of the map: %s" % game.cinema.hint)


func touch_down() -> void:
	var field: int = game.regional_fields.find_custom(func(f): return f.code == "FAWF")
	game.runway.start(game.plane, false, field)
	game.runway.landed = true
	for i in 60 * 8:
		game.plane.speed = 0
		game.plane.throttle = 0
		game._physics_process(DT)
	check(campaign.screen.visible and campaign.screen.page == "debrief", "The report")
	check(campaign.screen.debriefing.report.outcome == "Landed at Wingfield", "Where: %s" % campaign.screen.debriefing.report.outcome)
	var saved := Archive.fetch()
	check(saved != null and saved.pilot.sorties == 1, "Saved")
	check(saved != null and saved.save().city == "cape", "As the war of Cape Town")


## A seat in another squadron, at another field.
func wingfield() -> void:
	campaign.screen.open(war)
	var other: Pieces.Squadron = war.squadrons[war.squadrons.find_custom(func(s): return s.side == Theatre.BLUE and s.base == Theatre.index("wing") and s.ready >= 2)]
	var made = Staff.order(war, {"task": Task.CAS if other.type == "Warthog" else Task.CAP, "what": "area", "at": Theatre.place("langa").at,
		"target": Theatre.index("langa"), "squadron": other.id, "jets": 2, "leave": war.clock + 600, "helpers": []})
	check(made is Pieces.Package, "The order is accepted: %s" % made)
	if not made is Pieces.Package:
		return
	var flight := war.flight(made.flights[0])
	flight.seat = 0
	for i in 200:
		if war.run(15):
			break
	campaign.screen.fly.emit(flight.id, 0)
	check(game.runway.rolling and game.runway.code == "FAWF" and game.effects.trim.airframe == other.type, "%s from %s" % [game.effects.trim.airframe, game.runway.code])
	fly(5)
	campaign.abandon()
	check(not campaign.flying, "Over")
