extends SceneTree

class Flight extends Node:
	var plane := preload("res://flight/motion.gd").new()
	var bay := preload("res://scenery/bay.gd").new()
	var cannon := {"rounds": {"elapsed": 0.0}}

var game := Flight.new()
var course
var failed := false

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true

func _init() -> void:
	run.call_deferred()

func run() -> void:
	root.add_child(game)
	var script = load("res://flight/missions/course.gd")
	if script and script.can_instantiate():
		course = script.new()
		game.add_child(course)
		escort()
		ravine()
		course.clear()
		check(course.get_child_count() == 0 and course.progress() == 0 and
			not course.complete() and course.failure().is_empty(), "Clear mission state")
	else:
		failed = true
	game.bay.free()
	print("Mission courses: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func step(dt: float) -> void:
	game.cannon.rounds.elapsed += dt
	course.advance(game, dt)
	course.present(game.cannon.rounds.elapsed)

func escort() -> void:
	var plane = game.plane
	for seconds in [39, 40]:
		game.cannon.rounds.elapsed = 0.0
		course.begin(game, 2)
		var start: Vector3 = course.marker()
		check(course.goal() == 60 and plane.position.distance_to(start) < 550 and
			-plane.attitude().z.dot(plane.position.direction_to(start)) > .9, "Start behind commuter")
		var halfway: Vector3
		for i in 60:
			var before: Vector3 = course.marker()
			plane.position = before if i < seconds else before + Vector3.UP * 551
			step(1.0)
			check(absf(before.distance_to(course.marker()) - 160) < 2, "Escort cruise speed")
			if i == 29:
				halfway = course.marker()
			if i < 59:
				check(not course.complete() and course.failure().is_empty(), "Wait until arrival")
		check(halfway.distance_to(start.lerp(course.marker(), .5)) > 550, "Escort turns over bay")
		check(course.progress() == seconds and course.complete() == (seconds >= 40) and
			course.failure().is_empty() == course.complete(), "Formation time at arrival")
		course.present(30)
		check(course.get_child(0).position == halfway and course.progress() == seconds,
			"Replay rewinds the commuter without rescoring")

	game.cannon.rounds.elapsed = 0.0
	course.begin(game, 2)
	for i in 3600:
		follow()
	check(course.complete() and course.progress() == 60, "Full escort at spawn throttle")

# Track the marker at spawn throttle with only small pitch and rudder inputs.
func follow() -> void:
	var plane = game.plane
	var p: Vector3 = plane.position
	var aim := p.direction_to(course.marker())
	var steer := angle_difference(plane.yaw, atan2(-aim.x, -aim.z))
	plane.step(1.0 / 60, Vector3(0, clampf(aim.y, -.12, .12), clampf(-steer*6, -1, 1)), 0)
	step(1.0 / 60)

func ravine() -> void:
	var plane = game.plane
	game.cannon.rounds.elapsed = 0.0
	course.begin(game, 3)
	var first: Vector3 = course.marker()
	plane.position = first + Vector3.UP * 53
	step(5)
	check(course.progress() == 0 and "120" in course.failure(), "Reject high crossing inside gate")
	game.cannon.rounds.elapsed = 0.0
	course.begin(game, 3)
	plane.position = first + plane.attitude() * Vector3(180, 0, -20)
	step(5)
	check(course.progress() == 0 and "Missed gate 1" in course.failure(), "Reject lateral miss")
	game.cannon.rounds.elapsed = 0.0
	course.begin(game, 3)
	check(course.goal() == 8 and plane.position.distance_to(first) > 650, "Ravine lead-in")
	var clearance := INF
	var reached := 0
	for i in 1800:
		var p: Vector3 = plane.position
		clearance = minf(clearance, p.y - game.bay.height_at(p.x, p.z))
		follow()
		if course.progress() > reached:
			reached += 1
			check(course.progress() == reached, "Cross one ring at a time")
		if course.complete() or not course.failure().is_empty():
			break
	check(clearance > 20 and reached == 8 and course.complete(), "Fly the valley: " + course.failure())
	course.present(0)
	var ring = course.get_child(0).rings[0]
	check(ring.visible and ring.position == first and course.progress() == 8, "Rewind the gates")
