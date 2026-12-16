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
	print("Flight checks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
