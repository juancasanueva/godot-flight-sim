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
			_check_eagles(life, planes)
		else:
			check(planes.multimesh.mesh.get_aabb().size.z < 12, "Expected light aircraft")
		_check_circuit(life, site.strips[mini(site.strips.size() - 1, 1)])
		life.free()
	print("Regional airport activity: ", "FAILED" if failed else "OK")
	quit(int(failed))


func _check_eagles(life: Node3D, parked: MultiMeshInstance3D) -> void:
	var fleet := preload("res://flight/airframe/aircraft.gd")
	var strike := fleet.create("Strike")
	var eagle := fleet.create("Eagle")
	check(parked.multimesh.instance_count == 28 and parked.multimesh.mesh == strike.get_node("StrikeBody").mesh
			and parked.material_override == null, "Park both rows with the original Strike Eagle mesh and paint")
	for part in ["StrikeCanopy", "NoseWheel", "PortWheel", "StarboardWheel"]:
		var batch := parked.get_parent().get_node_or_null(part) as MultiMeshInstance3D
		check(batch != null and batch.multimesh.instance_count == 28 and batch.material_override == null
				and batch.multimesh.mesh == strike.get_node(part).mesh, "Parked F-15E " + part)
	for id in ["Traffic", "Traffic1", "Traffic2", "Traffic3"]:
		var flight := life.get_node(id) as Node3D
		var body := flight.find_child("EagleBody", true, false) as MeshInstance3D
		check(body != null and body.mesh == eagle.get_node("EagleBody").mesh and body.material_override == null,
				"Use the textured F-15EX for " + id)
	var first := life.get_node("Traffic") as Node3D
	life.advance(0, true)
	var wheels := first.find_children("Wheel", "MeshInstance3D", true, false)
	check(wheels.size() == 3, "All three F-15EX landing legs")
	for wheel: MeshInstance3D in wheels:
		check(wheel.is_visible_in_tree() and absf((wheel.global_transform * wheel.get_aabb()).position.y
				- first.global_position.y) < .01, "Tires touch the taxiway")
	life.advance(420, true)
	for wheel in wheels:
		check(not wheel.is_visible_in_tree(), "Retract gear above the airfield")
	strike.free()
	eagle.free()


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
