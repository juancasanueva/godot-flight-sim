extends SceneTree
## Ground war of the campaign: ways, combat, capture, supply, front line, saving.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Front := preload("res://flight/campaign/front.gd")
var failed := false


func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		push_error(what)


func fresh(skill := 1, seed := 7) -> War:
	var war := War.new()
	war.begin(skill, "Falcon", seed)
	return war


# Only these battalions remain, and nobody flies.
func bare(war: War) -> void:
	war.battalions.clear()
	war.batteries.clear()
	war.squadrons.clear()
	war.quiet_skies = true


func _initialize() -> void:
	board()
	battle()
	airfield()
	commanders()
	repairs()
	front()
	saving()
	print("CAMPAIGN LAND: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func board() -> void:
	for place in Theatre.PLACES:
		check(Theatre.BOUNDS.grow(-300).has_point(place.at), place.title + " lies on the map")
		for id in place.ways:
			check(place.id in Theatre.place(id).ways, place.title + " and " + id + " are joined both ways")
	var free := func(_i: int) -> bool: return true
	var from := Theatre.index("khaf")
	for i in Theatre.PLACES.size():
		check(i == from or not Theatre.way(from, i, free).is_empty(), Theatre.PLACES[i].title + " can be reached")
	check(Theatre.way(Theatre.index("ksfo"), Theatre.index("ksql"), func(i): return Theatre.PLACES[i].id != "mateo").is_empty(),
		"No way round San Mateo")
	var war := fresh()
	check(war.held(Theatre.BLUE) > 10 and war.held(Theatre.RED) > 10, "Both sides hold ground")
	check(war.places[Theatre.index("kngz")].side == Theatre.BLUE, "Alameda is ours")
	for battalion in war.battalions:
		check(war.places[battalion.at].side == battalion.side, battalion.title + " starts on its own ground")
	check(war.stamp(0) == "21 Jun 0540" and war.stamp(86400 + 3600 * 3) == "22 Jun 0840", "Date and clock")
	check(war.stamp(86400 * 10) == "1 Jul 0540" and war.day(86400 * 10) == "1 July", "June has thirty days")


# A strong attack takes the town, and both sides pay for it.
func battle() -> void:
	var war := fresh()
	bare(war)
	war.orders = false
	var daly := Theatre.index("daly")
	var south := Theatre.index("south")
	var defender = war.raise("Defender", "Rifle", Theatre.BLUE, daly)
	var attackers := [war.raise("First", "Tank", Theatre.RED, south), war.raise("Second", "Tank", Theatre.RED, south),
		war.raise("Third", "Rifle", Theatre.RED, south)]
	for unit in attackers:
		war.send(unit, daly)
	war.advance(3600 * 1.0)
	check(defender.fighting and attackers[0].fighting, "They meet on the way in")
	check(war.places[daly].side == Theatre.BLUE, "The town holds while it is defended")
	war.advance(3600 * 9.0)
	check(war.places[daly].side == Theatre.RED, "Three battalions take it from one")
	check(war.scars.any(func(s): return s.model in ["TankWreck", "CarrierWreck", "TransportWreck", "SupplyTruckWreck"]), "The attack costs vehicles")
	check(defender.vehicles.size() < defender.full, "So does the defence")
	check(war.scars.size() > 2, "Wrecks stay where they burnt")
	check(war.diary.any(func(e): return "Daly City" in e.text), "The diary tells it")
	# Two against three do not come through a dug-in defence of equal size.
	war = fresh()
	bare(war)
	war.orders = false
	for i in 2:
		war.raise("Defender", "Rifle", Theatre.BLUE, daly)
	war.send(war.raise("Alone", "Rifle", Theatre.RED, south), daly)
	war.advance(3600 * 12.0)
	check(war.places[daly].side == Theatre.BLUE, "One battalion does not take a town from two")


# An airfield changes hands with everything on it.
func airfield() -> void:
	var war := fresh()
	bare(war)
	war.orders = false
	var field := Theatre.index("ksfo")
	var squadron = war.base("23rd", "Flanker", Theatre.RED, "ksfo", 10)
	war.emplace("Battery", "Medium", Theatre.RED, field)
	war.send(war.raise("Liberators", "Tank", Theatre.BLUE, Theatre.index("south")), field)
	war.places[Theatre.index("south")].side = Theatre.BLUE
	war.advance(3600 * 2.0)
	check(war.places[field].side == Theatre.BLUE, "An empty airfield falls to whoever drives in")
	check(squadron.base != field and squadron.ready + squadron.resting.size() < 10, "Its squadron flees and leaves jets behind")
	check(war.batteries.filter(func(b): return b.at == field and b.side == Theatre.RED).is_empty(), "No battery fires from a lost field")
	check(war.airfields(Theatre.BLUE).has(field), "And we can use it")
	war.places[Theatre.index("south")].side = Theatre.RED
	war.advance(60)
	check(war.airfields(Theatre.BLUE).has(field), "Cut off, but ours")


# Left to its staffs the war moves: attacks, reserves, and a line that is not where it began.
func commanders() -> void:
	var war := fresh(1, 3)
	war.quiet_skies = true
	var before: Array = war.places.map(func(p): return p.side)
	var units := war.battalions.size()
	war.advance(3600 * 30.0)
	var after: Array = war.places.map(func(p): return p.side)
	check(before != after, "Ground changes hands within a day")
	check(war.serial > units and war.battalions.any(func(u): return u.raised > 0), "Reserves arrive")
	for battalion in war.battalions:
		check(battalion.vehicles.size() > 0, "No empty battalions")
		check(battalion.next >= 0 or war.places[battalion.at].side == battalion.side or battalion.fighting
			or war.places[battalion.at].taking > 0, battalion.title + " stands on its own ground")
	var twin := fresh(1, 3)
	twin.quiet_skies = true
	twin.advance(3600 * 30.0)
	check(twin.places.map(func(p): return p.side) == after, "The same war from the same seed")


func repairs() -> void:
	var war := fresh()
	bare(war)
	var field := Theatre.index("kngz")
	check(war.runway(field) > .9, "The runway is open")
	for work in war.places[field].works:
		if work.model == "Runway":
			war.wreck(field, work, 1.0)
	check(war.runway(field) < .1 and not war.open_field(field), "Craters close it")
	war.advance(3600 * 1.0)
	check(not war.open_field(field), "Still closed an hour later")
	war.advance(3600 * 5.0)
	check(war.open_field(field), "Engineers open it again")
	var depot := Theatre.index("treasure")
	var tank: Dictionary = war.places[depot].works[0]
	var full: float = war.effect(depot)
	war.wreck(depot, tank, 1.0)
	check(tank.health == 0 and war.effect(depot) < full, "A burnt tank lowers the output")
	war.advance(3600 * 1.0)
	check(tank.health < .2, "Which takes longer to repair")


func front() -> void:
	var war := fresh()
	var line := Front.new()
	line.trace(war)
	check(line.lines.size() >= 1, "There is a front")
	var longest := 0.0
	for path in line.lines:
		for i in path.size() - 1:
			longest = maxf(longest, path[i].distance_to(path[i + 1]))
	check(longest < 900, "Without jumps")
	for place in Theatre.PLACES:
		var value: float = line.at(place.at)
		check((value > 0) == (war.places[Theatre.index(place.id)].side == Theatre.RED), place.title + " is on the right side of it")
	var before: PackedByteArray = line.image.get_data()
	war.places[Theatre.index("daly")].side = Theatre.RED
	line.trace(war)
	check(line.image.get_data() != before and line.at(Theatre.place("daly").at) > 0, "It moves when a town falls")


func saving() -> void:
	var war := fresh(2, 11)
	war.advance(3600 * 7.3)
	var data := war.save()
	var path := "user://test-campaign-%d.war" % Time.get_ticks_usec()
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_var(data)
	file.close()
	var twin := War.new()
	check(twin.restore(FileAccess.open(path, FileAccess.READ).get_var()), "A saved war opens")
	DirAccess.remove_absolute(path)
	check(twin.save() == data, "Nothing is lost on the way")
	war.advance(3600 * 5.0)
	twin.advance(3600 * 5.0)
	check(twin.save() == war.save(), "And it goes on just the same")
	check(not War.new().restore({"version": 99}) and not War.new().restore({}), "An unknown file is refused")
