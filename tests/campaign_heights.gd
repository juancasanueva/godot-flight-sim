extends SceneTree
## How high the ways of the war are: turns that the player drags over a mountain or a tower, the
## way as the briefing draws it, tracks beside a mountain. And a war over New Year.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Staff := preload("res://flight/campaign/staff.gd")
const Archive := preload("res://flight/campaign/archive.gd")
const Task := Roster.Task
const TOP := Vector2(-12350, 2150) # Of Table Mountain.
const FIELD := 2500.0 # Metres around a runway where a jet may be low.
var failed := false
var Ways: GDScript
var Facts: GDScript


func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		push_error(what)


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	Ways = load("res://flight/campaign/screen/ways.gd")
	Facts = load("res://flight/campaign/screen/facts.gd")
	Theatre.use("cape")
	dragged()
	anywhere()
	turned()
	drawn()
	waiting()
	new_year()
	await planned()
	towers()
	print("CAMPAIGN HEIGHTS: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func ordered(war: War, target: String, helpers := []) -> Pieces.Flight:
	war.advance(1800)
	var squadron: Pieces.Squadron = war.squadrons.filter(func(s): return (s.side == Theatre.BLUE and Roster.fitness(s.type, Task.STRIKE) > .5
		and war.open_field(s.base)))[0]
	squadron.ready = 12
	var made = Staff.order(war, {"task": Task.STRIKE, "what": "work", "target": Theatre.index(target), "squadron": squadron.id, "jets": 2,
		"leave": war.clock + 1200, "helpers": helpers, "ours": true})
	check(made is Pieces.Package, "An order: %s" % [made])
	return war.flight(made.flights[0])


func fresh(own := "Falcon") -> War:
	var war := War.new()
	war.begin(1, own, 5)
	return war


# Metres that a flight gets below the ground, away from its runway.
func under(flight: Pieces.Flight) -> float:
	var out := 0.0
	for t in range(flight.route[0].time, flight.route[-1].time, 2):
		var p := Skies.where(flight, t)
		var at := Vector2(p.x, p.z)
		if at.distance_to(flight.route[0].at) > FIELD:
			out = maxf(out, Grounds.ground(at) - p.y)
	return out


# Nobody flies into a mountain, wherever the player puts a turn, on the ground or in the air.
func dragged() -> void:
	var war := fresh()
	var flight := ordered(war, "young")
	check(Ways.movable(war, flight, 1), "The first turn can be dragged")
	var before := flight.route.duplicate(true)
	Ways.move(war, flight, 1, TOP)
	check(under(flight) == 0 and flight.route[1].height > Grounds.ground(TOP), "%d m inside Table Mountain after a turn was dragged there" % under(flight))
	Ways.move(war, flight, 1, before[1].at)
	for i in before.size():
		check(flight.route[i].at == before[i].at and flight.route[i].height == before[i].height, "Back down where the ground is low, point %d" % i)
	var home := Staff.point("Way home", flight.route[-2].at.lerp(flight.route[-1].at, .5), 130.0)
	flight.route.insert(flight.route.size() - 1, home)
	Ways.time(flight.route, flight.on)
	var leg := flight.route.size() - 2
	var past := flight.route.slice(0, leg).duplicate(true)
	Ways.bend(flight, leg, TOP, leg)
	check(flight.route[leg].at == TOP and flight.route[leg].height > Grounds.ground(TOP), "In the air as well")
	check(flight.route.slice(0, leg) == past, "What is behind stays as it was")


func anywhere() -> void:
	var war := fresh()
	war.advance(1800)
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	var turn := Vector2(-23700, -15300)
	for n in 480:
		var home: Vector2 = Theatre.place(["fayp", "wing", "fact", "young"][n % 4]).at
		var flight := Pieces.Flight.new()
		flight.route = Staff._points(war, Theatre.BLUE, [Task.STRIKE, Task.CAS, Task.RECON][n % 3], home, Theatre.PLACES[rng.randi() % Theatre.PLACES.size()].at)
		for i in flight.route.size():
			if Ways.turn(flight.route, i) and rng.randf() < .5:
				Ways.put(flight.route, i, Vector2(rng.randf_range(-23000, 23000), rng.randf_range(-23000, 23000)))
		if n < 4: # From the edge of the map the way down is long, and goes beside the mountain.
			flight.route = [Staff.point("Take-off", home, 0.0), Staff.point("Target", home + Vector2(9000, 0), 350.0),
				Staff.point("Way home", home, 130.0), Staff.point("Landing", home, 0.0)]
			Ways.put(flight.route, 2, turn)
		Ways.time(flight.route, 4000)
		if under(flight) > 0:
			check(false, "%d m under the ground: %s" % [under(flight), flight.route.map(func(p): return [p.name, p.at, p.height])])
			return


# Whoever turns home at any place gets there above the ground.
func turned() -> void:
	var war := fresh()
	war.advance(1800)
	var rng := RandomNumberGenerator.new()
	rng.seed = 6
	var squadron: Pieces.Squadron = war.squadrons[0]
	for n in 400:
		var flight := Pieces.Flight.new()
		flight.squadron = squadron.id
		squadron.base = Theatre.index(["fayp", "wing", "fact", "young"][n % 4])
		flight.at = Vector2(rng.randf_range(-23000, 23000), rng.randf_range(-23000, 23000))
		flight.height = Grounds.ground(flight.at) + 130
		Skies.turn_home(war, flight)
		var home: Vector2 = flight.route[-1].at
		for t in range(flight.route[0].time + 1, flight.home, 2):
			var p := Skies.where(flight, t)
			var at := Vector2(p.x, p.z)
			if at.distance_to(home) > FIELD and p.y < Grounds.ground(at):
				check(false, "Home from %s to %s, %d m under the ground" % [flight.route[0].at, home, Grounds.ground(at) - p.y])
				return


# The briefing shows the ground under the way, so its line has to be the way that is flown.
func drawn() -> void:
	var war := fresh()
	var all := 0
	for flight in war.flights:
		if flight.side != Theatre.BLUE:
			continue
		all += 1
		for p in Facts.profile(flight.route):
			if p.at.distance_to(flight.route[0].at) > FIELD and p.height < Grounds.ground(p.at):
				check(false, "%s is drawn through a mountain near %s" % [flight.title, Theatre.name_near(p.at)])
				break
	check(all > 5, "Flights to look at")
	var flight: Pieces.Flight = war.flights.filter(func(f): return f.side == Theatre.BLUE and f.stay == 0)[0]
	var legs: Array = Facts.profile(flight.route)
	var goal := 0
	for i in legs.size():
		if legs[i].point > 0:
			goal = legs[i].point
			continue
		if legs[i].point == 0:
			continue
		var a: Dictionary = flight.route[goal]
		var b: Dictionary = flight.route[goal + 1]
		var w: float = a.at.distance_to(legs[i].at) / a.at.distance_to(b.at)
		var there := Skies.where(flight, lerpf(a.time + a.stay, b.time, w))
		check(absf(there.y - legs[i].height) < 3, "Drawn at %d m, flown at %d m" % [legs[i].height, there.y])


# Helpers that wait beside the target fly their track above the slopes.
func waiting() -> void:
	var war := fresh()
	war.places[Theatre.index("camps")].side = Theatre.RED
	var flight := ordered(war, "camps", [Task.SEAD, Task.ESCORT])
	var package := war.package(flight.package)
	check(package.flights.size() == 3, "With both helpers")
	for id in package.flights:
		check(under(war.flight(id)) == 0, "%s waits %d m inside the mountain" % [war.flight(id).title, under(war.flight(id))])


# A turn dragged on the plan is ordered as high as it was planned.
func planned() -> void:
	Archive.path = "user://test-heights-%d.war" % Time.get_ticks_usec()
	root.size = Vector2i(1600, 900)
	var screen = load("res://flight/campaign/screen/screen.gd").new()
	root.add_child(screen)
	var war := fresh()
	war.advance(1800)
	screen.open(war)
	screen.plan("work", Theatre.index("young"))
	for i in 4:
		await process_frame
	var plan = screen.panel.plan
	var from: Vector2 = plan.points[1].at
	var low: float = plan.points[1].height
	plan.drag(1, TOP)
	check(plan.points[1].height > Grounds.ground(TOP), "The plan climbs over the mountain")
	plan.drag(1, from)
	check(plan.points[1].height == low, "And comes down behind it")
	plan.drag(1, TOP)
	plan.dropped()
	var points: Array = plan.points.duplicate(true)
	plan.confirm.pressed.emit()
	var flight: Pieces.Flight = war.flight(war.packages[-1].flights[0])
	check(war.packages[-1].ours and flight.route.size() == points.size() and flight.route[1].at == TOP, "The order takes the turn")
	for i in points.size():
		check(flight.route[i].height == points[i].height, "Point %d is ordered at %d m and planned at %d m" % [i, flight.route[i].height, points[i].height])
	check(under(flight) == 0, "The order leads through the mountain")
	screen.queue_free()
	await process_frame # It must be gone before the city changes: its last drawing would look for places of the old one.


# The same over the towers of New York. In the Bay nothing asks for more height.
func towers() -> void:
	Theatre.use("york")
	var war := fresh()
	var flight := ordered(war, "klga")
	var midtown := Vector2.ZERO
	for x in range(-8000, 8000, 400):
		for y in range(-8000, 8000, 400):
			if Grounds.roof(Vector2(x, y), Vector2(x, y)) > Grounds.roof(midtown, midtown):
				midtown = Vector2(x, y)
	check(Grounds.roof(midtown, midtown) > 300, "Towers in New York")
	Ways.move(war, flight, 1, midtown)
	check(flight.route[1].height > Grounds.roof(midtown, midtown), "Through the towers at %d m" % flight.route[1].height)
	Theatre.use("bay")
	war = fresh()
	flight = ordered(war, "ksql")
	var was: float = flight.route[1].height
	Ways.move(war, flight, 1, flight.route[1].at + Vector2(-3000, -2500))
	check(flight.route[1].height == was and not flight.route.any(func(p): return p.has("meant")), "In the Bay the height stays")


# The calendar goes on after December, and in February.
func new_year() -> void:
	var midnight := 86400 - War.DAWN
	check(War.stamp(midnight + 86400 * 10 - 60) == "31 Dec 2359" and War.stamp(midnight + 86400 * 10) == "1 Jan 0000", "New Year")
	check(War.day(midnight + 86400 * 10) == "1 January", "In the diary: %s" % War.day(midnight + 86400 * 10))
	var date := Theatre.plan.date
	for row in [["2027-02-27", "1 Mar 0000"], ["2028-02-27", "29 Feb 0000"]]:
		Theatre.plan.date = row[0]
		check(War.stamp(midnight + 86400) == row[1], "Two days after %s: %s" % [row[0], War.stamp(midnight + 86400)])
	Theatre.plan.date = date
