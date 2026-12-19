extends SceneTree

var failed := false

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true

func _init() -> void:
	var model = load("res://flight/motion.gd")
	if not model:
		quit(1)
		return
	var plane = model.new()
	plane.spawn(Vector3(0, 500, 0), 0)
	for frame in 60:
		plane.step(1.0 / 60, Vector3.ZERO, 0)
	check(plane.position.is_equal_approx(Vector3(0, 500, -160)), "level cruise")
	for frame in 120:
		plane.step(1.0 / 60, Vector3(1, 1, 0), 1)
	check(plane.position.x > 0 and plane.position.y > 500, "bank right and climb")
	check(plane.speed > 160 and plane.speed <= 325, "accelerate")
	plane.spawn(Vector3(0, 100, 0), 90)
	for frame in 300:
		plane.step(1.0 / 60, Vector3.ZERO, -1)
	check(plane.position.x > 0 and abs(plane.position.z) < 0.01, "east departure")
	check(plane.speed >= 68 and plane.speed < 160, "minimum speed")
	check(is_zero_approx(plane.roll) and is_zero_approx(plane.pitch), "reset attitude")
	# Even slight turbulence must not let horizon leveling fight a loop.
	plane.roll = .002
	var initial: Basis = plane.attitude()
	for tick in roundi((TAU / model.PITCH_RATE + model.PITCH_RAMP * .5) * 60):
		plane.select_controls(Vector3.UP, Vector3.ZERO, true)
		plane.roll += .00004
		plane.step(1.0/60, Vector3.UP, 0)
	check(plane.attitude().y.dot(initial.y) > .999 and plane.attitude().z.dot(initial.z) > .999,
		"Uninterrupted loop from a slight bank")
	plane.spawn(Vector3.ZERO, 0)
	for tick in 80:
		var pad := Vector3.RIGHT if tick < 15 else Vector3.ZERO
		var command: Vector3 = plane.select_controls(Vector3.UP, pad, true)
		plane.step(1.0/60, command, 0)
	check(plane.roll < -.2 and plane.pitch > .4, "Keyboard pull keeps the joystick bank")
	var film := preload("res://flight/cinema.gd").new()
	for axis in [Vector3.BACK, Vector3.RIGHT]:
		film.reset()
		plane.spawn(Vector3.ZERO, 0)
		var middle := PI if axis == Vector3.BACK else PI/2
		for offset in [-.01, .01]:
			var angles := Basis(axis, middle + offset).get_euler()
			plane.pitch = angles.x
			plane.yaw = angles.y
			plane.roll = angles.z
			film.record(plane)
		film.toggle_replay()
		film.seek(.5 / film.tick_rate)
		var expected := Basis(axis, middle)
		check(film.proxy.attitude().x.dot(expected.x) > .9999 and film.proxy.attitude().y.dot(expected.y) > .9999,
			"Replay follows the short rotation through inversion")
	print("Flight checks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
