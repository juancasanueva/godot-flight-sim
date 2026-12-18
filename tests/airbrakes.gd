extends SceneTree

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	call_deferred("test")


func test() -> void:
	inspect("Falcon", 2, 2, false)
	inspect("Falcon", 2, 2)
	inspect("Barak", 2, 2)
	inspect("Eagle", 1, 0)
	inspect("Strike", 1, 0)
	inspect("Tomcat", 1, 2)
	inspect("Fulcrum", 1, 1)
	inspect("Flagon", 2, 2)
	inspect("Warthog", 2, 2)
	inspect("Hornet", 0, 0)
	inspect("Flanker", 0, 0)
	inspect("Raptor", 0, 0)
	inspect("Felon", 0, 0)
	inspect("Lightning", 0, 0)
	inspect("Widow", 0, 0)
	inspect("Kurnass", 0, 0) # Native wing panels, not overlays.
	print("Airbrake panels: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func inspect(airframe: String, upper: int, lower: int, local_body := true) -> void:
	var brakes := preload("res://flight/airframe/airbrakes.gd").new()
	root.add_child(brakes)
	brakes.setup(airframe, local_body)
	check(not brakes.visible, airframe + ": no overlay on the closed skin")
	check(brakes.get_child_count() == upper + lower, airframe + ": brake layout")
	var raised := 0
	for mount in brakes.get_children():
		var panel := mount.get_node("Panel") as MeshInstance3D
		var ram := mount.get_node("Ram") as MeshInstance3D
		var pivot := panel.global_position
		var edge := Vector3.BACK * panel.get_aabb().end.z
		check(edge.z > 0.6 and panel.get_aabb().size.y > 0.01, airframe + ": solid panel")
		if airframe == "Falcon":
			var fairing := 0.85 if local_body else 1.02
			check(is_equal_approx(absf(pivot.x), fairing), "Falcon: hinge fits the selected body")
		brakes.pose(0.5)
		var partial := panel.to_global(edge) - pivot
		var anchor := ram.to_global(Vector3.UP * ram.get_aabb().position.y)
		brakes.pose(1.0)
		var deployed := panel.to_global(edge) - pivot
		raised += int(deployed.y > 0)
		check(panel.is_visible_in_tree() and panel.global_position.is_equal_approx(pivot)
			and absf(deployed.y) > absf(partial.y) and deployed.z < partial.z,
			airframe + ": panel opens around its leading edge")
		var rod_end := panel.to_local(ram.to_global(Vector3.UP * ram.get_aabb().end.y))
		check(anchor.is_equal_approx(ram.to_global(Vector3.UP * ram.get_aabb().position.y))
			and rod_end.z > 0.2 and panel.get_aabb().has_point(rod_end),
			airframe + ": extended ram reaches panel")
		brakes.pose(0.5)
		check((panel.to_global(edge) - pivot).is_equal_approx(partial), airframe + ": repeatable pose")
	check(raised == upper, airframe + ": upper and lower doors open in opposite directions")
	brakes.pose(0.0)
	check(not brakes.visible, airframe + ": retracts cleanly")
	brakes.free()
