extends SceneTree

const Motion := preload("res://flight/motion.gd")
const Deck := preload("res://flight/deck.gd")
const DT := 1.0 / 60.0
const IDLE := Vector3.ZERO
var plane := Motion.new()
var failed := false

func check(ok: bool, label: String) -> void:
	if not ok:
		failed = true
		print("FAIL ", label)

func fly(keys: Vector3, rate := true, pad := IDLE) -> void:
	plane.select_controls(keys, pad, rate)
	plane.step(DT, keys + pad, 0)

func inertia() -> void:
	plane.spawn(Vector3.ZERO, 0)
	for tick in 32:
		fly(Vector3.RIGHT)
	var bank := plane.roll
	var course := plane.yaw
	check(course < -.001, "Heading changes while rolling into a turn")
	fly(IDLE)
	check(plane.roll < bank and plane.roll > bank - Motion.BANK_RATE * DT,
		"Roll brakes progressively on release")
	for tick in 20:
		fly(IDLE)
	var held := plane.roll
	check(absf(held - bank) < .06, "Release travel is bounded")
	var turn := plane.yaw
	for tick in 60:
		fly(IDLE)
	check(plane.roll == held and plane.yaw < turn, "Settled bank holds a turn")
	check(absf(plane.yaw - turn) < .13, "Held bank does not skid through a fast arcade turn")

	plane.spawn(Vector3.ZERO, 0)
	for tick in 24:
		fly(Vector3.UP)
	var start := plane.position
	var nose := plane.pitch
	fly(IDLE)
	var travel := start.direction_to(plane.position)
	check(plane.pitch > nose and plane.pitch < nose + Motion.PITCH_RATE * DT,
		"Pull eases off on release")
	check(travel.y > 0 and travel.y < sin(nose) - .01, "Flight path follows the nose with inertia")
	for tick in 60:
		fly(IDLE)
	start = plane.position
	fly(IDLE)
	check(start.direction_to(plane.position).dot(-plane.attitude().z) > .99999, "Path catches up")
	plane.spawn(Vector3.ZERO, 0)
	plane.speed = 325
	plane.throttle = 1
	for tick in 24:
		fly(Vector3.UP)
	check(plane.pitch < nose * .75, "High speed widens the pull")
	fly(IDLE, false)
	start = plane.position
	fly(IDLE, false)
	check(start.direction_to(plane.position).dot(-plane.attitude().z) > .99999,
		"Auto-level does not inherit keyboard inertia")

func settle() -> void:
	for tick in 16:
		fly(IDLE)

func fine_pitch() -> void:
	for key in [Vector3.UP, Vector3.DOWN]:
		plane.spawn(Vector3.ZERO, 0)
		for tick in 6:
			fly(key)
		settle()
		var tap := plane.pitch
		check(absf(rad_to_deg(tap) * key.y - .468) < .02,
			"100 ms pitch tap makes a fine correction: %f degrees" % rad_to_deg(tap))
		fly(IDLE)
		check(plane.pitch == tap, "Pitch holds after settling")
		for tick in 6:
			fly(-key)
		settle()
		check(absf(plane.pitch) < .00001, "An opposite tap cancels the correction")
	plane.spawn(Vector3.ZERO, 0)
	for tick in 6:
		fly(Vector3.RIGHT)
	settle()
	check(absf(rad_to_deg(plane.roll) + 3.75) < .02, "Same 100 ms roll response")

func maneuver(axis: Vector3, rate: float) -> void:
	var ramp := Motion.PITCH_RAMP * .5 if axis.x == 0 else Motion.BANK_RESPONSE
	var delay := ramp + Motion.RATE_RESPONSE
	plane.spawn(Vector3(0, 2500, 0), 137)
	var start := plane.attitude()
	var previous := start
	var camera := start
	var worst := 0.0
	var worst_camera := 0.0
	for tick in range(1, roundi((TAU / rate + delay) / DT) + 1):
		fly(axis)
		var orientation := plane.attitude()
		var view := plane.attitude(.65)
		worst = maxf(worst, previous.y.angle_to(orientation.y))
		worst_camera = maxf(worst_camera, camera.y.angle_to(view.y))
		previous = orientation
		camera = view
		if tick == roundi((PI * .5 / rate + delay) / DT):
			if axis.x == 0:
				check(-orientation.z.y * axis.y > .999, "first vertical " + str(axis))
			else:
				check(orientation.y.dot(start.x) * axis.x > .999, "first knife edge " + str(axis))
		if tick == roundi((PI / rate + delay) / DT):
			check(orientation.y.y < -.999, "inverted " + str(axis))
	check(previous.y.y > .999 and previous.z.dot(start.z) > .999, "full circle " + str(axis))
	check(worst < .04 and worst_camera < .06, "continuous orientation " + str(axis))
	plane.spawn(Vector3(0, 2500, 0), 137)
	for tick in roundi((PI / rate + ramp) / DT):
		fly(axis)
	settle()
	var held := plane.attitude()
	for tick in 120:
		fly(IDLE)
	check(plane.attitude().y.y < -.999 and plane.attitude().y.dot(held.y) > .999, "release inverted " + str(axis))
	for tick in 300:
		fly(IDLE, false)
	check(plane.attitude().y.y > .999 and plane.attitude(.65).y.y > .999, "switch to Auto-level " + str(axis))

func mixed() -> void:
	plane.spawn(Vector3(0, 2500, 0), 0)
	var previous := plane.attitude()
	var view := previous
	var worst := 0.0
	var worst_camera := 0.0
	for key in [Vector3(1,1,0), Vector3(0,-1,0), Vector3(-1,1,1), Vector3.LEFT, Vector3.UP, IDLE]:
		for tick in 240:
			fly(key)
			var pose := plane.attitude()
			var frame := plane.attitude(.35)
			worst = maxf(worst, maxf(previous.y.angle_to(pose.y), previous.z.angle_to(pose.z)))
			worst_camera = maxf(worst_camera, view.y.angle_to(frame.y))
			previous = pose
			view = frame
	check(plane.position.is_finite() and worst < .05 and worst_camera < .06, "smooth mixed input")

func legacy() -> void:
	var direction := Vector3(.9, -.8, -.1)
	for keyboard in [false, true]:
		plane.spawn(Vector3(0, 2500, 0), 0)
		for tick in 180:
			fly(direction if keyboard else IDLE, not keyboard, IDLE if keyboard else direction)
		check(absf(plane.roll) <= Motion.BANK_LIMIT and absf(plane.pitch) <= Motion.PITCH_LIMIT, "limited stick")
		for tick in 240:
			fly(IDLE, not keyboard)
		check(plane.attitude().y.y > .999, "stick recenter")
	var deck := Deck.new()
	deck.start(plane, true)
	for tick in 2400:
		plane.select_controls(IDLE, IDLE, true)
		var previous := plane.position
		if not deck.drive(plane, DT, IDLE, -1):
			plane.step(DT, IDLE, -1)
		deck.contact(plane, previous)
	check(deck.landed, "deck assist")

func _init() -> void:
	inertia()
	fine_pitch()
	for key in [Vector3.LEFT, Vector3.RIGHT]:
		maneuver(key, Motion.BANK_RATE)
	for key in [Vector3.UP, Vector3.DOWN]:
		maneuver(key, Motion.PITCH_RATE)
	mixed()
	legacy()
	print("Aerobatics: ", "FAILED" if failed else "OK")
	quit(int(failed))
