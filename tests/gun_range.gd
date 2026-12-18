extends SceneTree
## Exercise the same segment and clock interface as the live cannon and replay.
const RangeScene := preload("res://flight/gunnery/range.gd")
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var course := RangeScene.new()
	root.add_child(course)
	course.reset()
	var start := Vector3(-7800, 26, 10600)
	var end := start + Vector3.FORWARD * 4000
	var hit := course.trace(start, end, 0)
	check(hit.get("surface") == "metal", "Opening strafe must hit the nearest board")
	if not hit.is_empty():
		check(absf(hit.position.z - 9600) < 2 and hit.normal.z > .99
			and start.lerp(end, hit.fraction).is_equal_approx(hit.position), "Entry point and face")
		check(not course.strike(hit.target_id, 1) and not course.strike(hit.target_id, 1.1)
			and course.strike(hit.target_id, 1.2) and not course.strike(hit.target_id, 1.3),
			"One destruction event per target")
		course.show_time(60)
		var flame := course.find_children("*", "MultiMeshInstance3D", true, false)[0] as Node3D
		check(flame.is_visible_in_tree() and flame.global_position.y > 0,
			"Persistent fire remains above water on the wreck")
		check(course.score(60) == 1 and course.trace(start, end, 60).get("target_id") != hit.target_id,
			"Collapsed board clears the firing lane")
		course.show_time(1.1)
		check(not flame.is_visible_in_tree(), "Rewind removes future fire")
		check(course.score(1.1) == 0 and course.trace(start, end, 1.1) == hit, "Rewind intact board")
		course.show_time(60)
		check(course.score(60) == 1 and flame.is_visible_in_tree(), "Scrubbing cannot consume live damage")
		course.reset()
		check(course.score(60) == 0 and course.trace(start, end, 60) == hit, "Fresh sortie")
	var crossing := Vector3(-7800, 38, 8400)
	var a := crossing + Vector3.BACK * 20
	var b := crossing + Vector3.FORWARD * 20
	check(not course.trace(a, b, 9).is_empty() and course.trace(a, b, 10).is_empty(),
		"Drone crosses the lane at its recorded time")
	# The tail moves out of the way, and the nose moves into the lane, after
	# these rounds have already passed. An end-of-tick snapshot reverses both.
	var tick := 9.0 - 1.0/60
	var tail := Vector3(-7811.3, 38, 8402)
	var travel := Vector3.FORWARD * 17
	var early := course.trace(tail, tail + travel, tick, 9.0)
	check(early.get("target_id") == 2 and early.fraction > 0 and early.fraction < .04
		and early.position.distance_to(tail + travel * early.fraction) < .002
		and early.normal.z > .99, "Moving tail contact in world space")
	var near := tail + Vector3.LEFT * .7
	check(course.trace(near, near + travel, tick, 9.0).is_empty(), "Clear of the moving tail")
	var nose := Vector3(-7788, 38, 8402)
	check(not course.trace(nose, nose + travel, 9.0).is_empty()
		and course.trace(nose, nose + travel, tick, 9.0).is_empty(), "No premature nose hit")
	check(not course.trace(Vector3(-7800, 5, 7250), Vector3(-7800, 5, 7150), 0).is_empty(),
		"Vehicle silhouette takes rounds")
	check(not course.trace(Vector3(-7800, 7, 8750), Vector3(-7800, 7, 8650), 5.5).is_empty(),
		"Crossing vessel takes rounds")
	course.free()
	quit(1 if failed else 0)
