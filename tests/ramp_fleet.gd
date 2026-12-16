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
	field.set_hour(8.0)
	var starts := {}
	var minimum := {"Buses": 12, "Cars": 12, "Trucks": 8, "Tugs": 4, "Carts": 12}
	for label in minimum:
		var fleet = field.apron.get_node_or_null(label)
		if not fleet:
			check(false, "Missing airport " + label)
			continue
		check(fleet.multimesh.instance_count >= minimum[label], "Sparse fleet: " + label)
		check(fleet.poses.size() == fleet.multimesh.instance_count, "Missing vehicle transforms")
		if label in ["Buses", "Cars"]:
			var bounds: AABB = fleet.multimesh.mesh.get_aabb()
			check(absf(bounds.position.y) < 0.01 and bounds.end.y < 2.55, "Incorrect vehicle clearance")
		starts[fleet] = fleet.poses.duplicate()
	if failed:
		quit(1)
		return

	field._process(0.5)
	for fleet in starts:
		for i in fleet.poses.size():
			var pose: Transform3D = fleet.poses[i]
			var delta: Vector3 = pose.origin - starts[fleet][i].origin
			check(absf(pose.origin.y - 4.1) < 0.01, "Vehicle left apron surface")
			check(-pose.basis.z.dot(delta) > 1, "Vehicle not driving forward: " + fleet.name)
			check(field.runway(pose.origin) == -1, "Service lane on runway")
			if DisplayServer.get_name() != "headless":
				check(fleet.multimesh.get_instance_transform(i).is_equal_approx(pose), "Stale vehicle mesh")

	# Each trailer follows the tug around both turns, including the loop seam.
	var tugs = field.apron.get_node("Tugs")
	var carts = field.apron.get_node("Carts")
	for step in 160:
		field._process(1)
		for i in tugs.poses.size():
			var lead: Vector3 = tugs.poses[i].origin
			for j in 3:
				var p: Vector3 = carts.poses[3 * i + j].origin
				check(absf(p.distance_to(lead) - 3.75) < 0.2, "Broken baggage train")
				lead = p
	field.set_hour(8.0)
	for fleet in starts:
		check(fleet.poses == starts[fleet], "Manual seek did not restore " + fleet.name)
	print("Ramp fleet: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
