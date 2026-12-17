extends SceneTree

var failed := false


func _initialize() -> void:
	call_deferred("_test")


func _check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _test() -> void:
	var bay := preload("res://scenery/bay.gd").new()
	var camera := Camera3D.new()
	root.add_child(camera)
	root.add_child(bay)

	# Independently decoded Terrarium samples: cliff, Presidio and base map.
	_check(absf(bay.height_at(-3200, -650) - 34.10) < 0.1, "Marin cliff")
	_check(absf(bay.height_at(100, 1715) - 68.59) < 0.1, "Presidio ridge")
	_check(absf(bay.height_at(6555, 3094) - 13.87) < 0.1, "Unchanged downtown")
	_check(bay.height_at(0, 0) == 0 and bay.height_at(40000, 0) == 0, "Sea level")

	var cliff := _patch_at(bay, Vector3(-3200, 34, -650))
	_check(cliff != null, "Missing terrain at the headlands")
	if cliff:
		_check(cliff.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF,
			"Terrain shadows")
		var steps: Array[float] = []
		for distance in [0, 2500, 6000, 18000]:
			camera.position = cliff.position + Vector3(distance, 120, 0)
			await process_frame
			await process_frame
			steps.append(_spacing(cliff))
		print("Terrain sample spacing (m): ", steps)
		_check(steps[0] < 4.0, "High resolution close to cliff")
		for i in range(1, steps.size()):
			_check(steps[i] > steps[i - 1], "Progressive terrain LOD")
		_check(bay.has_method("set_aircraft_focus"), "Missing aircraft terrain focus")
		if bay.has_method("set_aircraft_focus"):
			# The camera stays over the Presidio while a replay jet crosses Marin.
			camera.position = Vector3(100, 120, 1715)
			var ridge := _patch_at(bay, camera.position)
			var jet := cliff.position + Vector3.UP * 100.0
			bay.set_aircraft_focus(jet)
			await process_frame
			await process_frame
			_check(_spacing(cliff) < 2.0, "Low pass keeps the finest grid at the jet")
			_check(ridge != null and _spacing(ridge) < 2.0, "Camera retains its fine grid")
			_check(absf(bay.height_at(-3200, -650) - 34.10) < 0.1, "Unchanged flight clearance")

			jet.x += cliff.mesh.size.x * 0.5 + 350.0
			bay.set_quality(0)
			bay.set_aircraft_focus(jet)
			await process_frame
			await process_frame
			var performance := _spacing(cliff)
			bay.set_quality(2)
			await process_frame
			await process_frame
			_check(_spacing(cliff) < performance, "Ultra extends the jet footprint without movement")
			jet.y = 4500.0
			bay.set_aircraft_focus(jet)
			await process_frame
			await process_frame
			_check(_spacing(cliff) > 10.0, "Climbing releases the second fine grid")
	bay.queue_free()
	camera.queue_free()
	await process_frame
	quit(1 if failed else 0)


func _patch_at(bay: Node3D, point: Vector3) -> MeshInstance3D:
	for patch in bay.get_children():
		if patch is MeshInstance3D and patch.mesh is PlaneMesh:
			if patch.custom_aabb.has_point(point - patch.position):
				return patch
	return null


func _spacing(patch: MeshInstance3D) -> float:
	var mesh: PlaneMesh = patch.mesh
	return mesh.size.x / (mesh.subdivide_width + 1)
