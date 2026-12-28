extends SceneTree
## A mountain hides aircraft: from the radars and the missiles of the war, from the staff
## that plans the routes, and in the words of the briefing. A wall across the Bay stands in
## for one here. Cities without mountains know nothing of all this.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Grounds := preload("res://flight/campaign/grounds.gd")
const Intel := preload("res://flight/campaign/intel.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Staff := preload("res://flight/campaign/staff.gd")
const SIDE := 250.0
const TOP := 900
var failed := false
var facts: GDScript
var middle: Vector2 # Of the wall, which runs from north to south.


func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		push_error(what)


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	facts = load("res://flight/campaign/screen/facts.gd")
	Theatre.use("bay")
	middle = Theatre.BOUNDS.get_center()
	flat()
	raise()
	ground()
	sight()
	lowest()
	radars()
	missiles()
	routes()
	words()
	Grounds._data.erase("hills")
	Theatre.plan.mountains = false
	flat()
	print("CAMPAIGN MOUNTAINS: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# A wall of 750 by 12,000 metres on a plain of 20 metres.
func raise() -> void:
	var wide := ceili(Theatre.BOUNDS.size.x / SIDE)
	var tall := ceili(Theatre.BOUNDS.size.y / SIDE)
	var high := PackedByteArray()
	high.resize(wide * tall)
	for y in tall:
		for x in wide:
			var at := Theatre.BOUNDS.position + (Vector2(x, y) + Vector2(.5, .5)) * SIDE - middle
			high[y * wide + x] = int(TOP / Grounds.STEP) if absf(at.x) < 375 and absf(at.y) < 6000 else int(20 / Grounds.STEP)
	Theatre.plan.mountains = true
	Grounds.ground(middle)
	Grounds._data.hills = {"side": SIDE, "wide": wide, "high": high, "mean": high.duplicate()}


# One battery of theirs and one flight of ours on the way, nothing else.
func scene(kind: String, battery_at: Vector2, flight_at: Vector2, height: float) -> Array:
	var war := War.new()
	war.begin(2, "Falcon", 5)
	war.advance(3600)
	war.battalions.clear()
	var battery: Pieces.Battery = war.batteries.filter(func(b): return b.side == Theatre.RED and b.kind == kind)[0]
	war.batteries.assign([battery])
	battery.spot = battery_at
	battery.seen = war.clock
	battery.seen_at = battery_at
	battery.known = 1.0
	var flight: Pieces.Flight = war.flights.filter(func(f): return f.side == Theatre.BLUE and f.task not in Roster.SUPPORT)[0]
	war.flights.assign([flight])
	for i in Theatre.PLACES.size(): # No radar site disturbs.
		if Theatre.PLACES[i].kind == Theatre.Kind.RADAR:
			war.places[i].side = Theatre.BLUE
	flight.task = Roster.Task.STRIKE
	flight.type = "Falcon"
	flight.jets = 4
	flight.full = 4
	flight.status = Skies.OUT
	flight.at = flight_at
	flight.height = height
	return [war, battery, flight]


func flat() -> void:
	check(Grounds.ground(middle) == 0 and Grounds.ridge(middle, middle + Vector2(5000, 0)) == 0, "No mountains in the Bay")
	check(not Grounds.hidden(Vector3(middle.x - 3000, 6, middle.y), Vector3(middle.x + 3000, 130, middle.y)), "Nothing hides in the Bay")
	check(Grounds.sight(Vector3(middle.x - 3000, 6, middle.y), middle) == 0 and Grounds.view(Vector3(middle.x, 6, middle.y), 0, 8000, 130) == 8000, "Radars see all of it")


func ground() -> void:
	check(is_equal_approx(Grounds.ground(middle), TOP), "The top: %s" % Grounds.ground(middle))
	check(is_equal_approx(Grounds.ground(middle + Vector2(4000, 0)), 20), "The plain: %s" % Grounds.ground(middle + Vector2(4000, 0)))
	check(is_equal_approx(Grounds.ridge(middle - Vector2(4000, 0), middle + Vector2(4000, 0)), TOP), "Over the wall")
	check(is_equal_approx(Grounds.ridge(middle + Vector2(4000, -3000), middle + Vector2(4000, 3000)), 20), "Along the plain")
	check(Grounds.ground(Theatre.BOUNDS.position - Vector2(9000, 9000)) >= 0, "Beyond the map")


func sight() -> void:
	var eye := Vector3(middle.x - 3000, 26, middle.y)
	check(Grounds.hidden(eye, Vector3(middle.x + 3000, 130, middle.y)), "Low behind the wall")
	check(Grounds.hidden(eye, Vector3(middle.x + 3000, 1200, middle.y)), "Even at 1,200 m so near behind it")
	check(not Grounds.hidden(eye, Vector3(middle.x + 3000, 2400, middle.y)), "High above it")
	check(not Grounds.hidden(eye, Vector3(middle.x - 1000, 130, middle.y)), "On the same side")
	check(not Grounds.hidden(eye, Vector3(middle.x - 3000, 130, middle.y + 9000)), "Past the end of it")
	check(not Grounds.hidden(Vector3(middle.x - 3000, 1250, middle.y), Vector3(middle.x + 3000, 1100, middle.y)), "Between two high ones")


## The lowest height that a radar sees over a point, as the briefing draws it, and how far it
## sees low flyers in one direction, as the map does.
func lowest() -> void:
	var eye := Vector3(middle.x - 3000, 26, middle.y)
	for x: float in [-1000, 0, 1500, 3000, 6000]:
		var at := Vector2(middle.x + x, middle.y + 200)
		var low := Grounds.sight(eye, at)
		check(low >= Grounds.ground(at) and (x < 0) == (low < 100), "Seen from %d m at %d" % [low, x])
		check((x < 0 or Grounds.hidden(eye, Vector3(at.x, low - 5, at.y))) and not Grounds.hidden(eye, Vector3(at.x, low + 5, at.y)), "The edge of the shadow at %d" % x)
	check(absf(Grounds.view(eye, 0, 14000, 130) - 3000) < 500, "As far as the wall: %d" % Grounds.view(eye, 0, 14000, 130))
	check(Grounds.view(eye, PI, 9000, 130) == 9000, "The other way as far as it reaches")
	check(Grounds.view(eye, 0, 14000, 6000) == 14000, "High flyers behind the wall as well")


func radars() -> void:
	for behind: bool in [true, false]:
		var side := 1 if behind else -1
		var all := scene("Medium", middle - Vector2(4500, 0), middle + Vector2(side * 1500, 0), 130.0)
		check(Skies.watched(all[0], Theatre.RED, all[2].at, 130.0, 0.0) != behind, "Seen by the battery, behind the wall: %s" % behind)
	# The radar site that is nearest to the wall looks at it.
	var sites := range(Theatre.PLACES.size()).filter(func(i): return Theatre.PLACES[i].kind == Theatre.Kind.RADAR)
	sites.sort_custom(func(a, b): return Theatre.PLACES[a].at.distance_to(middle) < Theatre.PLACES[b].at.distance_to(middle))
	var site: Vector2 = Theatre.PLACES[sites[0]].at
	for behind: bool in [true, false]:
		var at := middle + (middle - site).normalized() * (1500 if behind else -1500)
		var all := scene("Medium", middle - Vector2(4500, 0), at, 300.0)
		all[0].batteries.clear()
		all[0].places[sites[0]].side = Theatre.RED
		check(Skies.watched(all[0], Theatre.RED, at, 300.0, 0.0) != behind, "Seen by the radar site, behind the wall: %s" % behind)


func missiles() -> void:
	for behind: bool in [true, false]:
		var side := 1 if behind else -1
		var all := scene("Medium", middle - Vector2(4500, 0), middle + Vector2(side * 1500, 0), 130.0)
		var battery: Pieces.Battery = all[1]
		var full := battery.rounds
		for i in 10:
			Skies._missiles(all[0])
		check((battery.rounds == full) == behind, "Ten looks, behind the wall: %s, missiles left: %d of %d" % [behind, battery.rounds, full])


# From the north end of the wall to its south end, with a battery in the west.
func routes() -> void:
	var all := scene("Long", middle - Vector2(3500, 0), middle, 130.0)
	var from := middle + Vector2(-300, -9000)
	var to := middle + Vector2(-300, 9000)
	var way := Staff.route(all[0], Theatre.BLUE, from, to, 130.0)
	var east := 0.0
	var west := 0.0
	for i in way.size() - 1:
		for k in 40:
			var p := way[i].lerp(way[i + 1], (k + .5) / 40)
			if absf(p.y - middle.y) < 5000:
				if p.x > middle.x + 375:
					east += way[i].distance_to(way[i + 1]) / 40
				else:
					west += way[i].distance_to(way[i + 1]) / 40
	check(east > 8000 and west < 1500, "Behind the wall: %d m, in front of it or over it: %d m, %s" % [east, west, way])
	var points := Staff._points(all[0], Theatre.BLUE, Roster.Task.STRIKE, middle + Vector2(-5000, 0), middle + Vector2(5000, 0))
	for i in points.size() - 1:
		var least: float = Grounds.ridge(points[i].at, points[i + 1].at)
		var low: float = minf(points[i].height if i else INF, points[i + 1].height if i < points.size() - 2 else INF)
		check(least < 100 or low >= least + 60, "Leg %d at %d m over ground of %d m" % [i, low, least])


func words() -> void:
	var all := scene("Long", middle - Vector2(4500, 0), middle, 130.0)
	var route := func(x: float) -> Array: return [Staff.point("Take-off", middle + Vector2(x, -5000), 0.0), Staff.point("Turn 1", middle + Vector2(x, -4000), 130.0),
		Staff.point("Target", middle + Vector2(x, 4000), 130.0)]
	var safe: Array = facts.threats(all[0], route.call(3000))
	check(safe.size() == 1 and "the mountains hide you" in safe[0].words and safe[0].low, "Behind the wall: %s" % [safe])
	var open: Array = facts.threats(all[0], route.call(-3000))
	check(open.size() == 1 and "inside its reach" in open[0].words and not open[0].low, "In front of it: %s" % [open])
	var seen: Array = Intel.threats(all[0], Theatre.BLUE, route.call(3000))
	check(seen.is_empty(), "The staff need not mind it: %s" % [seen])
