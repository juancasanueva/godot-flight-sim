extends SceneTree

var failed := false


func _initialize() -> void:
	call_deferred("_test")


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _test() -> void:
	var bay := preload("res://scenery/bay.gd").new()
	root.add_child(bay)
	var counts := {}
	var distant := 0
	for batch in bay.get_children():
		if batch is not MultiMeshInstance3D or not batch.has_meta("district"):
			continue
		var kind: String = batch.get_meta("district")
		var mesh: MultiMesh = batch.multimesh
		if kind == "StreetFar":
			check(batch.visibility_range_begin == 2400 and batch.visibility_range_end >= 5000,
				"Arteries should reach the regional street horizon")
			distant += mesh.instance_count
		else:
			check(batch.visibility_range_end <= 2400 and mesh.mesh != null, "Local batches only")
		counts[kind] = counts.get(kind, 0) + mesh.instance_count
	check(counts.get("Street", 0) >= 5400, "Traffic streets and crossings")
	check(distant == counts.get("Street"), "Missing coarse street continuation")
	check(counts.get("Parked", 0) > 35000, "Curbside parking")
	var obstacles := preload("res://flight/obstacles.gd").new()
	obstacles.build(bay)
	for site in [Vector3(6372, 50, 1948), Vector3(5190, 65, 4521)]:
		site.y += bay.height_at(site.x, site.z)
		check(obstacles.contact(site, bay), "Landmark contact at " + str(site))
		check(not obstacles.contact(site + Vector3.UP * 60, bay), "Clear above landmark")
	print("District instances: ", counts)
	bay.queue_free()
	await process_frame
	quit(1 if failed else 0)
