extends SceneTree
## The realistic flight model on its own: what each jet can do, how it stalls, and how it
## gets off the ground and back.
const Motion := preload("res://flight/motion.gd")
const Envelope := preload("res://flight/airframe/envelope.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Runway := preload("res://flight/runway.gd")
const Deck := preload("res://flight/deck.gd")
const DT := 1.0 / 60
var failed := false


func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		printerr("FAIL: ", what)


func near(value: float, wanted: float, margin: float) -> bool:
	return absf(value - wanted) <= margin


func make(model: String, height: float, speed := 160.0) -> Motion:
	var plane := Motion.new()
	plane.fly(model)
	plane.spawn(Vector3(0, height, 0), 0)
	plane.speed = speed
	plane.aero.settle(plane)
	return plane


# Flies with a stick held, or with the jet levelling itself.
func fly(plane: Motion, seconds: float, stick := Vector3.ZERO, lever := 0.0, free := true, watch := Callable(), dt := DT) -> void:
	for i in roundi(seconds / dt):
		plane.step(dt, plane.select_controls(Vector3.ZERO, stick, free), lever)
		if watch:
			watch.call()


func _init() -> void:
	arcade()
	for model: String in Aircraft.PATHS:
		check(Envelope.TABLE.has(model), "%s has its own figures" % model)
		var jet: Envelope = Envelope.of(model)
		steady(model)
		speeds(model, jet)
		ceiling(model, jet)
		limits(model, jet)
		stall(model, jet)
		runway(model, jet)
		carrier(model)
	character()
	blackout()
	ticks()
	switching()
	print("Flight model: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func arcade() -> void:
	var plane := Motion.new()
	plane.spawn(Vector3(0, 1000, 0), 0)
	fly(plane, 5)
	check(plane.aero == null and plane.speed == 160 and plane.position.y == 1000, "arcade cruise without a model attached")
	check(plane.indicated == plane.speed, "arcade gauges show the speed itself")


func steady(model: String) -> void:
	var plane := make(model, 1000)
	fly(plane, 20)
	check(near(plane.position.y, 1000, 3) and near(plane.speed, 160, 2) and absf(plane.roll) < .001, "%s cruises hands off" % model)
	check(plane.aero.alpha > .01 and near(plane.aero.load, 1, .02), "%s holds its nose above its path" % model)
	check(plane.throttle > .2 and plane.throttle < .6, "%s cruises on part power, %.2f" % [model, plane.throttle])


func speeds(model: String, jet: Envelope) -> void:
	# Close to the top speed and at full power, the jet settles there from either side.
	for height in [0.0, Envelope.HIGH if jet.high > 1 else 6000.0]:
		var mach := jet.low if height == 0 else jet.high
		var sound := Envelope.Air.sound(height)
		check(jet.surplus(mach * .97 * sound, height, 1) > 0, "%s still accelerates below Mach %.2f at %d m" % [model, mach, height])
		check(jet.surplus(mach * 1.03 * sound, height, 1) < 0, "%s goes no faster than Mach %.2f at %d m" % [model, mach, height])
	var plane := make(model, 300, jet.low * 300)
	plane.throttle = 1
	fly(plane, 45, Vector3.ZERO, 1, false)
	check(near(plane.aero.mach, jet.low, .05), "%s reaches Mach %.2f low down, %.2f" % [model, jet.low, plane.aero.mach])
	check(near(plane.position.y, 300, 60), "%s levels itself at speed, %.0f m" % [model, plane.position.y])


func climb_rate(jet: Envelope, height: float) -> float:
	var best := -INF
	var sound := Envelope.Air.sound(height)
	for i in range(15, 230, 3):
		if jet.load_at(i * .01 * sound, height) >= 1:
			best = maxf(best, jet.surplus(i * .01 * sound, height, 1) * i * .01 * sound / 9.81)
	return best


func ceiling(model: String, jet: Envelope) -> void:
	check(climb_rate(jet, jet.ceiling * .88) > 1, "%s climbs to %d m" % [model, jet.ceiling])
	check(climb_rate(jet, jet.ceiling * 1.06) < .5, "%s climbs no higher than %d m" % [model, jet.ceiling])


func limits(model: String, jet: Envelope) -> void:
	var speed := 180.0 if jet.low < 1 else 290.0
	var plane := make(model, 1500, speed)
	plane.throttle = 1
	var most := [0.0]
	fly(plane, 2.5, Vector3(0, 1, 0), 0, true, func() -> void: most[0] = maxf(most[0], plane.aero.load))
	check(near(most[0], jet.g, .8), "%s pulls its %.1f g, %.1f" % [model, jet.g, most[0]])
	var straight := make(model, 1500, speed)
	straight.throttle = 1
	fly(straight, 2.5)
	check(plane.speed < straight.speed - 8, "%s pays for a hard turn with speed" % model)
	check(plane.pitch > .35 or plane.attitude().y.y < 0, "%s brings the nose up" % model)
	plane = make(model, 1500, speed * .8)
	var fastest := [0.0]
	var before: Vector3 = plane.path()
	fly(plane, 1.2, Vector3(1, 0, 0), 0, true, func() -> void: fastest[0] = maxf(fastest[0], absf(plane.aero._rates.z)))
	check(near(fastest[0], jet.roll, jet.roll * .06), "%s rolls at %.1f, %.1f" % [model, jet.roll, fastest[0]])
	check(before.angle_to(plane.path()) < .06 and absf(plane.aero.slip) < .03, "%s rolls about its path" % model)


func stall(model: String, jet: Envelope) -> void:
	var plane := make(model, 3000, 130)
	var slowest := [INF, false, 0.0]
	fly(plane, 22, Vector3(0, 1, 0), -1, true, func() -> void:
		slowest[0] = minf(slowest[0], plane.speed)
		slowest[1] = slowest[1] or (plane.aero.slow and plane.aero.strain > .9)
		slowest[2] = minf(slowest[2], plane.climb))
	check(slowest[0] < jet.stall() and slowest[1], "%s runs out of lift" % model)
	check(slowest[2] < -25, "%s sinks in the stall" % model)
	# The jet recovers with the stick released, whatever mode it flies in.
	for free: bool in [true, false]:
		var twin := make(model, 3000, jet.stall() * .7)
		twin.throttle = .3
		fly(twin, 10, Vector3.ZERO, 1, free)
		check(twin.speed > jet.stall() * 1.15 and not twin.aero.slow, "%s gets its speed back by itself, %.0f m/s" % [model, twin.speed])
	var height := plane.position.y
	fly(plane, 14, Vector3.ZERO, 1, false)
	check(plane.climb > -2 and plane.speed > jet.stall() * 1.2 and not plane.aero.slow, "%s flies again" % model)
	check(height - plane.position.y < 700, "%s needs %.0f m to recover" % [model, height - plane.position.y])
	# Straight up without power: it falls back and finds its nose.
	plane = make(model, 4000, 120)
	plane.set_attitude(Basis(Vector3.RIGHT, 1.55))
	plane.set_path(-plane.attitude().z)
	plane.throttle = 0
	fly(plane, 34, Vector3.ZERO, -1)
	check(plane.climb < -30 and absf(plane.aero.alpha) < .4 and plane.position.is_finite(), "%s falls out of a tailslide" % model)


func runway(model: String, jet: Envelope) -> void:
	for keyed in [false, true]:
		var plane := Motion.new()
		plane.fly(model)
		var strip := Runway.new()
		strip.start(plane, false)
		check(plane.speed == 0 and plane.pitch == 0, "%s stands on the runway" % model)
		var from := plane.position
		var left := -1.0
		var time := 0.0
		var sinking := 0.0
		while time < 60 and not strip.hard_contact and (left < 0 or time < left + 6):
			var pull := 1.0 if keyed else (.55 if plane.speed > plane.aero.rotation().y * .85 else 0.0)
			var stick := Vector3(0, pull, 0)
			strip.step(plane, DT, plane.select_controls(stick if keyed else Vector3.ZERO, Vector3.ZERO if keyed else stick, true), 1)
			time += DT
			if not strip.rolling:
				if left < 0:
					left = time
					check(from.distance_to(plane.position) < 900 and plane.speed > jet.stall() * .95 and plane.speed < 100,
						"%s leaves the ground at %.0f m/s" % [model, plane.speed])
				sinking = minf(sinking, plane.climb)
		check(left > 0 and plane.position.y > from.y + 20 and sinking > -.5, "%s climbs away" % model)
	# Hold S on the approach: the assist lands and stops the jet.
	var plane := Motion.new()
	plane.fly(model)
	var strip := Runway.new()
	strip.start(plane, true)
	var time := 0.0
	var climb := 0.0
	while time < 80 and not strip.hard_contact and not (strip.landed and plane.speed == 0):
		if not strip.rolling:
			climb = plane.climb
		strip.step(plane, DT, plane.select_controls(Vector3.ZERO, Vector3.ZERO, true), -1)
		time += DT
	check(strip.landed and plane.speed == 0 and climb > -7, "%s lands with the assist" % model)
	# A dive into the ground is no landing.
	plane.fly(model)
	strip.start(plane, true)
	plane.position += Vector3(strip.axis.x, 0, strip.axis.y) * 1950
	plane.position.y = 40
	plane.aero.settle(plane, -.16)
	time = 0
	while time < 20 and not strip.hard_contact and not strip.rolling:
		strip.step(plane, DT, plane.select_controls(Vector3.ZERO, Vector3.ZERO, true), 0)
		time += DT
	check(strip.hard_contact, "%s breaks in a hard landing" % model)


func carrier(model: String) -> void:
	var plane := Motion.new()
	plane.fly(model)
	var deck := Deck.new()
	deck.start(plane, false)
	var lowest := INF
	var left := -1.0
	var time := 0.0
	while time < 20 and not deck.hard_contact and (left < 0 or time < left + 6):
		var before := plane.position
		var stick := plane.select_controls(Vector3.ZERO, Vector3.ZERO, true)
		if not deck.drive(plane, DT, stick, 1):
			plane.step(DT, stick, 1)
			left = time if left < 0 else left
			lowest = minf(lowest, plane.position.y)
		deck.contact(plane, before)
		time += DT
	check(left > 0 and lowest > Deck.FLOOR - 4 and plane.position.y > Deck.FLOOR + 40 and not deck.hard_contact,
		"%s leaves the catapult, lowest %.1f m" % [model, lowest])
	deck.start(plane, true)
	time = 0
	while time < 60 and not deck.landed and not deck.hard_contact:
		var before := plane.position
		var stick := plane.select_controls(Vector3.ZERO, Vector3.ZERO, true)
		if not deck.drive(plane, DT, stick, -1):
			plane.step(DT, stick, -1)
		deck.contact(plane, before)
		time += DT
	check(deck.landed and deck.wire >= 0, "%s catches a wire" % model)


func time_to(model: String, height: float) -> float:
	var plane := make(model, 500, 180)
	plane.throttle = 1
	var time := 0.0
	while plane.position.y < height and time < 300:
		fly(plane, .5, Vector3(0, .45, 0), 1, false)
		time += .5
	return time


func character() -> void:
	var raptor := time_to("Raptor", 5000)
	var warthog := time_to("Warthog", 5000)
	check(raptor < 45 and warthog > raptor * 2.5, "the F-22 is a rocket and the A-10 is not: %.0f s and %.0f s" % [raptor, warthog])
	check(Envelope.of("Raptor").surplus(1.35 * 295, 11000, 1, Envelope.MILITARY) > 0, "the F-22 stays supersonic without the afterburner")
	check(Envelope.of("Falcon").surplus(1.2 * 295, 11000, 1, Envelope.MILITARY) < 0, "the F-16 does not")


func blackout() -> void:
	var plane := make("Falcon", 6000, 300)
	plane.throttle = 1
	var aero = plane.aero
	aero.load = 9
	for i in 60 * 5:
		aero._blood(DT)
	check(aero.blackout() > .1 and aero.blackout() < .9, "nine g darken the view after five seconds")
	for i in 60 * 6:
		aero._blood(DT)
	check(aero.blackout() == 1 and aero._allowed() < 5, "then sight goes, and the hand gives way")
	aero.load = 1
	for i in 60 * 5:
		aero._blood(DT)
	check(aero.blackout() < .05 and aero._allowed() == 9, "it comes back when the pull ends")
	aero.load = 4.5
	for i in 60 * 60:
		aero._blood(DT)
	check(aero.blackout() == 0, "four and a half g can be held")
	aero.load = -2.5
	for i in 60 * 2:
		aero._blood(DT)
	check(aero.redness > .5, "pushing hard turns the view red")


func ticks() -> void:
	var ends: Array[Vector3] = []
	for dt: float in [1.0 / 30, 1.0 / 60, 1.0 / 144]:
		var plane := make("Hornet", 2000, 220)
		fly(plane, 2, Vector3(.6, 0, 0), 0, true, Callable(), dt)
		fly(plane, 6, Vector3(0, .5, 0), 1, true, Callable(), dt)
		ends.append(plane.position)
	check(ends[0].distance_to(ends[1]) < 25 and ends[2].distance_to(ends[1]) < 25, "the same flight at any tick rate")


func switching() -> void:
	var plane := Motion.new()
	plane.spawn(Vector3(0, 3000, 0), 0)
	plane.fly("Falcon")
	fly(plane, 6)
	check(near(plane.position.y, 3000, 40) and plane.speed > 140, "from arcade to realistic in mid-air")
	plane = make("Raptor", 12000, 400)
	plane.fly("")
	var before := plane.position.y
	fly(plane, DT)
	plane.limit_altitude()
	check(near(plane.position.y, before, 5), "back to arcade far above its ceiling, without a jump")
	fly(plane, 40, Vector3(0, -.8, 0), 0, false, func() -> void: plane.limit_altitude())
	var lower := plane.position.y
	check(lower < 9000, "and down from there")
	fly(plane, 10, Vector3(0, .8, 0), 0, false, func() -> void: plane.limit_altitude())
	check(plane.position.y <= maxf(lower, Motion.FLIGHT_CEILING) + 1, "but not up again")
