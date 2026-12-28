extends SceneTree
## What the pages of the campaign say in New York and Cape Town: nothing of another city, and
## no carrier. Read one after the other, after a visit to the Bay. The same reading finds the
## Bay in the Bay.
## Also whether single numbers and missing words read well.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Archive := preload("res://flight/campaign/archive.gd")
const Staff := preload("res://flight/campaign/staff.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const SCREEN := "res://flight/campaign/screen/"
const WORDS := {
	"bay": ["alameda", "san francisco", "the bay", "oakland", "enterprise", "carrier", "catapult", "travis", "marin ", "montara", "san bruno", "richmond", "sausalito", "kngz", "ksfo"],
	"york": ["new york", "manhattan", "brooklyn", "queens", "newark", "kennedy", "staten island", "laguardia", "stewart", "kewr", "kjfk"],
	"cape": ["cape town", "ysterplaat", "wingfield", "table mountain", "false bay", "robben", "langebaanweg", "fayp", "fact "],
}
var Look: GDScript
var screen: Control
var failed := false


func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		push_error(what)


func _initialize() -> void:
	_run.call_deferred()


func _process(_delta: float) -> bool:
	if Time.get_ticks_msec() > 100000:
		push_error("The words took too long")
		quit(1)
	return false


func settle(frames := 4) -> void:
	for i in frames:
		await process_frame


# Everything drawn, written on a label or a button, or said by a tooltip.
func written() -> String:
	Look.heard = PackedStringArray()
	for node in screen.find_children("*", "CanvasItem", true, false):
		if node.is_visible_in_tree():
			node.queue_redraw()
	await settle(3)
	var out: PackedStringArray = Look.heard
	Look.heard = null
	for node in screen.find_children("*", "Control", true, false):
		if node.is_visible_in_tree():
			if node is Label or node is Button:
				out.append(node.text)
			out.append(node.tooltip_text)
	return "\n".join(out)


# The words of these cities on this page.
func strange(cities: Array) -> PackedStringArray:
	var found := PackedStringArray()
	for line: String in (await written()).split("\n"):
		for city: String in cities:
			for word: String in WORDS[city]:
				if word in line.to_lower() and not "Bay Ridge" in line:
					found.append(line)
	return found


func page(name: String) -> void:
	var here := Theatre.plan.city
	var found: PackedStringArray = await strange(WORDS.keys().filter(func(city): return city != here))
	check(found.is_empty(), "%s, %s: %s" % [here, name, found])


# Pictures of a place, with and without buildings. A town without buildings has no damage to tell.
func pictures() -> void:
	var war := War.new()
	war.begin(0, "Falcon", 9)
	var squadron: Pieces.Squadron = war.squadrons.filter(func(s): return s.side == Theatre.BLUE and Roster.fitness(s.type, Roster.Task.RECON) > 0)[0]
	for bare: bool in [true, false]:
		var place := range(Theatre.PLACES.size()).filter(func(i): return war.places[i].side == Theatre.RED and war.places[i].works.is_empty() == bare)
		check(not place.is_empty(), "A place of theirs, without buildings: %s" % bare)
		var package = Staff.order(war, {"task": Roster.Task.RECON, "what": "work", "target": place[0], "squadron": squadron.id, "jets": 1,
			"leave": 2400.0, "helpers": [], "ours": true})
		check(package is Pieces.Package, "An order: %s" % [package])
		screen.open(war)
		await settle()
		screen.brief(package.flights[0])
		await settle(2)
		var said := Array((await written()).split("\n")).filter(func(line): return "Last pictures" in line)
		check(said.size() == 1, "The age of the pictures: %s" % [said])
		if said:
			check(said[0].begins_with("Last pictures ") if bare else said[0].find(". Last pictures ") > 0, "Pictures of %s: %s" % [Theatre.PLACES[place[0]].title, said[0]])


# How long the war took, in the words of its end.
func length() -> void:
	for row: Array in [[1200, "1 hour"], [3600, "1 hour"], [7200, "2 hours"], [3600 * 47, "47 hours"], [3600 * 72, "3 days"]]:
		var war := War.new()
		war.begin(1, "Falcon", 3)
		war.places[Theatre.index(Theatre.plan.home)].side = Theatre.RED
		war.judge()
		war.clock = row[0]
		screen.open(war)
		await settle()
		check(Theatre.plan.defeat % row[1] in await written(), "Lost after %s" % row[1])


func _run() -> void:
	Look = load(SCREEN + "look.gd")
	Archive.path = "user://test-words-%d.war" % Time.get_ticks_usec()
	root.size = Vector2i(1600, 900)
	check(WORDS.keys() == Theatre.CITIES.keys(), "Words of every city")
	for city: String in WORDS:
		# As in the game: the old city is gone before the next one comes.
		if screen:
			screen.free()
		Theatre.use(city)
		screen = load(SCREEN + "screen.gd").new()
		root.add_child(screen)
		await settle()
		screen.open(null)
		await settle()
		check(Theatre.plan.title in await written() and not (await strange([city])).is_empty(), "The first page of %s speaks of it" % city)
		if city != "bay":
			await page("start")
			await read()
	Archive.discard()
	Theatre.use("bay")
	print("CAMPAIGN WORDS: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Every page of a war in this city.
func read() -> void:
	for skill in [0, 2]:
		var war := War.new()
		war.begin(skill, "Falcon", 9)
		war.advance(3600 * 5)
		screen.open(war)
		await settle()
		for tab in screen.panel.tabs:
			screen.panel.turn(tab)
			await settle()
			await page("%s, skill %d" % [tab, skill])
		for i in Theatre.PLACES.size():
			screen._picked("place", i)
			await page(Theatre.PLACES[i].title)
		var ours := war.flights.filter(func(f): return f.side == 0 and f.status < 2 and f.task not in Roster.SUPPORT)
		check(not ours.is_empty(), "Flights to read about")
		for f in ours.slice(0, 5):
			screen.brief(f.id)
			await settle(2)
			await page("briefing of " + f.title)
		screen.open(war)
		await settle(2)
		screen.plan("work", Theatre.PLACES.find_custom(func(p): return p.kind == Theatre.Kind.AIRFIELD and p.side == Theatre.RED))
		await settle()
		await page("plan")
	for won in [true, false]:
		var war := War.new()
		war.begin(1, "Falcon", 3)
		war.advance(3600 * 5)
		for i in Theatre.PLACES.size():
			if won and Theatre.PLACES[i].kind == Theatre.Kind.AIRFIELD:
				war.places[i].side = Theatre.BLUE
		if not won:
			war.places[Theatre.index(Theatre.plan.home)].side = Theatre.RED
		war.judge()
		check(war.over != War.RUNNING, "The war is over")
		screen.open(war)
		await settle()
		await page("won" if won else "lost")
	await pictures()
	await length()
	Archive.discard()
