extends SceneTree
## The campaign screen: pages, clock, seats, filters, planning, what may be said about the
## enemy, the keyboard, and what the game behind it hears (nothing).
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Staff := preload("res://flight/campaign/staff.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Intel := preload("res://flight/campaign/intel.gd")
const Archive := preload("res://flight/campaign/archive.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Task := Roster.Task
const HOME := "res://flight/campaign/screen/"
const LONGEST := 90000 # Milliseconds.

var Look: GDScript
var Facts: GDScript
var Ways: GDScript
var failed := false
var screen
var behind := Game.new()
var heard := [] # Signals of the screen.


## Stands where the game is: it must hear nothing while the screen is open.
class Game extends Control:
	var events := 0
	var sticks := 0 # On the map in the air the game hears the stick, also one that is really plugged in.

	func _unhandled_input(event: InputEvent) -> void:
		if event is InputEventJoypadButton or event is InputEventJoypadMotion:
			sticks += 1
		else:
			events += 1

	func _gui_input(_event: InputEvent) -> void:
		events += 1


func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		push_error(what)


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	if not ResourceLoader.exists(HOME + "screen.gd") or not load(HOME + "screen.gd").can_instantiate():
		check(false, "There is no campaign screen that works")
		finish()
		return
	Look = load(HOME + "look.gd")
	Facts = load(HOME + "facts.gd")
	Ways = load(HOME + "ways.gd")
	Archive.path = "user://test-screen-%d.war" % Time.get_ticks_usec()
	root.size = Vector2i(1600, 900)
	root.add_child(behind)
	behind.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	screen = load(HOME + "screen.gd").new()
	behind.add_child(screen)
	screen.begin.connect(func(skill, type): heard.append(["begin", skill, type]))
	screen.fly.connect(func(flight, seat): heard.append(["fly", flight, seat]))
	screen.save.connect(func(): heard.append(["save"]))
	screen.leave.connect(func(): heard.append(["leave"]))
	await settle()
	check(not screen.visible, "Hidden until somebody opens it")
	for part in [first_page, clock, seats, ground_changes, filters, fog, planning, dragging, briefing, take_off, aloft, keyboard, sizes, after]:
		heard.clear()
		behind.events = 0
		behind.sticks = 0
		await part.call()
		if part not in [first_page, aloft, sizes]:
			check(behind.sticks == 0, "%s: %d events of a stick reached the game" % [part.get_method(), behind.sticks])
		if part != first_page:
			check(behind.events == 0, "%s: %d events reached the game" % [part.get_method(), behind.events])
	Archive.discard()
	finish()


# A script error stops the part that runs, and nobody would ever end the test.
func _process(_delta: float) -> bool:
	if Time.get_ticks_msec() > LONGEST:
		check(false, "No end in sight: look for a script error")
		finish()
	return false


func finish() -> void:
	print("CAMPAIGN SCREEN: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# -- Help -----------------------------------------------------------------------------

func settle(frames := 4) -> void:
	for i in frames:
		await process_frame


func fresh(seed := 7, own := "Falcon", skill := 1) -> War:
	var war := War.new()
	war.begin(skill, own, seed)
	return war


func key(code: Key) -> void:
	for down in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.pressed = down
		root.push_input(event, true)
	await settle(2)


func click(at: Vector2) -> void:
	var move := InputEventMouseMotion.new()
	move.position = at
	move.global_position = at
	root.push_input(move, true)
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = at
		event.global_position = at
		event.pressed = down
		root.push_input(event, true)
	await settle(2)


func press(node: Control) -> void:
	check(node.is_visible_in_tree(), "%s can be seen" % node.name)
	await click(node.get_global_rect().get_center())


## Everything that stands on the screen, drawn or in labels, in one text.
func written() -> String:
	Look.heard = PackedStringArray()
	for node in screen.find_children("*", "CanvasItem", true, false):
		if node.is_visible_in_tree():
			node.queue_redraw()
	await settle(3)
	var out: PackedStringArray = Look.heard
	Look.heard = null
	for node in screen.find_children("*", "Control", true, false):
		if not node.is_visible_in_tree():
			continue
		if node is Label or node is Button:
			out.append(node.text)
		if node.tooltip_text:
			out.append(node.tooltip_text)
	return "\n".join(out)


func ours(war: War, test: Callable) -> Array:
	return war.flights.filter(func(f): return f.side == Theatre.BLUE and test.call(f))


func open_seats(war: War) -> Array:
	return ours(war, func(f): return f.status == Skies.PLANNED and not f.task in Roster.SUPPORT)


# -- The parts ------------------------------------------------------------------------

func first_page() -> void:
	screen.open(null)
	await settle()
	check(screen.visible and screen.page == "start", "Without a war there is a page to begin one")
	var start = screen.start
	check(start.cards.size() == Aircraft.LABELS.size(), "Every aircraft can be chosen")
	for type in Aircraft.LABELS:
		check(ResourceLoader.exists(HOME + "jets/%s.webp" % type.to_lower()), "A picture of the " + type)
	var text: String = await written()
	for type in Aircraft.LABELS:
		check(Aircraft.LABELS[type] in text, "The page names the " + Aircraft.LABELS[type])
	for note in Roster.SKILL_NOTES:
		check(note in text, "And says what each difficulty means")
	check(not start.resume.visible, "Nothing to continue")
	await press(start.skills[2])
	await press(start.cards["Widow"])
	await press(start.go)
	check(heard == [["begin", 2, "Widow"]], "It asks for a war: %s" % [heard])
	check(Archive.store(fresh()), "A war on disk")
	screen.open(null)
	await settle()
	check(start.resume.visible, "Which can be continued")
	await press(start.resume)
	check(screen.page == "campaign" and screen.war != null, "And is")
	Archive.discard()


func clock() -> void:
	var war := fresh()
	screen.open(war)
	await settle()
	check(screen.page == "campaign" and screen.speed == 0, "It opens in pause")
	await settle(10)
	check(war.clock == 0, "And stays there")
	await press(screen.bar.speeds[120])
	var began := Time.get_ticks_msec()
	while war.clock < 60 and Time.get_ticks_msec() - began < 5000:
		await process_frame
	check(screen.speed == 120 and war.clock >= 60, "At 120 the war goes on")
	check(War.stamp(war.clock) in await written() or War.stamp(war.clock - 60) in await written(), "The bar tells the time")
	await press(screen.bar.speeds[0])
	var here := war.clock
	await settle(10)
	check(war.clock == here, "Pause is pause")
	await press(screen.bar.saver)
	await press(screen.bar.menu)
	check(heard == [["save"], ["leave"]], "Save and main menu: %s" % [heard])
	screen.open(war)
	screen.speed = 30
	screen.open(war)
	check(screen.speed == 0, "Opening stops the clock")


func seats() -> void:
	var war := fresh()
	screen.open(war)
	await settle()
	var orders = screen.panel.orders
	var free := open_seats(war)
	var first: Pieces.Flight = free[0]
	var second: Pieces.Flight = free[1]
	orders.show_flight(first.id)
	await settle()
	await click(orders.seat_spot(first.id, 1))
	check(first.seat == 1 and war.mine() == first, "A click takes the seat")
	check(screen.selected == first.id, "And selects the flight")
	orders.show_flight(second.id)
	await settle()
	await click(orders.seat_spot(second.id, 0))
	check(second.seat == 0 and first.seat == -1, "One seat at a time")
	await click(orders.seat_spot(second.id, 0))
	check(second.seat == -1, "A second click leaves it")
	for flight in war.flights:
		var open: bool = Facts.open_seats(war, flight) > 0
		if flight.side == Theatre.RED or flight.type in ["E-2D", "KC-135", "A-50"]:
			check(not open, flight.title + " has no seat for the player")
	check(not Facts.take(war, ours(war, func(f): return f.type == "E-2D")[0], 0), "Nor when asked")
	check(not Facts.take(war, first, first.jets), "There are no more seats than jets")
	war.advance(first.leave - war.clock + 30)
	check(first.status >= Skies.OUT and Facts.open_seats(war, first) == 0 and not Facts.take(war, first, 0), "Who has left cannot be joined")
	screen.refresh()
	check("AI only" in await written(), "The list says so")


# The lists follow the war without being told.
func ground_changes() -> void:
	var war := fresh()
	screen.open(war)
	await settle(8)
	var map = screen.map
	var began := Time.get_ticks_msec()
	while map.fronts == 0 and Time.get_ticks_msec() - began < 5000:
		await process_frame
	check(map.fronts > 0 and not map.front.lines.is_empty(), "The front is on the map")
	check([map.land, map.units, map.names, map.air].all(func(layer): return not layer is Control), "No layer is culled by a box of its own")
	check(map.front.at(Theatre.place("daly").at) < 0, "Daly City is ours")
	war.places[Theatre.index("daly")].side = Theatre.RED
	war.changed += 1
	began = Time.get_ticks_msec()
	while map.front.at(Theatre.place("daly").at) < 0 and Time.get_ticks_msec() - began < 5000:
		await process_frame
	check(map.front.at(Theatre.place("daly").at) > 0, "And moves when a place falls")


func filters() -> void:
	var war := fresh()
	screen.open(war)
	await settle()
	var orders = screen.panel.orders
	var own: Pieces.Squadron = war.squadrons.filter(func(s): return s.own)[0]
	var listed := func() -> Array: return orders.listed().map(func(id): return war.flight(id))
	check(listed.call().size() == ours(war, func(_f): return true).size(), "All of our flights")
	check(listed.call().all(func(f): return f.side == Theatre.BLUE), "And none of theirs")
	await press(orders.filters.own)
	check(not listed.call().is_empty() and listed.call().all(func(f): return f.squadron == own.id), "My squadron")
	await press(orders.filters.open)
	check(not listed.call().is_empty() and listed.call().all(func(f): return Facts.open_seats(war, f) > 0), "Open seats")
	await press(orders.filters.support)
	check(listed.call().size() == 2 and listed.call().all(func(f): return f.task in Roster.SUPPORT), "Support")
	await press(orders.filters.all)
	orders.choose_task(Task.SEAD)
	await settle()
	check(not listed.call().is_empty() and listed.call().all(func(f): return f.task == Task.SEAD), "By task")
	orders.choose_task(-1)
	check(listed.call().size() == ours(war, func(_f): return true).size(), "And all again")
	for tab in ["forces", "diary", "strength", "orders"]:
		await press(screen.panel.tabs[tab])
		check(screen.panel.tab == tab, "The tab " + tab)
	var width: float = screen.map.size.x
	screen.show_panel(false)
	await settle()
	check(screen.map.size.x > width * 1.5 and not screen.panel.is_visible_in_tree(), "Without the panel the map has the room")
	screen.show_panel(true)


# Nothing about what nobody has seen, on any page or any list.
func fog() -> void:
	var war := fresh(11, "Falcon", 2)
	for unit in war.battalions + war.batteries:
		if unit.side == Theatre.RED:
			unit.seen = -INF
			unit.known = 0.0
	# One of each is known, from two hours ago and from another place.
	var tanks: Pieces.Unit = war.battalions.filter(func(u): return u.side == Theatre.RED and u.kind == "Tank")[0]
	var radar: Pieces.Unit = war.batteries.filter(func(b): return b.side == Theatre.RED and b.kind == "Medium")[0]
	war.clock = 7200
	for unit in [tanks, radar]:
		unit.seen = 0.0
		unit.known = 1.0
		unit.seen_at = Vector2(9000, 24000)
	for flight in war.flights: # Titles of packages come from the first morning; they are not under test.
		if flight.side == Theatre.BLUE:
			war.package(flight.package).title = "Order"
	war.tell("A secret of theirs", Theatre.RED)
	war.tell("Common news", -1)
	war.tell("News of ours", Theatre.BLUE)
	var hidden: Array = (war.battalions + war.batteries).filter(func(u): return u.side == Theatre.RED and u != tanks and u != radar)
	var unseen: Array = war.flights.filter(func(f): return f.side == Theatre.RED)
	for flight in unseen:
		flight.seen = -INF
	var works: Array = war.places[Theatre.index("ksfo")].works
	works[0].health = 0.0
	works[1].health = 0.0
	var speaks := func(text: String, where: String) -> void:
		for unit in hidden:
			check(not unit.title in text, "%s gives away %s" % [where, unit.title])
		for flight in unseen:
			check(not flight.title in text, "%s gives away %s" % [where, flight.title])
		for squadron in war.squadrons:
			check(squadron.side == Theatre.BLUE or not squadron.title in text, "%s gives away %s" % [where, squadron.title])
		check(not "A secret of theirs" in text, where + " tells their secrets")
	screen.open(war)
	await settle(8)
	for tab in ["orders", "diary", "strength", "forces"]:
		await press(screen.panel.tabs[tab])
		speaks.call(await written(), "The tab " + tab)
	var forces = screen.panel.forces
	await press(forces.sides[Theatre.RED])
	var text: String = await written()
	speaks.call(text, "The list of the enemy")
	check(tanks.title in text and radar.title in text and "2 h ago" in text, "What is known is listed, with its age")
	await press(screen.panel.tabs.diary)
	text = await written()
	check("Common news" in text and "News of ours" in text, "The diary has the rest")
	var there: Dictionary = {}
	for row in Facts.units(war):
		there[row.id] = row
	check(there.has(tanks.id) and there[tanks.id].at == Vector2(9000, 24000), "Units stand where they were seen")
	check(there[tanks.id].strength == -1, "Nobody can count them after two hours")
	check(hidden.all(func(u): return not there.has(u.id)), "And the unknown nowhere")
	check(Facts.contacts(war).is_empty(), "No flight without a radar")
	unseen[0].status = Skies.OUT
	unseen[0].seen = war.clock - 60
	unseen[0].seen_at = Vector2(4000, 9000)
	unseen[0].at = Vector2(9999, 9999)
	check(Facts.contacts(war).size() == 1 and Facts.contacts(war)[0].at == Vector2(4000, 9000), "One where the radar has it")
	unseen[0].seen = war.clock - 91
	check(Facts.contacts(war).is_empty(), "For a minute and a half")
	check(Facts.airfield(war, Theatre.index("ksfo")).open, "Craters nobody has seen are not known")
	works[0].said = 0.0
	works[1].said = 0.0
	check(not Facts.airfield(war, Theatre.index("ksfo")).open, "Until somebody has")
	screen.plan("work", Theatre.index("ksfo"))
	await settle()
	speaks.call(await written(), "The planning page")


func planning() -> void:
	var war := fresh()
	screen.open(war)
	await settle()
	await press(screen.panel.orders.planner)
	var plan = screen.panel.plan
	check(plan.is_visible_in_tree() and plan.ideas.size() > 5, "There are ideas for a mission")
	check(plan.ideas.all(func(i): return i.what != "work" or war.places[i.target].side == Theatre.RED), "All against the enemy")
	var target := Theatre.index("ksql")
	screen.plan("work", target)
	await settle()
	check(plan.wish.target == target and plan.wish.task == Task.OCA, "An airfield is closed first")
	check(war.squadron(plan.wish.squadron).own, "By the player's own squadron")
	check(plan.points.size() > 2 and plan.points[0].at == war.base_at(war.squadron(plan.wish.squadron).base, 0), "The way there")
	var packages := war.packages.size()
	plan.set_jets(3)
	plan.set_leave(plan.wish.leave + 600)
	var leave: float = plan.wish.leave
	check(war.packages.size() == packages, "Looking orders nothing")
	await settle()
	await press(plan.confirm)
	check(war.packages.size() == packages + 1, "The order")
	var package: Pieces.Package = war.packages[-1]
	var flight: Pieces.Flight = war.flight(package.flights[0])
	check(package.ours and package.task == Task.OCA and flight.jets == 3 and flight.leave >= leave - 1, "As planned")
	check(flight.seat == 0 and screen.selected == flight.id and screen.panel.tab == "orders", "With a seat for its planner")
	# Another target asks for another task.
	var battery: Pieces.Unit = war.batteries.filter(func(b): return b.side == Theatre.RED and b.kind != "Fleet" and Intel.known(war, b) > .3)[0]
	screen.plan("unit", battery.id)
	await settle()
	check(plan.wish.task == Task.SEAD, "A battery is silenced")
	await key(KEY_ESCAPE)
	check(screen.panel.tab == "orders" and screen.page == "campaign", "Esc leaves the plan")
	screen.cancel(package.id)
	check(war.package(package.id) == null, "And an order can be taken back")


func dragging() -> void:
	var war := fresh()
	var own: Pieces.Squadron = war.squadrons.filter(func(s): return s.own)[0]
	var package = Staff.order(war, {"task": Task.STRIKE, "what": "work", "target": Theatre.index("ksql"), "squadron": own.id, "jets": 2,
		"leave": 2400.0, "helpers": [], "ours": true})
	check(package is Pieces.Package, "An order: %s" % [package])
	var flight: Pieces.Flight = war.flight(package.flights[0])
	Facts.take(war, flight, 0)
	screen.open(war)
	screen.select(flight.id)
	await settle()
	var turn := 1
	var on := flight.on
	check(Ways.movable(war, flight, turn) and not Ways.movable(war, flight, 0), "Turns can be moved, the runway cannot")
	var to: Vector2 = flight.route[turn].at + Vector2(-3000, -2500)
	Ways.move(war, flight, turn, to)
	check(flight.route[turn].at == to, "The point moves")
	check(is_equal_approx(flight.on, on), "The time over the target stays")
	check(flight.leave == flight.route[0].time and flight.home == flight.route[-1].time, "The times agree")
	for i in range(1, flight.route.size()):
		var a: Dictionary = flight.route[i - 1]
		var b: Dictionary = flight.route[i]
		var legs: float = a.at.distance_to(b.at) / Roster.CRUISE + (Staff.FORMING if i == 1 else 0.0)
		check(absf(b.time - a.time - a.stay - maxf(5, legs)) < .1, "Leg %d is flown at the speed of the staff" % i)
	Ways.move(war, flight, turn, Vector2(1e6, 1e6))
	check(Theatre.BOUNDS.grow(1).has_point(flight.route[turn].at), "Nobody leaves the theatre")
	var map = screen.map
	var from: Vector2 = map.get_global_rect().position + map.on_map(flight.route[turn].at)
	Ways.move(war, flight, turn, Vector2(12000, 20000))
	map.whole(true)
	screen.refresh()
	await settle()
	from = map.global_position + map.on_map(flight.route[turn].at)
	var was: Vector2 = flight.route[turn].at
	await drag(from, Vector2(40, 20))
	check(flight.route[turn].at.distance_to(was) > 500, "By mouse as well")
	flight.status = Skies.OUT
	check(not Ways.movable(war, flight, turn), "But not once they have left")


func briefing() -> void:
	var war := fresh()
	screen.open(war)
	var flight: Pieces.Flight = open_seats(war).filter(func(f): return f.task in [Task.SEAD, Task.STRIKE, Task.OCA])[0]
	screen.select(flight.id)
	await settle()
	var text: String = await written()
	for word in [flight.title, "Steerpoints", "Weapons", "Threats on the route", "Working with you", War.hour(flight.leave), flight.stores[0][0]]:
		check(word in text, "The strip shows " + word)
	await press(screen.strip.briefing)
	check(screen.page == "briefing", "The briefing")
	text = await written()
	for word in ["Situation", "Target", "Weapons", "Take-off", flight.title, war.base_title(war.squadron(flight.squadron).base)]:
		check(word in text, "It has " + word)
	await key(KEY_ESCAPE)
	check(screen.page == "campaign", "And back")
	screen.brief(flight.id)
	await settle()
	check(screen.page == "briefing", "Also when asked for")


func take_off() -> void:
	var war := fresh()
	screen.open(war)
	await settle()
	await press(screen.bar.runner)
	check(screen.speed == 0 and heard.is_empty(), "Without a seat there is no take-off to run to")
	var flight: Pieces.Flight = open_seats(war).filter(func(f): return f.leave > 60)[0]
	Facts.take(war, flight, 1)
	screen.refresh()
	await press(screen.bar.runner)
	await until(func(): return not heard.is_empty(), 30)
	check(heard == [["fly", flight.id, 1]], "It is time to fly: %s" % [heard])
	check(war.clock <= flight.leave and war.clock > flight.leave - 16 and screen.speed == 0, "The clock stands at the take-off")
	# The same from the briefing.
	heard.clear()
	war = fresh(5)
	flight = open_seats(war).filter(func(f): return f.leave > 60)[0]
	screen.open(war)
	screen.brief(flight.id)
	await settle()
	await press(screen.briefing.flying)
	check(flight.seat == 0, "Who flies has a seat")
	await until(func(): return not heard.is_empty(), 30)
	check(heard == [["fly", flight.id, 0]], "And flies: %s" % [heard])
	# With the clock at any other speed it stops there too, and asks.
	heard.clear()
	war = fresh(6)
	flight = open_seats(war).filter(func(f): return f.leave > 60)[0]
	Facts.take(war, flight, 0)
	war.run(flight.leave - war.clock - 30)
	screen.open(war)
	screen.speed = 120
	await until(func(): return screen.speed == 0, 30)
	check(war.clock <= flight.leave and heard.is_empty(), "The clock stops at the take-off by itself")
	check(screen.ready_box.is_visible_in_tree(), "And asks")
	await press(screen.ready_box.go)
	check(heard == [["fly", flight.id, 0]], "Then flies: %s" % [heard])


## The map in the air: the way ahead can be changed, and nothing else.
func aloft() -> void:
	var war := fresh()
	var own: Pieces.Squadron = war.squadrons.filter(func(s): return s.own)[0]
	var package = Staff.order(war, {"task": Task.STRIKE, "what": "work", "target": Theatre.index("ksql"), "squadron": own.id, "jets": 2,
		"leave": 2400.0, "helpers": [], "ours": true})
	var flight: Pieces.Flight = war.flight(package.flights[0])
	Facts.take(war, flight, 0)
	war.run(2400.0 - war.clock)
	flight.live = true
	Skies.depart(war, flight)
	var goal := flight.route.find_custom(func(p): return p.name == "Target")
	flight.route.insert(1, flight.route[0].duplicate())
	flight.route[1].name = "Turn"
	flight.route[1].at = flight.route[0].at.lerp(flight.route[goal + 1].at, .5) + Vector2(2500, 0)
	goal += 1
	var leg := goal - 1
	flight.route[leg].at = flight.route[1].at.lerp(flight.route[goal].at, .5) + Vector2(-3000, 0)
	var at: Vector2 = flight.route[1].at + Vector2(900, 600)
	var to := []
	var back := []
	var hear := func(point: int) -> void: to.append(point)
	var gone := func() -> void: back.append(1)
	screen.steered.connect(hear)
	screen.returned.connect(gone)
	screen.look(war, flight, at, .5, leg, KEY_K)
	await settle()
	var page = screen.aloft
	var map = page.map
	var clock := war.clock
	check(screen.visible and screen.page == "flight" and page.is_visible_in_tree() and not screen.map.is_visible_in_tree(), "A page of its own")
	check(root.get_visible_rect().encloses(page.get_global_rect()) and page.size == screen.size, "All of the window")
	check(map.on_map(at).distance_to(map.air.marks[flight.id].position + map.board.position) < 2, "The jet is where the pilot is")
	check(map.air.marks[flight.id].heading == .5 and map.air.marks[flight.id].color == Look.AMBER, "And heads where it heads")
	var room := Rect2(Vector2.ZERO, map.size)
	for point in flight.route.slice(leg) + [{"at": at}]:
		check(room.has_point(map.on_map(point.at)), "The way ahead is in view")
	var text := await written()
	for words in [flight.title, "Next: %d %s" % [leg + 1, flight.route[leg].name], "K or Esc", Facts.miles(at.distance_to(flight.route[leg].at)), War.stamp(clock)]:
		check(words in text, "It says: " + words)
	check(flight.route[0].at == flight.route[-1].at and War.hour(flight.home) in text and not War.hour(flight.route[0].time) in text, "The field shows the landing and no longer the take-off")
	var spot := func(i: int) -> Vector2: return map.global_position + map.on_map(flight.route[i].at)
	await click(spot.call(goal))
	check(to == [goal] and map.leg == goal, "A click makes a point the next one: %s" % [to])
	await click(spot.call(leg))
	check(to == [goal, leg] and map.leg == leg, "And back: %s" % [to])
	await key(KEY_TAB)
	check(to.back() == goal, "Tab as well")
	await click(spot.call(leg))
	var was: Vector2 = flight.route[leg].at
	var times: Array = flight.route.map(func(p): return p.time)
	await drag(spot.call(leg), Vector2(40, 20))
	check(flight.route[leg].at.distance_to(was + Vector2(40, 20) * map.metres) < map.metres * 2, "A point ahead can be dragged")
	check(to.size() == 4 and map.leg == leg, "Which does not choose another: %s" % [to])
	check(flight.route[goal].time == times[goal] and flight.on == times[goal], "The time over the target stays")
	check(flight.route.slice(0, leg).map(func(p): return p.time) == times.slice(0, leg), "So do the times gone by")
	check(flight.route[leg].time != times[leg] and flight.home == flight.route[-1].time, "The others follow")
	for i in [1, goal, flight.route.size() - 1]:
		was = flight.route[i].at
		await drag(spot.call(i), Vector2(30, 30))
		check(flight.route[i].at == was, "Point %d stays" % i)
		page.show_way()
		await settle()
	page.pick(flight.route.size() - 1) # Far behind the target: nothing amber is left but the way there.
	await settle()
	page.pick(leg)
	for code in [KEY_SPACE, KEY_R, KEY_0, KEY_5, KEY_ENTER, KEY_M]:
		await key(code)
	check(war.clock == clock and screen.speed == 0 and screen.page == "flight" and heard.is_empty() and back.is_empty(), "The war stands still")
	await press(page.back)
	await key(KEY_K)
	await key(KEY_ESCAPE)
	check(back.size() == 3, "Three ways back: %d" % back.size())
	check(behind.events == 0, "The game hears nothing of it")
	var sticks := behind.sticks
	var pad := InputEventJoypadButton.new()
	pad.button_index = JOY_BUTTON_A
	pad.pressed = true
	root.push_input(pad, true)
	check(behind.sticks > sticks and behind.events == 0, "But the stick, for it may hold the key of the map")
	screen.hear(KEY_M)
	check(back.size() == 4, "Which brings the pilot back too")
	screen.steered.disconnect(hear)
	screen.returned.disconnect(gone)
	flight.live = false
	screen.open(war)
	await settle()
	check(not page.visible and screen.page == "campaign", "After the flight everything is as before")


func drag(from: Vector2, by: Vector2) -> void:
	for step in [[from, true], [from + by * .7, null], [from + by, null], [from + by, false]]:
		var event: InputEventMouse = InputEventMouseMotion.new() if step[1] == null else InputEventMouseButton.new()
		if step[1] != null:
			event.button_index = MOUSE_BUTTON_LEFT
			event.pressed = step[1]
		else:
			event.button_mask = MOUSE_BUTTON_MASK_LEFT
		event.position = step[0]
		event.global_position = step[0]
		root.push_input(event, true)
		await settle(1)


func until(done: Callable, seconds: float) -> void:
	var began := Time.get_ticks_msec()
	while not done.call() and Time.get_ticks_msec() - began < seconds * 1000:
		await process_frame


func keyboard() -> void:
	var war := fresh()
	screen.open(war)
	await settle()
	for row in [[KEY_2, 1], [KEY_3, 5], [KEY_4, 30], [KEY_5, 120], [KEY_1, 0], [KEY_4, 30], [KEY_SPACE, 0], [KEY_SPACE, 30], [KEY_SPACE, 0]]:
		await key(row[0])
		check(screen.speed == row[1], "Speed %d, not %d" % [row[1], screen.speed])
	for tab in ["forces", "diary", "strength", "orders"]:
		await key(KEY_TAB)
		check(screen.panel.tab == tab, "Tab goes to " + tab)
		var lit: Array = screen.panel.tabs.keys().filter(func(id): return screen.panel.tabs[id].button_pressed)
		check(lit == [tab], "One tab is lit: %s" % [lit])
	var list: Array = screen.panel.orders.listed()
	screen.select(list[0])
	await key(KEY_DOWN)
	check(screen.selected == list[1], "Down the list")
	await key(KEY_UP)
	check(screen.selected == list[0], "And up")
	var tanker: Pieces.Flight = ours(war, func(f): return f.task in Roster.SUPPORT)[0]
	screen.select(tanker.id)
	await key(KEY_ENTER)
	check(screen.page == "campaign", "No briefing for what only the AI flies")
	screen.select(open_seats(war)[0].id)
	await key(KEY_ENTER)
	check(screen.page == "briefing", "Enter opens the briefing")
	await key(KEY_ESCAPE)
	await key(KEY_F2)
	await key(KEY_W)
	check(screen.page == "campaign" and heard.is_empty(), "Back on the map")
	await key(KEY_ESCAPE)
	check(heard == [["leave"]], "Esc leaves")
	for button in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		var wheel := InputEventMouseButton.new()
		wheel.button_index = button
		wheel.pressed = true
		wheel.position = screen.map.get_global_rect().get_center()
		wheel.global_position = wheel.position
		var before: float = screen.map.aim
		root.push_input(wheel, true)
		check((screen.map.aim < before) == (button == MOUSE_BUTTON_WHEEL_UP), "The wheel changes the scale")
	var pad := InputEventJoypadButton.new()
	pad.button_index = JOY_BUTTON_A
	pad.pressed = true
	root.push_input(pad, true)


# Nothing sticks out or lies upon its neighbour in any window.
func sizes() -> void:
	var war := fresh()
	for size in [Vector2i(1600, 900), Vector2i(1600, 1200), Vector2i(2100, 900)]:
		root.size = size
		screen.open(war)
		await settle()
		var room: Rect2 = screen.get_global_rect()
		check(room.size.is_equal_approx(Vector2(size)), "The screen fills %s" % size)
		var parts := [screen.bar, screen.map, screen.panel, screen.strip]
		for i in parts.size():
			var here: Rect2 = parts[i].get_global_rect()
			check(room.grow(1).encloses(here) and here.size.x > 200 and here.size.y > 40, "Part %d fits into %s: %s" % [i, size, here])
			for j in i:
				check(not here.grow(-2).intersects(parts[j].get_global_rect()), "Parts %d and %d share no room in %s" % [i, j, size])
		for page in ["start", "flight", "briefing"]:
			if page == "start":
				screen.open(null)
			elif page == "flight":
				screen.look(war, open_seats(war)[0], Vector2.ZERO, 0, 1, KEY_M)
			else:
				screen.open(war)
				screen.brief(open_seats(war)[0].id)
			await settle()
			for button in screen.find_children("*", "BaseButton", true, false):
				if button.is_visible_in_tree():
					check(room.grow(1).encloses(button.get_global_rect()), "%s of %s fits into %s" % [button.name, page, size])
	root.size = Vector2i(1600, 900)
	await settle()


func after() -> void:
	var war := fresh()
	war.advance(4000)
	screen.open(war)
	screen.debrief({"flight": "Badger 1", "task": "Strike on San Carlos", "outcome": "Landed at NAS Alameda", "grade": 2,
		"rows": [["Aircraft shot down", "2"], ["Hits on the target", "3"]],
		"log": [{"time": 3000.0, "text": "Take-off from NAS Alameda"}, {"time": 3200.0, "text": "Bombs on the runway"}], "note": "Well flown."})
	await settle()
	var text: String = await written()
	check(screen.page == "debrief", "The debriefing")
	for word in ["Badger 1", "Strike on San Carlos", "Landed at NAS Alameda", "Aircraft shot down", "Hits on the target", "Bombs on the runway",
			"Well flown.", War.hour(3200)]:
		check(word in text, "It tells of " + word)
	await press(screen.debriefing.onward)
	check(screen.page == "campaign", "And back to the war")
	for end in [War.VICTORY, War.DEFEAT]:
		war.over = end
		screen.open(war)
		await settle()
		check(screen.page == "end", "The war is over")
		text = await written()
		check(("Victory" in text) == (end == War.VICTORY) and ("Defeat" in text) == (end == War.DEFEAT), "And everybody knows how")
	await press(screen.ending.again)
	check(screen.page == "start", "A new campaign")
	screen.debrief({"flight": "Badger 1", "outcome": "Lost", "grade": 0})
	check(screen.page == "debrief", "A short report is enough")
