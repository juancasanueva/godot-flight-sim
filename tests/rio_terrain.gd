extends SceneTree
## Mount the shipped Rio survey without a network or persistent world cache.

const Geo := preload("res://scenery/rio/geo.gd")
const City := preload("res://scenery/rio/terrain/city.gd")
const Reserves := preload("res://scenery/rio/landmarks/reserves.gd")
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _run() -> void:
	var city := City.new()
	root.add_child(city)
	check(not city.stream and city._survey.size() == 576, "Complete offline survey")
	check(city.map_texture.get_size() == Vector2(Geo.TILES.size * 256), "Chart extent")
	check(city.elevation.get_size() == city.map_texture.get_size(), "Wave texture alignment")
	check(city.find_children("Skyline_*", "MeshInstance3D", false, false).size() > 10, "Persistent skyline")
	for point in [Geo.project(-43.155, -22.87), Geo.project(-43.212, -22.973), Geo.project(-43.18, -22.98)]:
		check(city.height_at(point.x, point.y) == 0.0, "Bay, lagoon and ocean at sea level: %s" % point)
	for site in [[-43.21049, -22.95191, 640], [-43.156643, -22.949537, 320], [-43.183, -22.969, 1]]:
		var p := Geo.project(site[0], site[1])
		check(city.height_at(p.x, p.y) > site[2], "Corcovado, Sugarloaf and Copacabana: %s" % p)
	check(city.contact(Geo.world(-43.17815, -22.90962, 120)), "Downtown tower collision before streaming")
	_check_summits(city)
	var camera := Camera3D.new()
	camera.position = Geo.world(-43.181, -22.907, 200)
	root.add_child(camera)
	var key := Vector2i((Vector2(camera.position.x, camera.position.z) - Geo.BOUNDS.position) / (Geo.WIDTH / 4))
	var path := "Cell_%d_%d" % [key.x, key.y]
	for frame in 500:
		await process_frame
		if city.has_node(path):
			break
	var block := city.get_node_or_null(path) as MeshInstance3D
	check(block and block.mesh.get_surface_count() == 1, "Buildings and roads around Centro")
	if block:
		var traffic := block.get_node_or_null("Traffic") as MultiMeshInstance3D
		var lights := block.get_node_or_null("Streetlights") as MultiMeshInstance3D
		check(block.has_node("Trees"), "Mapped canopy")
		check(traffic != null and traffic.multimesh.instance_count > 100, "Centro traffic")
		city.set_traffic_time(15.5)
		city.set_street_weather(0.75, 1.0)
		check(lights != null and lights.visible and lights.multimesh.instance_count > 10, "Street lighting")
		check(traffic and traffic.material_override.get_shader_parameter("elapsed") == 15.5, "Replay clock")
		check(city.facades.get_shader_parameter("wetness") == 0.75, "Wet pavement")
	camera.free()
	city.free()
	quit(int(failed))


func _check_summits(city: City) -> void:
	var districts := {}
	for site in Reserves.SITES:
		var point := Geo.project(site[0], site[1])
		var ground := city.height_at(point.x, point.y)
		check(not city.contact(Vector3(point.x, ground + 1, point.y)), "Landmark reserve: %s" % point)
		var key := Vector2i((point - Geo.BOUNDS.position) / (Geo.WIDTH / 4))
		if not districts.has(key):
			var district := city._new_block(key)
			district.build_tile(city._survey[key], city._heights)
			districts[key] = district
		var cell: City.Block = districts[key]
		var count := 0
		for batch in cell.stands if cell.stands else []:
			for i in range(0, batch.size(), 16):
				var p := cell.origin + Vector2(batch[i+3], batch[i+11])
				if point.distance_to(p) < site[2] + 5.0:
					check(false, "Tree inside a summit or cable station: %s" % p)
				count += 1
		# The later sites are in the city.
		check(count > 1000 or Reserves.SITES.find(site) > 4, "Surrounding slopes retain their forest")
