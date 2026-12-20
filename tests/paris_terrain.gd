extends SceneTree
## Mount the shipped survey without a network or persistent world cache.

const Geo := preload("res://scenery/paris/geo.gd")
const City := preload("res://scenery/paris/terrain/city.gd")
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
	check(not city.stream and city._survey.size() == 1024, "Full offline survey")
	check(city.map_texture.get_size() == Vector2(Geo.TILES.size * 256), "Chart extent")
	check(city.elevation.get_size() == city.map_texture.get_size(), "Wave texture alignment")
	check(city.find_children("Skyline_*", "MeshInstance3D", false, false).size() > 50, "Persistent skyline")
	check(city.contact(Geo.world(2.235086, 48.88901, 100)), "La Défense collision before streaming")
	check(not city.contact(Geo.world(2.2945, 48.8583, 10)), "Eiffel Tower reserve")
	var facade := Geo.world(2.34990, 48.85297, 16) + Vector3(-58.82, 0, -30.47)
	check(not city.contact(facade), "Notre-Dame façade clear of survey buildings")
	var concorde := Geo.world(2.321130, 48.865477, 0)
	concorde.y = city.height_at(concorde.x, concorde.z)
	check(not city.contact(concorde + Vector3(3.5, 0.5, 0)), "Concorde survey plinth removed")
	check(not city.contact(concorde + Vector3.UP * 20), "Concorde survey tower removed")
	for point in [Geo.project(2.2911, 48.8599), Geo.project(2.3097, 48.8637)]:
		check(city.height_at(point.x, point.y) == 0.0, "Navigable Seine: %s" % point)
	for point in [Geo.project(2.3461, 48.8556), Geo.project(2.3567, 48.8515)]:
		check(city.height_at(point.x, point.y) > 0.0, "River island: %s" % point)
	var summit := Geo.project(2.34306, 48.88670)
	check(city.height_at(summit.x, summit.y) > 85.0, "Montmartre is not carved by fountains")
	var louvre := Geo.project(2.33586, 48.86061)
	check(city.height_at(louvre.x, louvre.y) > 10.0, "Louvre reflecting pools above river level")
	var camera := Camera3D.new()
	camera.position = Geo.world(2.295, 48.8738, 200)
	root.add_child(camera)
	var key := Vector2i((Vector2(camera.position.x, camera.position.z) - Geo.BOUNDS.position) / (Geo.WIDTH / 4))
	var path := "Cell_%d_%d" % [key.x, key.y]
	for frame in 500:
		await process_frame
		if city.has_node(path):
			break
	var block := city.get_node_or_null(path) as MeshInstance3D
	check(block and block.mesh.get_surface_count() == 1, "Buildings and roads around the Arc")
	if block:
		var traffic := block.get_node_or_null("Traffic") as MultiMeshInstance3D
		var lights := block.get_node_or_null("Streetlights") as MultiMeshInstance3D
		check(block.has_node("Trees"), "Mapped canopy")
		check(traffic != null and traffic.multimesh.instance_count > 500, "Champs-Élysées traffic")
		city.set_traffic_time(15.5)
		city.set_street_weather(0.75, 1.0)
		check(lights != null and lights.visible and lights.multimesh.instance_count > 10, "Street lighting")
		check(traffic and traffic.material_override.get_shader_parameter("elapsed") == 15.5, "Replay clock")
		check(city.facades.get_shader_parameter("wetness") == 0.75, "Wet pavement")

	camera.position = Geo.world(2.295, 48.8565, 200)
	key = Vector2i((Vector2(camera.position.x, camera.position.z) - Geo.BOUNDS.position) / (Geo.WIDTH / 4))
	path = "Cell_%d_%d/Trees" % [key.x, key.y]
	var count := 0
	for frame in 500:
		await process_frame
		if city.has_node(path):
			for batch in city.get_node(path).get_children():
				count += batch.multimesh.instance_count
			break
	var belfry := Geo.world(2.342974, 48.88716, 0)
	belfry.y = city.height_at(belfry.x, belfry.z)
	check(not city.contact(belfry + Vector3(6.5, 30, 0)), "No duplicate square Sacré-Cœur tower")
	check(not city.contact(belfry + Vector3.UP * 74), "No duplicate round Sacré-Cœur belfry")
	var skyline := city.get_node("Skyline_14_14") as MeshInstance3D
	var local := skyline.to_local(belfry)
	for vertex: Vector3 in skyline.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
		if Vector2(vertex.x - local.x, vertex.z - local.z).length() < 9:
			check(false, "Sacré-Cœur bell tower is drawn only by the landmark model")
			break
	var neighbor := Geo.world(2.341787, 48.88750, 0)
	neighbor.y = city.height_at(neighbor.x, neighbor.z)
	check(city.contact(neighbor + Vector3.UP * 30), "Nearby Montmartre tower retained")
	check(count > 500, "Dense canopy in the Champ de Mars cell")
	camera.free()
	city.free()
	quit(int(failed))
