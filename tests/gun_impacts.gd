extends "res://tests/lighting.gd"


func test() -> void:
	screen.size = Vector2i(960, 540)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	var camera := Camera3D.new()
	camera.position = Vector3(0, 7, 23)
	screen.add_child(camera)
	camera.look_at(Vector3(0, 2, 0))
	var impacts := preload("res://flight/gunnery/impacts.gd").new()
	var sky := preload("res://sky/weather.gd").new()
	impacts.ocean = sky.ocean
	screen.add_child(sky)
	screen.add_child(impacts)
	sky.free()

	var hits: Array[Dictionary] = []
	for surface in ["water", "ground", "concrete", "metal", "explosion"]:
		hits.append({"surface": surface, "time": 8.0, "position": Vector3(8 * hits.size() - 16, 0, 0),
			"normal": Vector3.BACK if surface == "concrete" else Vector3.UP,
			"velocity": Vector3(250, -360, -500)})
	impacts.draw_hits(hits, 8.18)
	var batch: MultiMesh = impacts.get_child(0).multimesh
	check(batch.visible_instance_count == 5, "One batch draws the five distinct impacts")
	await shot("gun_burst")
	var burst: PackedByteArray
	if DisplayServer.get_name() != "headless":
		burst = screen.get_texture().get_image().get_data()
		var surfaces := {}
		for i in hits.size():
			var pose := batch.get_instance_transform(i)
			check(pose.origin == hits[i].position and pose.basis.y == hits[i].normal, "Orient to contact")
			var data := batch.get_instance_custom_data(i)
			check(is_equal_approx(data.r, .18), "Particles start at the requested replay age")
			surfaces[data.g] = true
		check(surfaces.size() == 5, "Each material receives its own particle response")

	impacts.draw_hits(hits, 8.43)
	await shot("gun_column")
	impacts.draw_hits(hits, 8.85)
	await shot("gun_plumes")
	impacts.draw_hits(hits, 12.25)
	check(batch.visible_instance_count == 2, "Only the bullet hole and impact mark persist")
	await shot("gun_scars")
	impacts.draw_hits(hits, 14.0)
	check(not impacts.visible and batch.visible_instance_count == 0, "Marks decay")
	impacts.draw_hits(hits, 7.99)
	check(not impacts.visible, "Seeking before impact suppresses future hits")
	impacts.draw_hits(hits, 8.18)
	check(impacts.visible and batch.visible_instance_count == 5, "Rewind restores particles")
	if DisplayServer.get_name() != "headless":
		await shot("gun_rewind")
		check(screen.get_texture().get_image().get_data() == burst, "A seek reconstructs the same image")
	var flood: Array[Dictionary] = []
	for i in batch.instance_count + 10:
		flood.append(hits[0])
	impacts.draw_hits(flood, 8.0)
	check(batch.visible_instance_count == batch.instance_count, "Burst size stays bounded")
	impacts.draw_hits([], 8.0)
	check(not impacts.visible and batch.visible_instance_count == 0, "Reset clears stale hits")
	quit(1 if failed else 0)
