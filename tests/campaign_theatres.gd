extends SceneTree
## What every city has to bring to the war: a board that holds together, forces that stand
## on their own ground, ground for them to stand on, a map, words, and a save of its own.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Archive := preload("res://flight/campaign/archive.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Task := Roster.Task
const TEXTS := ["name", "title", "story", "summary", "order", "opening", "lost", "won", "defeat", "victory"]
var failed := false


func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		push_error(what)


func _initialize() -> void:
	for city: String in Theatre.CITIES:
		Theatre.use(city)
		check(Theatre.plan.city == city, city + " knows its name")
		for part in [board, fields, forces, ground, map, words, war, crews]:
			part.call(city)
	apart()
	print("CAMPAIGN THEATRES: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func board(city: String) -> void:
	var ids := {}
	var titles := {}
	for place in Theatre.PLACES:
		ids[place.id] = true
		titles[place.title] = true
		check(Theatre.BOUNDS.grow(-300).has_point(place.at), place.title + " lies on the map")
		check(Theatre.plan.view.has_point(place.at), place.title + " is seen on the whole map")
		check(place.worth > 0 and place.side in [Theatre.BLUE, Theatre.RED], place.title + " is worth something to one of the two")
		check(place.ways.size() > 0 and not place.id in place.ways, place.title + " has neighbours")
		for id in place.ways:
			check(place.id in Theatre.place(id).ways, place.title + " and " + id + " are joined both ways")
	check(ids.size() == Theatre.PLACES.size() and titles.size() == ids.size(), city + ": every place once")
	for i in range(1, Theatre.PLACES.size()):
		check(not Theatre.way(0, i, func(_i): return true).is_empty(), Theatre.PLACES[i].title + " can be reached")
	for kind in Theatre.Kind.values():
		check(Theatre.PLACES.any(func(p): return p.kind == kind), "%s has a %s" % [city, Theatre.KIND_NAMES[kind]])
	for side in 2:
		check(Theatre.PLACES.filter(func(p): return p.side == side).size() > 10, "%s: side %d holds ground" % [city, side])
		check(not Theatre.plan.entries[side].is_empty(), "%s: side %d has a way in" % [city, side])
		for id in Theatre.plan.entries[side]:
			check(Theatre.place(id).side == side, id + " is a way in from the first day")


func fields(city: String) -> void:
	var plan := Theatre.plan
	check(Theatre.place(plan.home).kind == Theatre.Kind.AIRFIELD and Theatre.place(plan.home).side == Theatre.BLUE, city + ": the player has a field")
	check(Theatre.place(plan.watch).kind == Theatre.Kind.RADAR, city + ": a radar watches the ships")
	check(Theatre.place(plan.fleet_home).kind == Theatre.Kind.PORT, city + ": the ships have a port")
	for place in Theatre.PLACES:
		check((place.code != "") == (place.kind == Theatre.Kind.AIRFIELD), place.title + ": airfields have codes, others none")
		if place.code == "":
			continue
		check(Theatre.airfield(place.code) == Theatre.index(place.id), place.code + " finds its place")
		var strips := plan.strips(place.code)
		check(not strips.is_empty(), place.code + " has runways")
		check(plan.spare(place.code) in range(strips.size()), place.code + " has one for everybody else")
		for strip in strips:
			check(strip[0].distance_to(strip[1]) > 700 and strip[0].lerp(strip[1], .5).distance_to(place.at) < 3000, place.code + ": a runway at the field")


func forces(city: String) -> void:
	var plan := Theatre.plan
	for skill in 3:
		var names := {}
		var many := 0
		for side in 2:
			var stations: Array = plan.stations[side].map(func(s): return s[0])
			check(stations.slice(0, 2) == [Task.CAP, Task.CAP] and Task.AWACS in stations, "%s: side %d patrols" % [city, side])
			for row in plan.squadrons(skill)[side]:
				many += 1
				names[row[0]] = true
				check(Roster.JETS.has(row[1]), row[0] + " flies a jet we know")
				match row[2]:
					"carrier":
						check(plan.carrier.is_finite(), row[0] + " has a carrier")
					"away":
						check(not Aircraft.LABELS.has(row[1]), row[0] + ": nobody can take off from outside of the map")
					var id:
						check(Theatre.place(id).kind == Theatre.Kind.AIRFIELD and Theatre.place(id).side == side, row[0] + " is at a field of its own")
				check(row[3] > 0, row[0] + " has jets")
			for row in plan.battalions(skill)[side]:
				many += 1
				names[row[0]] = true
				check(row[1] in ["Tank", "Rifle", "Guns"], row[0] + " is of a known kind")
				check(Theatre.place(row[2]).side == side, row[0] + " is on its own ground")
			for row in plan.batteries(skill)[side]:
				many += 1
				names[row[0]] = true
				check(Theatre.place(row[2]).side == side, row[0] + " is on its own ground")
			for row in plan.reserves[side]:
				if skill == 0:
					many += 1
					names[row[0]] = true
			check(plan.reserves[side].size() > 3, "%s: side %d has reserves" % [city, side])
		check(names.size() == many, "%s, skill %d: %d names for %d units" % [city, skill, names.size(), many])


# What survey/survey.gd found.
func ground(city: String) -> void:
	var file := FileAccess.open(Theatre.plan.grounds, FileAccess.READ)
	check(file != null, city + " has been surveyed")
	if file == null:
		return
	var found: Dictionary = file.get_var()
	check(found.places.size() == Theatre.PLACES.size(), city + ": every place has been surveyed")
	for i in Theatre.PLACES.size():
		var place := Theatre.PLACES[i]
		var works := 0
		for row in Theatre.WORKS[place.kind]:
			works += row[1]
		check(found.places[i].works.size() == works, "%s: %d works for %d" % [place.title, found.places[i].works.size(), works])
		check(found.places[i].batteries.size() >= 4 and found.places[i].posts.size() >= 40, place.title + " has room for troops")
		for spot: Vector3 in found.places[i].works + found.places[i].batteries + Array(found.places[i].posts):
			check(Vector2(spot.x, spot.y).distance_to(place.at) < 4000, "%s: %s is near" % [place.title, spot])
		for id in place.ways:
			var j := Theatre.index(id)
			if j < i:
				continue
			var lane: PackedVector3Array = found.lanes.get(Vector2i(i, j), PackedVector3Array())
			check(lane.size() > 10, "%s to %s: a road" % [place.title, id])
			var dry := 0
			for p in lane:
				dry += int(is_finite(p.z))
			check(dry > lane.size() * .3, "%s to %s: %d of %d points on dry ground" % [place.title, id, dry, lane.size()])


func map(city: String) -> void:
	var plan := Theatre.plan
	for part in ["near", "near_coast", "wide", "wide_coast"]:
		check(ResourceLoader.exists(plan.relief + part + ".png"), "%s: picture %s" % [city, part])
	check(ResourceLoader.exists(plan.streets), city + ": picture of the streets")
	for rect in [plan.near, plan.wide]:
		check(Rect2(rect.x, rect.y, rect.z, rect.w).encloses(Theatre.BOUNDS), "%s: %s shows all of the board" % [city, rect])
	# Airfields are on land, ships at sea.
	var coast: Image = load(plan.relief + "near_coast.png").get_image()
	var bright := func(at: Vector2) -> float:
		var uv := (at - Vector2(plan.near.x, plan.near.y)) / Vector2(plan.near.z, plan.near.w)
		return coast.get_pixelv(Vector2i(uv * Vector2(coast.get_size()))).r
	for place in Theatre.PLACES:
		if place.code:
			for strip in plan.strips(place.code):
				check(bright.call(strip[0].lerp(strip[1], .5)) > .49, place.code + " is on land")
	check(plan.fleets.size() > 0, city + " has ships off the coast")
	for fleet in plan.fleets:
		for at in fleet[1]:
			check(bright.call(at) < .5, "%s: %s at %s is afloat" % [city, fleet[0], at])


func words(city: String) -> void:
	# The light of the game is the same everywhere: long days and an early sun.
	check(War.stamp(0) == "21 %s 0540" % ("Dec" if city == "cape" else "Jun"), "%s begins at midsummer: %s" % [city, War.stamp(0)])
	for text in TEXTS:
		check(Theatre.plan.get(text) != "", "%s: a word for %s" % [city, text])
	for title in Theatre.plan.short:
		check(Theatre.PLACES.any(func(p): return p.title == title), title + " is a place")


# Half a day without the player on every level.
func war(city: String) -> void:
	for skill in 3:
		var war := War.new()
		war.begin(skill, "Falcon", 4)
		war.advance(3600 * 6)
		check(war.over == War.RUNNING, "%s, skill %d: nobody wins on the first morning" % [city, skill])
		check(war.held(Theatre.BLUE) > 8 and war.held(Theatre.RED) > 8, "%s, skill %d: nor nearly" % [city, skill])
		check(war.squadrons.any(func(s): return s.own and s.sorties > 0), "%s, skill %d: the player's squadron flies" % [city, skill])
		var twin := War.new()
		check(twin.restore(bytes_to_var(var_to_bytes(war.save()))) and twin.save() == war.save(), "%s, skill %d: saved and opened again" % [city, skill])


# The player may fly any jet of the game in any of the wars.
func crews(city: String) -> void:
	for type: String in Aircraft.LABELS:
		var war := War.new()
		war.begin(1, type, 6)
		var mine: Array = war.flights.filter(func(f): return war.squadron(f.squadron).own)
		check(war.squadrons.filter(func(s): return s.own).map(func(s): return s.type) == [type], "%s: a squadron of the %s" % [city, type])
		check(not mine.is_empty() and mine.all(func(f): return Roster.fitness(type, f.task) > 0 and not f.stores.is_empty()),
			"%s: the %s has something to do, and weapons for it" % [city, type])


# Every city keeps its own war.
func apart() -> void:
	var files := {}
	var saves := {}
	for city: String in Theatre.CITIES:
		Theatre.use(city)
		files[Theatre.plan.archive] = true
		var war := War.new()
		war.begin(1, "Falcon", 4)
		saves[city] = war.save()
	check(files.size() == Theatre.CITIES.size(), "Every city has its own file")
	for city: String in saves:
		Theatre.use(city)
		for other: String in saves:
			check(War.new().restore(saves[other]) == (other == city), "The war of %s in %s" % [other, city])
	Theatre.use("bay")
	check(Theatre.plan.archive == "user://campaign.war", "The war of the Bay stays where it always was")
