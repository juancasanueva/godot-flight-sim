extends SceneTree
## What the pages of the campaign say in New York: nothing of the Bay, and no carrier. Read in
## New York after a visit to the Bay. The same reading finds the Bay in the Bay.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Archive := preload("res://flight/campaign/archive.gd")
const SCREEN := "res://flight/campaign/screen/"
const BAY := ["alameda", "san francisco", "the bay", "oakland", "enterprise", "carrier", "catapult", "travis", "marin ", "montara", "san bruno", "richmond", "sausalito", "kngz", "ksfo"]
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


# The words of the Bay on this page.
func strange() -> PackedStringArray:
	var found := PackedStringArray()
	for line: String in (await written()).split("\n"):
		for word: String in BAY:
			if word in line.to_lower() and not "Bay Ridge" in line:
				found.append(line)
	return found


func page(name: String) -> void:
	var found: PackedStringArray = await strange()
	check(found.is_empty(), "%s: %s" % [name, found])


func _run() -> void:
	Look = load(SCREEN + "look.gd")
	Archive.path = "user://test-words-%d.war" % Time.get_ticks_usec()
	root.size = Vector2i(1600, 900)
	for city: String in ["bay", "york"]:
		# As in the game: the old city is gone before the next one comes.
		if screen:
			screen.free()
		Theatre.use(city)
		screen = load(SCREEN + "screen.gd").new()
		root.add_child(screen)
		await settle()
		screen.open(null)
		await settle()
		if city == "bay":
			check(not (await strange()).is_empty(), "The first page of the Bay speaks of the Bay")
			continue
		check(Theatre.plan.title in await written(), "The first page of New York speaks of New York")
		await page("start")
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
	Archive.discard()
	Theatre.use("bay")
	print("CAMPAIGN WORDS: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
