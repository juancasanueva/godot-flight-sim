extends SceneTree
## The nose follows the stick on the runway and the jet leaves the ground without a jump.

const Motion := preload("res://flight/motion.gd")
const Runway := preload("res://flight/runway.gd")
const Deck := preload("res://flight/deck.gd")
const DT := 1.0 / 60
var failed := false

func check(result: bool, label: String) -> void:
	if not result:
		push_error(label)
		failed = true

func _init() -> void:
	for rate in [true, false]:
		_depart(rate, 1.0, 0.0)
		_depart(rate, 1.0, 100.0)
		_depart(rate, .4, 0.0)
		for pull in [0.0, 1.0, -1.0]:
			_catapult(false, rate, pull)
			_catapult(true, rate, pull)
	_hold_down()
	_nose_returns()
	_gear.call_deferred()

# Pull once the jet reaches a speed, and follow it into the air.
func _depart(rate: bool, pull: float, from: float) -> void:
	var name := "%s stick %.1f from %d m/s: " % ["Rate" if rate else "Direct", pull, from]
	var plane := Motion.new()
	var runway := Runway.new()
	runway.start(plane, false)
	var y: float = plane.position.y
	var left := -1.0
	var took_off := 0.0
	var climb := 0.0
	var sharpest := 0.0
	var bounce := 0.0
	var push := 0.0
	var nose := 0.0
	var turn := 0.0
	for tick in 900:
		var stick := Vector3(0, pull if plane.speed >= from else 0.0, 0)
		var speed: float = plane.speed
		var pitch: float = plane.pitch
		stick = plane.select_controls(Vector3.ZERO, stick, rate)
		runway.step(plane, DT, stick, 1)
		var rise: float = (plane.position.y - y) / DT
		y = plane.position.y
		if runway.rolling:
			nose = plane.pitch
			check(is_zero_approx(plane.climb), name + "no climb shown on the wheels")
			check(y >= runway.FLOOR - .001, name + "above the runway")
		elif left < 0:
			left = 0
			took_off = plane.speed
		if left >= 0:
			left += DT
		if left > 2.5:
			break
		var rotation: float = (plane.pitch - pitch) / DT
		sharpest = maxf(sharpest, absf(rotation - turn))
		turn = rotation
		bounce = maxf(bounce, absf(rise - climb))
		climb = rise
		push = maxf(push, plane.speed - speed)
	check(left > 2.5, name + "takes off")
	check(nose > .04, name + "the nose comes up before the wheels leave (%.1f deg)" % rad_to_deg(nose))
	check(took_off >= 75 and took_off < 125, name + "take-off speed %.0f" % took_off)
	check(rad_to_deg(sharpest) < 8, name + "the nose turns smoothly (%.1f deg/s in a frame)" % rad_to_deg(sharpest))
	# A full pull in normal flight reaches 1.4 m/s a frame, plus thrust.
	check(bounce < 2, name + "the climb builds up (%.1f m/s in a frame)" % bounce)
	check(push < 47 * DT, name + "thrust")
	check(y > runway.FLOOR + 5, name + "climbs away (%.1f m)" % (y - runway.FLOOR))

