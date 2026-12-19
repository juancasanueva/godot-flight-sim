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
	var row := 0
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
		if kind == "QueenAnne" and DisplayServer.get_name() != "headless":
			for i in mesh.instance_count:
				var p := mesh.get_instance_transform(i).origin
				if Rect2(3995, 4839, 17, 43).has_point(Vector2(p.x, p.z)):
					row += 1
	check(counts.get("QueenAnne", 0) > 100, "Gables around Haight")
	if DisplayServer.get_name() != "headless":
		check(row >= 6, "Gabled row facing Alamo Square")
	check(counts.get("Italianate", 0) > 40, "Flat cornices around Pacific Heights")
	for kind in ["Balcony", "Condenser", "Terrace"]:
		check(counts.get(kind, 0) > 50, kind + " missing from city blocks")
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
