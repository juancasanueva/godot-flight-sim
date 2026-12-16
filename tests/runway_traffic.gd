extends SceneTree

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var field := preload("res://scenery/airport/field.gd").new()
	root.add_child(field)
	field.setup(null)
	field.set_hour(8)
	var first: Transform3D = field.liner.transform
	var planes: Array[Node3D] = []
	for child in field.get_children():
		if child.scene_file_path == field.liner.scene_file_path and child != field.coastal:
			planes.append(child)
	var start := planes.map(func(p): return p.position)
	field._process(0.5)
	for i in range(planes.size() - 1, -1, -1):
		if not planes[i].visible or planes[i].position == start[i]:
			planes.remove_at(i)
	check(planes.size() == 12, "Missing staggered runway flights at rush hour")
	var now: Transform3D = field.liner.transform
	field.set_hour(9, true)
	check(field.liner.transform == now, "Time lapse must not jump the flight")
	field.set_hour(8)
	check(field.liner.transform == first, "Manual seek must reproduce the flight")
	field._process(120)
	var cycle: Transform3D = field.liner.transform

	var a: Vector2 = field.STRIPS[1][0]
	var d := a.direction_to(field.STRIPS[1][1])
	var previous: Vector3 = field.liner.position
	var landed := false
	var taxi := false
	var departing := false
	var climbed := false
	var closest := INF
	# Follow one plane from final to departure, checking the entire fleet
	# for conflicts and keeping the player strip clear throughout the cycle.
	for second in 720:
		field._process(1)
		for i in planes.size():
			var plane := planes[i]
			check(field.runway(plane.position) != 0, "Traffic on player runway")
			for j in i:
				closest = minf(closest, plane.position.distance_to(planes[j].position))
		var p: Vector3 = field.liner.position
		var speed := previous.distance_to(p)
		var offset := absf((Vector2(p.x, p.z) - a).cross(d))
		if p.y < 8 and field.runway(p) == 1:
			if previous.y >= 8 and speed > 60:
				landed = true
			if taxi and speed > 60:
				departing = true
		elif landed and p.y < 8 and absf(offset - 99) < 1 and speed > 5 and speed < 15:
			taxi = true
		if departing and p.y > 50 and p.y > previous.y:
			climbed = true
		if p.y < 500 or previous.y < 500:
			check(speed < 100 and field.liner.visible, "Flight jumped near field")
		previous = p
	check(closest > 50, "Conflicting runway movements")
	check(landed and taxi and climbed, "Expected touchdown, taxi back, takeoff and climb")
	check(field.liner.transform.is_equal_approx(cycle), "Incomplete timetable cycle")
	field.set_hour(12)
	check(planes.filter(func(p): return p.visible).size() == 6, "Missing midday flights")
	field.set_hour(2)
	for plane in planes:
		check(not plane.visible, "Overnight runway traffic")
	print("Runway traffic: ", "FAILED" if failed else "OK", "; minimum spacing: ", closest)
	quit(1 if failed else 0)
