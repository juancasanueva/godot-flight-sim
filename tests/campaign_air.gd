extends SceneTree
## Air war of the campaign: tasking order, flights, strikes, missiles, radars, what one
## side knows about the other, plans of the player, and saving in the middle of it.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Staff := preload("res://flight/campaign/staff.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Intel := preload("res://flight/campaign/intel.gd")
const Archive := preload("res://flight/campaign/archive.gd")
const Start := preload("res://flight/campaign/screen/start.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Sortie := preload("res://flight/campaign/sortie/sortie.gd")
const Stand := preload("res://flight/campaign/sortie/stand.gd")
const Cannon := preload("res://flight/gunnery/cannon.gd")
const Fight := preload("res://flight/radio/fight.gd")
const Task := Roster.Task
var failed := false


func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		push_error(what)


func fresh(skill := 1, seed := 7, own := "Falcon") -> War:
	var war := War.new()
	war.begin(skill, own, seed)
	return war


# Nobody but whom the test puts there, and no orders of the staffs.
func bare(seed := 7) -> War:
	var war := fresh(1, seed)
	for list in [war.battalions, war.batteries, war.squadrons, war.packages, war.flights]:
		list.clear()
	war.orders = false
	return war


func strike_on(war: War, target: String, task := Task.STRIKE, type := "Strike", from := "koak") -> Pieces.Flight:
	var squadron := war.base("Test " + type, type, Theatre.BLUE, from, 8)
	var made = Staff.order(war, {"task": task, "what": "work", "target": Theatre.index(target), "squadron": squadron.id,
		"jets": 4, "leave": war.clock + 600, "helpers": []})
	check(made is Pieces.Package, "The order is accepted: " + str(made))
	return war.flight(made.flights[0])


func _initialize() -> void:
	tasking()
	arms()
	hunters()
	strikes()
	missiles()
	fighters()
	radars()
	closed_field()
	knowledge()
	orders()
	waiting()
	saving()
	day()
	print("CAMPAIGN AIR: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func tasking() -> void:
	for own in ["Falcon", "Mirage", "Rafale", "Raptor", "Warthog", "Fishbed"]:
		var war := fresh(1, 5, own)
		var mine: Array = war.flights.filter(func(f): return war.squadron(f.squadron).own)
		check(not mine.is_empty(), own + ": the player's squadron has something to do")
		check(mine.all(func(f): return Roster.fitness(own, f.task) > 0), own + ": and only what it can")
		check(mine.any(func(f): return f.leave < 5400), own + ": soon")
	var war := fresh()
	var calls := {}
	var tasks := {}
	for flight in war.flights:
		check(not calls.has(flight.title), flight.title + " is one flight only")
		calls[flight.title] = true
		tasks[[flight.side, flight.task]] = true
		var squadron := war.squadron(flight.squadron)
		var home := war.base_at(squadron.base, flight.side)
		check(flight.route[0].at.distance_to(home) < 1 and flight.route[-1].at.distance_to(home) < 1, flight.title + " leaves and comes home")
		var time := -1.0
		for point in flight.route:
			check(point.time > time and Theatre.BOUNDS.grow(1).has_point(point.at), flight.title + " has a route in order")
			time = point.time + point.stay
		check(flight.leave == flight.route[0].time and flight.on > flight.leave and flight.home == flight.route[-1].time, flight.title + " has its times")
		check(flight.id in war.package(flight.package).flights, flight.title + " belongs to a package")
	check(war.flights.filter(func(f): return f.side == Theatre.BLUE).size() >= 8, "A full tasking order")
	for task in [Task.CAP, Task.AWACS]:
		check(tasks.has([Theatre.BLUE, task]) and tasks.has([Theatre.RED, task]), "Both sides fly " + Roster.TASKS[task])
	check(tasks.has([Theatre.BLUE, Task.TANKER]), "Tankers too")
	for squadron in war.squadrons:
		var due: int = war.flights.reduce(func(n, f): return n + (f.jets if f.squadron == squadron.id else 0), 0)
		check(due <= squadron.full, squadron.title + " has the jets it promised")


func arms() -> void:
	for task in [Task.CAP, Task.ESCORT, Task.STRIKE, Task.CAS, Task.RECON]:
		check(Roster.fitness("Mirage", task) > 0, "The Mirage flies " + Roster.TASKS[task])
	check(Roster.fitness("Mirage", Task.SEAD) == 0, "But has no missile against radars")
	check(Roster.stores("Mirage", Task.CAP, Theatre.BLUE) == [["Magic 2", 4], ["MICA", 4]], "Its own missiles")
	check(Roster.stores("Mirage", Task.STRIKE, Theatre.BLUE) == [["Magic 2", 2], ["MICA", 2], ["GBU-24", 4]], "And bombs")
	check(Roster.stores("Mirage", Task.RECON, Theatre.BLUE) == [["Magic 2", 2], ["MICA", 2], ["Camera pod", 1]], "Its camera as well")
	for task in [Task.CAP, Task.SWEEP, Task.ESCORT, Task.INTERCEPT, Task.SEAD, Task.STRIKE, Task.OCA, Task.CAS, Task.INTERDICT, Task.SHIPS, Task.RECON]:
		check(Roster.fitness("Rafale", task) > .5, "The Rafale flies " + Roster.TASKS[task])
		for row in Roster.stores("Rafale", task, Theatre.BLUE).slice(2):
			check(row[0] == "Camera pod" or Sortie.STORES.has(row[0]), "And has the weapon for it: " + row[0])
	check(Roster.stores("Rafale", Task.STRIKE, Theatre.BLUE) == [["MICA", 2], ["Meteor", 2], ["AASM", 6]], "French bombs")
	check(Roster.stores("Rafale", Task.SHIPS, Theatre.BLUE) == [["MICA", 2], ["Meteor", 2], ["Exocet", 2]], "And the Exocet")
	check(Roster.stores("Rafale", Task.CAP, Theatre.BLUE)[0][0] == "MICA" and "eat seeking" in Facts.STORES.MICA, "Its MICA for close range follows the heat")
	check(Sortie.STORES.Exocet.kinds == [Sortie.Field.SHIP] and Sortie.Field.RADAR in Sortie.STORES.AASM.kinds, "Each against its targets")
	check(Roster.stores("Fishbed", Task.CAP, Theatre.BLUE) == [["R-60M", 4], ["R-3R", 4]], "The MiG-21 has its own missiles")
	check(Roster.stores("Fishbed", Task.OCA, Theatre.BLUE) == [["R-60M", 2], ["R-3R", 2], ["FAB-500", 4]], "Its bombs")
	check(Roster.stores("Fishbed", Task.CAS, Theatre.BLUE) == [["R-60M", 2], ["R-3R", 2], ["S-24", 4]], "And its rockets")
	check(Roster.fitness("Fishbed", Task.SEAD) == 0 and Roster.fitness("Fishbed", Task.STRIKE) < Roster.fitness("Tomcat", Task.STRIKE), "Below the modern jets")
	for weapon: String in ["FAB-500", "S-24"]:
		check(Sortie.STORES[weapon].reach < Sortie.STORES["GBU-24"].reach and not Sortie.STORES[weapon].homes, weapon + " needs him close")
	var asked := {}
	for seed in range(1, 5):
		var war := fresh(1, seed, "Mirage")
		war.advance(3600)
		for flight in war.flights.filter(func(f): return war.squadron(f.squadron).own):
			asked[flight.task] = true
	check(asked.keys().any(func(t): return t in Roster.FIGHTERS) and asked.keys().any(func(t): return t in [Task.STRIKE, Task.OCA, Task.CAS, Task.INTERDICT, Task.SHIPS]),
		"The staff sends its squadron to fight and to bomb: %s" % [asked.keys().map(func(t): return Roster.TASKS[t])])
	check(Start.good_for("Mirage") == "Strong in the air, good bomber", "What the first page says of it: " + Start.good_for("Mirage"))
	for type in Roster.JETS:
		for task in Roster.TASKS.size():
			for row in Roster.stores(type, task, Theatre.BLUE):
				check(Facts.STORES.has(row[0]), "A word for " + row[0])
		if Roster.fitness(type, Task.CAP) > 0:
			check(Roster.stores(type, Task.CAP, Theatre.BLUE).map(func(row): return row[0]) == Aircraft.missiles(type), "The missiles of the %s" % type)


# Only a missile that follows the beam of a radar loses its way when the crew switches it off.
func hunters() -> void:
	var war := fresh(2, 3)
	var ship: Pieces.Battery = war.batteries.filter(func(b): return b.kind == "Fleet")[0]
	var calls := {"AGM-65": "rifle", "AGM-88": "magnum", "GBU-24": "bomb", "AASM": "bomb", "Exocet": "rifle"}
	var fight := Fight.new()
	for weapon: String in calls:
		var sortie := Sortie.new()
		var gun := Cannon.new()
		sortie.war = war
		sortie.defences.war = war
		sortie.defences.rng.seed = 5
		sortie._gun = gun
		gun.carry(Sortie.STORES[weapon])
		gun.mode = Cannon.Weapon.MAVERICK
		var astray := 0
		for i in 60:
			var shot := Cannon.Missiles.Shot.new()
			var stand := Stand.new()
			stand.unit = ship.id
			stand.set_meta("contact_name", "Warship")
			shot.target = stand
			shot.end = 1.0
			gun.missiles.shots.assign([shot])
			sortie._answer(0.0)
			astray += int(shot.lured < INF)
			gun.missiles.shots.clear()
			stand.free()
			shot.model.free()
		check(astray > 0 if weapon == "AGM-88" else astray == 0, "%s at a warship: %d of 60 lose their way" % [weapon, astray])
		check(fight._brevity(gun) == calls[weapon], "The pilot calls the %s: %s" % [weapon, fight._brevity(gun)])
		scrap(sortie)


# Frees a node that never came to the tree, with all those it holds.
func scrap(item: Node, met := []) -> void:
	met.append(item)
	for field in item.get_property_list():
		if field.usage & PROPERTY_USAGE_SCRIPT_VARIABLE:
			var held: Variant = item.get(field.name)
			for part: Variant in held if held is Array else [held]:
				if part is Node and is_instance_valid(part) and not part.get_parent() and part not in met:
					scrap(part, met)
	item.free()


func strikes() -> void:
	var war := bare()
	var flight := strike_on(war, "montara")
	var place := Theatre.index("montara")
	war.advance(300)
	check(flight.status == Skies.TAXI, "They taxi before they leave")
	war.advance(330)
	check(flight.status == Skies.OUT and war.squadron(flight.squadron).ready == 4, "Four of eight are in the air")
	war.advance(flight.on - war.clock + 60)
	check(war.effect(place) < .9, "The strike hits the port")
	war.advance(flight.home - war.clock + 30)
	var squadron := war.squadron(flight.squadron)
	check(flight.status == Skies.LANDED and squadron.resting.size() == 4 and squadron.sorties == 4, "They come home and are serviced")
	war.advance(7200)
	check(squadron.ready == 8 and squadron.resting.is_empty(), "And fly again")
	# Close air support, against a battalion.
	war = bare()
	var unit := war.raise("Tanks", "Tank", Theatre.RED, Theatre.index("south"))
	war.raise("Ours", "Rifle", Theatre.BLUE, Theatre.index("bruno"))
	var hogs := war.base("Hogs", "Warthog", Theatre.BLUE, "koak", 8)
	Intel.look(war, Theatre.BLUE, war.spot(unit), 3000)
	Staff.order(war, {"task": Task.CAS, "what": "unit", "target": unit.id, "squadron": hogs.id, "jets": 4, "leave": 300.0, "helpers": []})
	war.advance(2400)
	check(unit.vehicles.size() < unit.full - 2, "Warthogs burn tanks")


# The same strike through an S-400 in the open and without one.
func missiles() -> void:
	var lost := [0, 0, 0]
	for seed in range(1, 13):
		for kind in 3:
			var war := bare(seed)
			if kind:
				var battery := war.emplace("Battery", "Long", Theatre.RED, Theatre.index("montara"))
				if kind == 2:
					war.kill(battery, "LongRadar")
			var flight := strike_on(war, "montara")
			war.advance(2400)
			lost[kind] += war.squadron(flight.squadron).lost
	check(lost[0] == 0, "Nothing shoots at an undefended port")
	check(lost[1] >= 4, "An S-400 takes its toll: %d of 48" % lost[1])
	check(lost[1] <= 30, "But not everybody: %d of 48" % lost[1])
	check(lost[2] == 0, "Without its radar it is blind")
	var war := bare()
	var battery := war.emplace("Battery", "Medium", Theatre.RED, Theatre.index("ksfo"))
	Intel.look(war, Theatre.BLUE, battery.spot, 3000)
	var weasels := war.base("Weasels", "Falcon", Theatre.BLUE, "koak", 12)
	for i in 3:
		Staff.order(war, {"task": Task.SEAD, "what": "unit", "target": battery.id, "squadron": weasels.id, "jets": 4, "leave": 300.0, "helpers": []})
	war.advance(2400)
	check(battery.vehicles.size() < battery.full, "Three flights with radar missiles hurt a Buk")


func fighters() -> void:
	var kills := [0, 0]
	for seed in range(1, 9):
		var war := bare(seed)
		var ours := war.base("Raptors", "Raptor", Theatre.BLUE, "koak", 8)
		var theirs := war.base("Foes", "Fulcrum", Theatre.RED, "ksfo", 8)
		var station := Vector2(12000, 13000)
		for squadron in [ours, theirs]:
			Staff.order(war, {"task": Task.CAP, "what": "area", "at": station, "squadron": squadron.id, "jets": 4, "leave": 600.0, "helpers": []})
		war.advance(4200)
		kills[0] += theirs.lost
		kills[1] += ours.lost
	check(kills[0] > kills[1] * 1.4 and kills[1] > 0, "Raptors win against Fulcrums, but not for free: %d to %d" % kills)


func radars() -> void:
	for blind in [false, true]:
		var war := bare()
		if blind:
			for place in ["summit", "hill"]:
				for work in war.places[Theatre.index(place)].works:
					war.wreck(Theatre.index(place), work, 1.0)
		war.base("Alert", "Flanker", Theatre.RED, "ksql", 8)
		var flight := strike_on(war, "ksfo")
		war.advance(flight.on - war.clock)
		check((flight.seen > 0) != blind, "Seen by the radars on the hills" if not blind else "Unseen without them")
		check(war.flights.any(func(f): return f.task == Task.INTERCEPT) != blind, "Which send the interceptors")
	var tables := bare()
	tables.base("Alert", "Flanker", Theatre.RED, "ksql", 8)
	var raptors := strike_on(tables, "ksfo", Task.OCA, "Raptor")
	tables.advance(raptors.on - tables.clock - 45)
	check(raptors.seen < 0, "A stealthy flight comes closer unseen")


func closed_field() -> void:
	var war := bare()
	var flight := strike_on(war, "montara")
	var koak := Theatre.index("koak")
	for work in war.places[koak].works:
		if work.model == "Runway":
			war.wreck(koak, work, 1.0)
	war.advance(660)
	check(flight.status == Skies.TAXI and flight.leave > 700, "Craters keep them waiting")
	war.advance(3600)
	check(flight.status == Skies.SCRUBBED and war.squadron(flight.squadron).ready == 8, "And in the end the flight is cancelled")


func knowledge() -> void:
	var war := bare()
	var battery := war.emplace("Battery", "Long", Theatre.RED, Theatre.index("mateo"))
	battery.ready = 1e9 # It stands there with its radar off.
	battery.seen = -INF
	check(Intel.known(war, battery) == 0, "Nobody knows of a silent battery")
	var spies := war.base("Spies", "Mirage", Theatre.BLUE, "kngz", 4)
	Staff.order(war, {"task": Task.RECON, "what": "work", "target": Theatre.index("mateo"), "squadron": spies.id, "jets": 1, "leave": 300.0, "helpers": []})
	var place := war.places[Theatre.index("mateo")]
	war.wreck(place.id, place.works[0], 1.0)
	check(place.works[0].said == 1, "Nor of damage nobody has seen")
	war.advance(1500)
	check(Intel.known(war, battery) > .9 and battery.seen_at.distance_to(battery.spot) < 1, "Until somebody takes pictures")
	check(place.works[0].said < .2 and place.scouted > 0, "Of the buildings as well")
	war.advance(5 * 3600)
	check(Intel.known(war, battery) < .6, "Old news lose their worth")
	war.advance(6 * 3600)
	check(Intel.known(war, battery) == 0, "Until they are worth nothing")
	# A radar gives itself away when it shoots.
	war = bare()
	battery = war.emplace("Battery", "Long", Theatre.RED, Theatre.index("montara"))
	battery.seen = -INF
	strike_on(war, "montara")
	war.advance(1500)
	check(battery.last > 0 and Intel.known(war, battery) > 0, "Whoever shoots is heard")


# The player's own plans.
func orders() -> void:
	var war := fresh()
	var own: Pieces.Squadron = war.squadrons.filter(func(s): return s.own)[0]
	var before := war.packages.size()
	war.flights.clear()
	war.packages.clear()
	var made = Staff.order(war, {"task": Task.STRIKE, "what": "work", "target": Theatre.index("ksql"), "squadron": own.id,
		"jets": 4, "leave": 1200.0, "helpers": [Task.ESCORT, Task.SEAD], "ours": true})
	check(made is Pieces.Package and made.flights.size() == 3 and made.ours, "A strike with its escort")
	var tasks: Array = made.flights.map(func(id): return war.flight(id).task)
	check(tasks == [Task.STRIKE, Task.ESCORT, Task.SEAD], "As ordered")
	var times: Array = made.flights.map(func(id): return war.flight(id).on)
	check(times.max() - times.min() <= 120, "All over the target together")
	check(war.flight(made.flights[0]).leave >= 1200, "Not before the hour given")
	check(war.flight(made.flights[0]).stores.any(func(s): return s[0] == "GBU-24"), "With bombs")
	check(Staff.order(war, {"task": Task.AWACS, "what": "area", "at": Vector2.ZERO, "squadron": own.id, "jets": 2, "leave": 1200.0, "helpers": []}) is String,
		"A Falcon is no radar plane")
	check(Staff.order(war, {"task": Task.STRIKE, "what": "work", "target": Theatre.index("ksql"), "squadron": own.id, "jets": 13, "leave": 1200.0,
		"helpers": []}) is String, "More jets than there are")
	check(Staff.order(war, {"task": Task.STRIKE, "what": "work", "target": Theatre.index("kngz"), "squadron": own.id, "jets": 2, "leave": 1200.0,
		"helpers": []}) is String, "Not on our own")
	Staff.cancel(war, made)
	check(war.packages.is_empty() and war.flights.is_empty(), "And it can be taken back")
	check(before > 4, "The staff had its own")
	# What the way to a target costs.
	war = bare()
	var battery := war.emplace("Battery", "Medium", Theatre.RED, Theatre.index("ksfo"))
	Intel.look(war, Theatre.BLUE, battery.spot, 3000)
	var straight := [{"at": Vector2(15000, 3500)}, {"at": Vector2(10000, 21700)}, {"at": Vector2(9000, 33000)}]
	var found := Intel.threats(war, Theatre.BLUE, straight)
	check(found.size() == 1 and found[0].inside > 8000, "The briefing warns of a battery on the way")
	var way := Staff.route(war, Theatre.BLUE, Vector2(15000, 3500), Vector2(-3300, 30500))
	var round_: Array = Array(way).map(func(at): return {"at": at})
	var crossed := Intel.threats(war, Theatre.BLUE, round_)
	check(crossed.is_empty() or crossed[0].inside < 6000, "The staff looks for a way round it")


func waiting() -> void:
	var war := fresh()
	var flight: Pieces.Flight = war.flights.filter(func(f): return f.side == Theatre.BLUE and f.leave > 1000 and f.leave < 6000)[0]
	flight.seat = 1
	check(war.mine() == flight and not war.run(600), "Time runs until the player's flight leaves")
	check(war.run(20000) and war.clock <= flight.leave and war.clock > flight.leave - 16, "And stops there")
	check(war.run(20000) and flight.status == Skies.TAXI, "For as long as it takes")
	Archive.path = "user://test-campaign-%d.war" % Time.get_ticks_usec()
	check(Archive.fetch() == null and Archive.store(war) and Archive.store(war), "The war goes to disk")
	check(Archive.fetch().save() == war.save(), "And comes back")
	FileAccess.open(Archive.path, FileAccess.WRITE).store_string("not a war at all")
	check(Archive.fetch() == null, "A broken file is no war")
	Archive.discard()
	check(not Archive.exists(), "And can be thrown away")


func saving() -> void:
	var war := fresh(1, 21)
	war.advance(3600 * 2.6)
	check(war.flights.any(func(f): return f.status == Skies.OUT), "Somebody is in the air")
	var twin := War.new()
	check(twin.restore(bytes_to_var(var_to_bytes(war.save()))), "It opens again")
	var old := war.save()
	old.erase("city")
	check(War.new().restore(old), "So does a war from before there was a second city")
	old.city = "atlantis"
	check(not War.new().restore(old), "But not the war of another city")
	war.advance(3600 * 3)
	twin.advance(3600 * 3)
	check(twin.save() == war.save(), "The same war goes on")


func day() -> void:
	var war := fresh(1, 2)
	var sorties := 0
	for hour in 24:
		war.advance(3600)
	for side in 2:
		var mine: Array = war.squadrons.filter(func(s): return s.side == side)
		sorties = mine.reduce(func(n, s): return n + s.sorties, 0)
		check(sorties > 60 and sorties < 700, "%d sorties of side %d in a day" % [sorties, side])
		check(mine.reduce(func(n, s): return n + s.lost, 0) > 0, "Which cost jets")
	check(war.flights.size() < 60, "Old flights leave the order: %d" % war.flights.size())
	check(war.diary.size() > 20, "The diary has news")