# Off the bow the nose rises by itself, unless the pilot flies.
func _catapult(enterprise: bool, rate: bool, pull: float) -> void:
	var name := "%s, %s stick %.0f: " % ["Enterprise" if enterprise else "Carrier", "rate" if rate else "direct", pull]
	var plane := Motion.new()
	var deck := Deck.new(enterprise)
	var runway := Runway.new()
	deck.start(plane, false)
	var left := -1.0
	var turn := 0.0
	var climb := 0.0
	var sharpest := 0.0
	var bounce := 0.0
	var steepest := 0.0
	var stutter := 0.0
	for tick in 900:
		var before: Vector3 = plane.position
		var pitch: float = plane.pitch
		var flying: bool = left >= 0
		var stick: Vector3 = plane.select_controls(Vector3.ZERO, Vector3(0, pull if flying else 0.0, 0), rate)
		if not deck.drive(plane, DT, stick, 1):
			runway.step(plane, DT, stick, 1)
		deck.contact(plane, before)
		if not deck.restrained and not deck.launching:
			left = maxf(left, 0) + DT
		if plane.speed > 60 and left < .2:
			var travel := Vector2(plane.position.x - before.x, plane.position.z - before.z).length()
			stutter = maxf(stutter, absf(travel / DT - plane.speed * cos(plane.pitch)))
		var rotation: float = (plane.pitch - pitch) / DT
		var rise: float = (plane.position.y - before.y) / DT
		sharpest = maxf(sharpest, absf(rotation - turn))
		bounce = maxf(bounce, absf(rise - climb))
		turn = rotation
		climb = rise
		steepest = maxf(steepest, plane.pitch)
		if left > (.5 if pull < 0 else 4.0):
			break
	check(left > 0 and not deck.hard_contact and not runway.landed, name + "leaves the ship")
	# A deflected stick commands the nose at once when it does not steer by rate.
	check(rad_to_deg(sharpest) < (9.0 if rate or pull == 0 else 90.0), name + "the nose turns smoothly (%.1f deg/s in a frame)" % rad_to_deg(sharpest))
	check(bounce < 2, name + "the climb builds up (%.1f m/s in a frame)" % bounce)
	check(stutter < 6, name + "even speed over the bow (%.1f m/s)" % stutter)
	if pull >= 0:
		check(steepest > .15 and plane.position.y > deck.FLOOR + 10, name + "climbs away (%.1f deg, %.0f m)" % [rad_to_deg(steepest), plane.position.y - deck.FLOOR])
	else:
		check(plane.pitch < -.005, name + "the pilot can push the nose down")

func _hold_down() -> void:
	var plane := Motion.new()
	var runway := Runway.new()
	runway.start(plane, false)
	for tick in 480:
		runway.step(plane, DT, plane.select_controls(Vector3.ZERO, Vector3.ZERO, true), 1)
	check(runway.rolling and plane.pitch == 0 and plane.speed > 140, "Stays down until the pilot pulls")

func _nose_returns() -> void:
	var plane := Motion.new()
	var runway := Runway.new()
	runway.start(plane, false)
	while plane.speed < 70:
		runway.step(plane, DT, plane.select_controls(Vector3.UP, Vector3.ZERO, true), 1)
	check(runway.rolling and plane.pitch > .02, "The nose rises before take-off speed")
	for tick in 240:
		runway.step(plane, DT, plane.select_controls(Vector3.ZERO, Vector3.ZERO, true), 0)
	check(runway.rolling and plane.pitch < .002, "The nose comes back down with the stick")
	check(absf(plane.position.y - runway.FLOOR) < .01, "Back on all wheels")

# The main wheels stay on the ground while the nose comes up around them.
func _gear() -> void:
	var game: Node = load("res://flight.tscn").instantiate()
	root.add_child(game)
	await process_frame
	for airframe in ["Falcon", "Warthog", "Flanker"]:
		if game.effects.trim.airframe != airframe:
			game._switch_aircraft(airframe)
		game.start(5, game.FLYING)
		var trim: Node3D = game.effects.trim
		if trim.airframe != airframe:
			continue
		game.plane.speed = 72
		game.plane.throttle = .5
		for tick in 90:
			game.plane.speed = 72
			game.runway.step(game.plane, DT, Vector3.UP, 0)
		game.place_jet()
		check(game.runway.rolling and game.plane.pitch > .1, airframe + " holds its nose up")
		var leg: Node3D = trim.gear.get_node("PortGear")
		# The foot of the tire, level and with the nose up.
		var foot := Vector3(0, leg.position.y + leg.axle - leg.radius, trim.main_wheels)
		var drop: float = (game.jet.global_transform * foot).y - game.runway.FLOOR - foot.y
		check(absf(drop) < .06, "%s wheels stay on the runway (%.2f m)" % [airframe, drop])
	game.queue_free()
	await process_frame
	print("Take-off: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
