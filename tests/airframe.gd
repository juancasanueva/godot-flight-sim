extends SceneTree

var failed := false

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true

func _initialize() -> void:
	call_deferred("test")

func test() -> void:
	var plane = load("res://flight/motion.gd").new()
	plane.spawn(Vector3(0, 350, 0), 0)
	var camera := Camera3D.new()
	root.add_child(camera)
	var jet := preload("res://models/jet.glb").instantiate()
	root.add_child(jet)
	var effects = preload("res://flight/effects.gd").new()
	jet.add_child(effects)
	check(jet.get_node("jet").get_surface_override_material(0) is ShaderMaterial, "livery finish")
	if not "gear_down" in effects:
		push_error("Missing animated undercarriage")
		quit(1)
		return
	effects.gear_down = true
	for i in 60:
		effects.update(plane, true, camera, 1.0/60, false)
	var trim = effects.trim
	check(trim.gear.visible and trim.gear.get_child_count() == 3, "runway wheels deployed")
	for arm in trim.gear.get_children():
		var wheel: MeshInstance3D = arm.get_child(1)
		check(is_equal_approx(wheel.global_position.y - wheel.mesh.top_radius, -2.0),
			"wheels touch the same runway plane")
	check(trim.port.visible and trim.starboard.visible, "steady tip lights")
	var flash := false
	var dark := false
	effects.gear_down = false
	plane.roll = 1.1
	plane.speed = 260
	for i in 120:
		effects.update(plane, true, camera, 1.0/60, true)
		flash = flash or trim.flash.visible
		dark = dark or not trim.flash.visible
	check(not trim.gear.visible, "wheels stowed")
	check(flash and dark, "flashing lights cycle")
	check(trim.mist.visible and effects.vapor.history.size() > 5, "condensation during turn")
	plane.roll = 0
	effects.update(plane, true, camera, 1.0/60, false)
	check(not trim.mist.visible, "mist dissipates on rollout")
	print("Airframe checks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
