extends SceneTree

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var Life = load("res://scenery/airport/airfield_life.gd")
	if Life == null or not Life.can_instantiate():
		quit(1)
		return
	for site in preload("res://scenery/airport/sites.gd").FIELDS:
		var life = Life.new()
		root.add_child(life)
		life.setup(site)
		var ramp: Node3D = life.get_node("Apron")
		check(Vector2(ramp.position.x, ramp.position.z).distance_to(site.ramp) < 0.1, site.code + " ramp misplaced")
		var buildings: MeshInstance3D = ramp.get_node("Buildings")
		var bounds := buildings.get_aabb()
		check(bounds.size.x > site.size.x * 0.7 and bounds.size.x <= site.size.x, "Missing hangars or off apron")
		check(bounds.size.y > (12 if site.code == "KHAF" else 20), "Missing control tower or beacon")
		life.set_night(true)
		check(buildings.material_override.get_shader_parameter("night"), "Dark windows")
		life.set_night(false)
		var service: MultiMeshInstance3D = ramp.get_node("Service")
		check(service.multimesh.instance_count >= 3 and service.visibility_range_end <= 3500, "Service fleet")
		var planes: MultiMeshInstance3D = ramp.get_node("Parked").get_child(0)
		check(planes.multimesh.instance_count >= 6, "Missing aircraft")
		if site.code == "KOAK":
			check(planes.get_child(0).multimesh.instance_count == planes.multimesh.instance_count, "Missing jetways")
		elif site.code == "KNGZ":
			check(planes.multimesh.mesh.get_aabb().size.z > 15, "Expected naval jets")
		else:
			check(planes.multimesh.mesh.get_aabb().size.z < 12, "Expected light aircraft")
		_check_circuit(life, site.strips[mini(site.strips.size() - 1, 1)])
		life.free()
	print("Regional airport activity: ", "FAILED" if failed else "OK")
	quit(int(failed))


func _check_circuit(life: Node3D, strip: Array) -> void:
	var plane: Node3D = life.get_node("Traffic")
	var start: Vector2 = strip[0]
	var axis := start.direction_to(strip[1])
	var landed := false
	var taxied := false
	var departed := false
	life.advance(0, true)
	var initial := plane.transform
	for t in range(1, 1201):
		var before := plane.position
		life.advance(t, true)
		var point := plane.position
		var offset := (Vector2(point.x, point.z) - start).dot(axis.orthogonal())
		if point.y < 100 or before.y < 100:
			check(plane.visible and point.distance_to(before) < 100, "Jump near runway")
		if absf(offset) < 0.1 and point.y < 4.2:
			if before.y > 4.2:
				landed = true
		elif landed and absf(offset - strip[5]) < 0.1 and point.y < 4.2:
			taxied = taxied or (point - before).dot(Vector3(axis.x, 0, axis.y)) < -3
		elif taxied and point.y > 50 and point.y > before.y:
			departed = true
	check(landed and taxied and departed, "Expected touchdown, taxi and departure")
	life.advance(0, false)
	check(not plane.visible, "Overnight traffic")
	life.advance(0, true)
	check(plane.visible and initial.is_equal_approx(plane.transform), "Manual seek failed")
