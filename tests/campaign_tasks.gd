extends "res://tests/campaign_sortie.gd"
## What the player can be sent out for: a radar hunt, a raid on an airfield, pictures with
## a camera, and what each of them leaves behind in the war. Then the end of it.
const Intel := preload("res://flight/campaign/intel.gd")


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
	recruit("Falcon")
	hunt()
	guard()
	recruit("Mirage")
	raid()
	pictures()
	recruit("Rafale")
	french()
	recruit("Fishbed")
	soviet()
	triumph()
	Archive.discard()
	print("CAMPAIGN TASKS: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func recruit(type: String) -> void:
	campaign.war = null
	campaign.open()
	campaign.screen.begin.emit(1, type)
	war = campaign.war


## In the flight that keeps the radars quiet for the bombers of somebody else.
func guard() -> void:
	var place := Theatre.index("south")
	var bombers: Pieces.Squadron = war.squadrons.filter(func(s): return s.type == "Strike" and s.side == Theatre.BLUE)[0]
	for squadron in war.squadrons:
		squadron.ready = maxi(squadron.ready, 4)
	war.packages.duplicate().map(func(p): Staff.cancel(war, p))
	var made = Staff.order(war, {"squadron": bombers.id, "jets": 2, "leave": war.clock + 600, "helpers": [Task.SEAD],
		"task": Task.STRIKE, "what": "work", "target": place})
	check(made is Pieces.Package and made.flights.size() == 2, "Bombers and their guard: %s" % made)
	var flight: Pieces.Flight = made.flights.map(war.flight).filter(func(f): return f.task == Task.SEAD)[0]
	flight.seat = 0
	for i in 200:
		if war.run(15):
			break
	campaign.screen.fly.emit(flight.id, 0)
	put(Vector3(12000, 900, 2000))
	var radars := func() -> Array: return game.cannon.training.targets.filter(func(s): return s is Stand and s.wanted and s.destroyed == INF)
	circle(Theatre.PLACES[place].at, 2500, 900, 20, func(): return radars.call().size() > 0 and sortie.ground._queue.is_empty())
	check(radars.call().size() > 0 and radars.call().all(func(s): return s.kind == Field.RADAR and s.side == Theatre.RED), "Every radar around the target matters")
	check(sortie.guide._achieved() < 1, "Not done yet")
	destroy(radars.call()[0])
	fly(.5)
	check(sortie.guide._achieved() == 1, "One of them is worth the flight")
	check(home().grade == 3, "And the report says so")
	campaign.screen.open(war)


## The player leaves on such an order from the squadron, with nobody else.
func off(wish: Dictionary) -> Pieces.Package:
	# Whatever else the staff wanted from the squadron can wait.
	for package in war.packages.duplicate():
		if package.flights.any(func(id): return war.flight(id) and war.flight(id).squadron == war.squadrons[0].id):
			Staff.cancel(war, package)
	war.squadrons[0].ready = maxi(war.squadrons[0].ready, 4)
	# The war goes its own way every time, and may have closed the runway at home.
	for work: Dictionary in war.places[war.squadrons[0].base].works if war.squadrons[0].base >= 0 else []:
		work.health = 1.0
	wish.merge({"squadron": war.squadrons[0].id, "jets": 1, "leave": war.clock + 600, "helpers": []})
	var made = Staff.order(war, wish)
	check(made is Pieces.Package, "The order is accepted: %s" % made)
	war.flight(made.flights[0]).seat = 0
	for i in 200:
		if war.run(15):
			break
	campaign.screen.fly.emit(made.flights[0], 0)
	check(game.state == game.FLYING and sortie.mine.id == made.flights[0] and sortie.mine.live, "On the runway")
	put(Vector3(12000, 900, 2000)) # Already in the air.
	return made


func home() -> Dictionary:
	sortie.home = "NAS Alameda"
	game._physics_process(DT)
	check(campaign.screen.page == "debrief", "The report")
	return campaign.screen.debriefing.report


## A radar hunter needs only the radar: without it the launchers are blind.
func hunt() -> void:
	var gun = game.cannon
	var battery: Pieces.Battery = war.batteries.filter(func(b): return b.side == Theatre.RED and b.kind == "Long")[0]
	Intel.see(war, battery, 1)
	off({"task": Task.SEAD, "what": "unit", "target": battery.id})
	var store = gun.profile(gun.Weapon.MAVERICK)
	check(store.label.begins_with("AGM-88") and Array(store.kinds) == [Field.RADAR], "With missiles that home on radars only: %s %s" % [store.label, store.kinds])
	check(war.reach(battery) > 0 and sortie.guide._achieved() == 0, "It can shoot")
	check(circle(war.spot(battery), 1800, 700, 20, func(): return sortie.ground.units.get(battery.id, []).size() == battery.vehicles.size()),
		"The battery stands there")
	var radar: Stand = sortie.ground.units[battery.id].filter(func(s): return s.model == Roster.DEFENCES[battery.kind].radar)[0]
	check(gun.training.targets.has(radar) and radar.kind == Field.RADAR, "Its radar is a target of its own")
	check(radar.wanted and sortie.ground.units[battery.id].filter(func(s): return s.wanted).size() == 1, "It is what the order is about")
	var vehicles := battery.vehicles.size()
	# Look at it from beyond its sight and from within.
	for row in [[radar.sight + 500, false], [2500.0, true]]:
		put(radar.global_position + Vector3(0, 300, -row[0]), 180)
		gun.mode = gun.Weapon.MAVERICK
		fly(.4) # Until everything about has been looked at,
		for i in 60: # and the camera has come round.
			game._process(DT)
		var seen: bool = gun.sight.targets.contacts.any(func(c): return gun.training.targets[c.id] == radar)
		check(not seen or gun.training.targets[gun.sight.targets.contacts[0].id] == radar, "First on the list")
		check(seen == row[1], "From %d m the seeker %s it" % [row[0], "finds" if row[1] else "does not find"])
	_silence(radar, battery)
	destroy(radar)
	fly(1)
	check(battery.vehicles.size() == vehicles - 1 and war.reach(battery) == 0, "The launchers are blind")
	# Nobody is left to hear a second missile that is still on its way to the wreck.
	var ready := battery.ready
	var notes: int = sortie.log.size()
	for i in 60:
		_hunter(radar, .5)
	check(battery.ready == ready and sortie.log.size() == notes, "A wreck switches nothing off: %d notes" % (sortie.log.size() - notes))
	gun.missiles.reset()
	var report := home()
	check(report.grade == 3 and report.rows.any(func(row): return row[1] == "1"), "The task is done: %s" % report)
	check(war.reach(battery) == 0 and Archive.fetch().reach(Archive.fetch().unit(battery.id)) == 0, "Also in the saved war")
	campaign.screen.open(war)


# One more radar hunter on its way to a target, so many seconds before it arrives.
func _hunter(radar: Stand, left: float) -> Object:
	var shot := preload("res://flight/gunnery/missiles.gd").Shot.new()
	shot.target = radar
	shot.start = game.cannon.rounds.elapsed - 5
	shot.end = game.cannon.rounds.elapsed + left
	game.cannon.missiles.add_child(shot.model)
	game.cannon.missiles.shots.append(shot)
	sortie._answer(game.cannon.rounds.elapsed)
	return shot


## The crew may switch off for every missile, but that is news only once for a salvo.
func _silence(radar: Stand, battery: Pieces.Battery) -> void:
	var missiles = game.cannon.missiles
	var skill := war.skill
	var ready := battery.ready
	war.skill = 2
	for salvo in 2:
		var notes: int = sortie.log.size()
		var fooled := 0
		for i in 60:
			fooled += int(_hunter(radar, .5).lured < INF)
		check(fooled > 1 and sortie.log.size() == notes + 1, "Salvo %d: %d fooled, %d notes" % [salvo, fooled, sortie.log.size() - notes])
		missiles.reset() # They are gone when the next ones come.
	war.skill = skill
	battery.ready = ready


## Holes in the runway close an airfield: nobody takes off there until they are filled.
func raid() -> void:
	var place := Theatre.index("khaf")
	check(war.open_field(place), "Half Moon Bay works")
	off({"task": Task.OCA, "what": "work", "target": place})
	var gun = game.cannon
	check(gun.rounds.model == "Mirage" and gun.fitted() and gun.profile(gun.Weapon.MAVERICK).label.begins_with("GBU-24")
		and sortie._loaded.values() == [2, 2, 4], "A Mirage with bombs and missiles: %s" % sortie._loaded)
	var runway := func(s: Stand) -> bool: return s.model == "Runway"
	circle(Theatre.PLACES[place].at, 1500, 900, 20, func(): return sortie.ground.sites.get(place, []).filter(runway).size() >= 6)
	var strips: Array = sortie.ground.sites[place].filter(runway)
	check(strips.size() >= 3, "Aim points on the runway: %d" % strips.size())
	check(sortie.ground.sites[place].all(func(s): return s.wanted == (s.model == "Runway")), "Marked, and nothing else there")
	for stand in strips:
		destroy(stand)
	fly(1)
	check(not war.open_field(place), "The field is closed")
	# The field lies beside the edge of the map: there is room to turn, but not for ever.
	put(Vector3(-1900, 900, game.flight_bounds.end.y + 3000))
	check(game.state == game.FLYING and not ops.finished, "Past the edge for a moment")
	var report := home()
	check(report.grade == 3, "The task is done: %s" % report)
	check(not Archive.fetch().open_field(place), "It stays closed after the sortie")
	campaign.screen.open(war)
	for i in 60 * 60 * 48 / 15:
		war.run(15)
		if war.open_field(place) or war.places[place].side == Theatre.BLUE:
			break
	check(war.open_field(place), "Engineers fill the holes in time")


## The Rafale brings its own bombs, and they hit.
func french() -> void:
	var place := Theatre.index("khaf")
	off({"task": Task.OCA, "what": "work", "target": place})
	var gun = game.cannon
	check(game.effects.trim.airframe == "Rafale" and gun.rounds.model == "Rafale" and gun.fitted(), "In the Rafale")
	check(sortie._loaded.values() == [2, 2, 6]
		and gun.profile(gun.Weapon.MAVERICK).label.begins_with("AASM"), "With its own weapons: %s" % sortie._loaded)
	circle(Theatre.PLACES[place].at, 1500, 900, 20, func(): return sortie.ground.sites.get(place, []).size() >= 6)
	for stand in sortie.ground.sites[place].filter(func(s): return s.model == "Runway"):
		destroy(stand)
	fly(1)
	check(not war.open_field(place), "The field is closed")
	var report := home()
	check(report.grade == 3, "The task is done: %s" % report)
	campaign.screen.open(war)


## The MiG-21 closes a field with its four bombs.
func soviet() -> void:
	var gun = game.cannon
	var place := Theatre.index("khaf")
	off({"task": Task.OCA, "what": "work", "target": place})
	check(game.effects.trim.airframe == "Fishbed" and gun.rounds.model == "Fishbed", "In the MiG-21")
	check(sortie._loaded.values() == [2, 2, 4] and gun.profile(gun.Weapon.MAVERICK).name == "FAB-500", "With its own weapons: %s" % sortie._loaded)
	circle(Theatre.PLACES[place].at, 1500, 900, 20, func(): return sortie.ground.sites.get(place, []).size() >= 6)
	var runways: Array = sortie.ground.sites[place].filter(func(s): return s.model == "Runway")
	# Each of his four bombs where it does most.
	for bomb in 4:
		if war.open_field(place) and not runways.is_empty():
			destroy(runways.pop_front())
			fly(.2)
	fly(1)
	check(not war.open_field(place), "Four bombs close the field")
	var report := home()
	check(report.grade == 3, "The task is done: %s" % report)
	campaign.screen.open(war)


## The Mirage takes pictures: whatever stands below is known afterwards.
func pictures() -> void:
	var place := Theatre.index("mateo")
	var made := off({"task": Task.RECON, "what": "work", "target": place})
	check(game.effects.trim.airframe == "Mirage" and sortie.guide.camera(), "A Mirage with a camera")
	check(sortie._loaded.values() == [2, 2, 0] and game.cannon.fitted(), "And two of each missile to defend itself: %s" % sortie._loaded)
	put(Vector3(made.at.x, game.bay.height_at(made.at.x, made.at.y) + 4000, made.at.y + 300))
	fly(1.5)
	check(not sortie.guide.taken, "Too high for the camera")
	put(Vector3(made.at.x, game.bay.height_at(made.at.x, made.at.y) + 700, made.at.y + 300))
	fly(1.5)
	check(sortie.guide.taken and sortie.guide.pictures > 0, "On film")
	check(war.places[place].scouted >= war.clock - War.TICK, "The staff knows what is left of the place")
	var below: Array = war.battalions.filter(func(u): return u.side == Theatre.RED and u.at == place and u.next < 0)
	for unit in below:
		check(Intel.known(war, unit) > .9, "%s is known" % unit.title)
	var report := home()
	check(report.grade == 3 and report.rows.any(func(row): return row[0] == "Pictures"), "The task is done: %s" % report)
	campaign.screen.open(war)


## The last airfield changes hands: the war is won, the medal counts and the save is gone.
func triumph() -> void:
	for place in war.places:
		place.side = Theatre.BLUE
	war.judge()
	check(war.over == War.VICTORY, "Won")
	campaign._process(DT)
	check(ops.bests[ops.Board.WAR] == 2, "A silver medal for a veteran: %d" % ops.bests[ops.Board.WAR])
	campaign.screen.open(war)
	check(campaign.screen.page == "end", "The last page: %s" % campaign.screen.page)
	campaign.screen.leave.emit()
	check(not Archive.exists() and campaign.war == null and not campaign.screen.visible, "The next war is a new one")
