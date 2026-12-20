extends SceneTree

var failed := false

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	call_deferred("test")


func test() -> void:
	var plane = preload("res://flight/motion.gd").new()
	plane.spawn(Vector3.ZERO, 0)
	plane.speed = 250
	plane.roll = 1.2
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.position = Vector3(7, 4, 15)
	camera.look_at(Vector3.BACK * 4)
	var jet := preload("res://models/jet.glb").instantiate()
	root.add_child(jet)
	var effects = preload("res://flight/effects.gd").new()
	jet.add_child(effects)
	var wake = effects.vapor
	var plume = effects.plume
	var origin: Vector3 = plume.position + Vector3.FORWARD * plume.get_aabb().size.z * 0.5
	check(origin.is_equal_approx(Vector3(0, -0.04, 6.99)), "Pacific Haze retains its original glow position")
	plume.hide()
	check(plume.get_child_count() == 1 and not plume.get_child(0).is_visible_in_tree(),
		"Hiding the hangar plume also hides heat distortion")
	plume.show()
	effects.update(plane, true, camera, 0.02, false)
	var low: float = effects.shimmer.get_shader_parameter("thrust")
	plane.throttle = 1
	effects.update(plane, true, camera, 0.02, false)
	var strip: PackedVector3Array = wake.mesh.surface_get_arrays(1)[Mesh.ARRAY_VERTEX]
	var wingtip: Vector3 = plane.attitude() * Vector3(4.89, effects.trim.port.position.y, 3.64)
	check(((strip[0] + strip[1]) * 0.5).distance_to(wingtip) < 0.01, "Pacific Haze retains its trail origin")
	var glow := plume.mesh.surface_get_material(0) as ShaderMaterial
	check(glow != null and glow.get_shader_parameter("heat") > 0.9 and
		effects.shimmer.get_shader_parameter("thrust") > low, "Throttle drives plume and distortion")
	check(effects.trim.mist.visible and effects.trim.mist.get_child_count() == 2, "Both wings")
	for veil in effects.trim.mist.get_children():
		var bounds: AABB = veil.get_aabb()
		check(bounds.position.y < 0 and bounds.end.y > 0.3 and bounds.size.z > 3.0, "Mist curls over leading edge")
	await process_frame
	await process_frame
	plane.roll = 0
	effects.update(plane, true, camera, 1.5, false)
	check(not effects.trim.mist.visible and not wake.history.is_empty(), "Wake persists on rollout")
	var still := drift(plane, camera, wake, Vector3.ZERO)
	var blowing := drift(plane, camera, wake, Vector3.RIGHT * 6)
	check(is_equal_approx(blowing.x - still.x, 6.0), "Older vapor follows world wind")
	var age: float = wake.elapsed
	var phase: float = glow.get_shader_parameter("airflow_time")
	effects.update(plane, false, camera, 1.0, false)
	check(wake.elapsed == age and effects.trim.mist.visible and
		glow.get_shader_parameter("airflow_time") == phase and
		effects.shimmer.get_shader_parameter("airflow_time") == phase, "Photo mode freezes airflow")
	wake.clear()
	check(wake.history.is_empty() and wake.elapsed == 0 and
		wake.mesh.get_surface_count() == 0, "Replay reset")
	drift(plane, camera, wake, Vector3.ZERO)
	plane.roll = 0
	wake.advance(plane, camera, 10.0, false)
	check(wake.history.is_empty() and wake.mesh.get_surface_count() == 0, "Wake expires")
	jet.queue_free()
	await process_frame
	await process_frame
	await create_timer(0.1).timeout
	print("Airflow: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func drift(plane: RefCounted, camera: Camera3D, wake: MeshInstance3D, wind: Vector3) -> Vector3:
	wake.clear()
	wake.wind = wind
	plane.roll = 1.2
	for tick in 61:
		plane.position = Vector3.FORWARD * tick * 4
		wake.advance(plane, camera, 1.0/60, false)
	var positions: PackedVector3Array = wake.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	return (positions[-1] + positions[-2]) * 0.5
