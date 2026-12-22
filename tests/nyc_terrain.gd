extends SceneTree
## No live HTTP. Mount the real pack and fly over a cached eastern neighbour.

const Geo := preload("res://scenery/nyc/geo.gd")
const City := preload("res://scenery/nyc/city/city.gd")
const Cache := preload("res://scenery/world/cache.gd")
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
	var midtown := Geo.project(-73.9857, 40.7484)
	check(city.stream == null and city.height_at(midtown.x, midtown.y) > 5.0, "Offline DEM at spawn")
	for p in [Geo.project(-74.05, 40.676), Geo.project(-74.02, 40.74), Geo.project(-73.997, 40.703)]:
		check(city.height_at(p.x, p.y) == 0.0, "Harbor, Hudson and East River stay open")
	check(city.map_texture.get_size() == Vector2(1792, 1536), "Cockpit map aligned with terrain")
	check(city.elevation.get_size() == city.map_texture.get_size(), "Wave texture alignment")
	check(city.find_children("Skyline_*", "MeshInstance3D", false, false).size() > 100, "Permanent skyline")
	var tower := Geo.world(-73.982524, 40.765380, 150.0)
	check(city.contact(tower), "A tower on 57th Street solid before local batches load")
	check(not city.contact(tower + Vector3.UP * 400.0), "Clear above tower")
	check(not city.contact(Geo.world(-73.98566, 40.74844, 80)), "Empire State model reserve")
	check_bridges(city)
	await check_detail(city)
	await check_stream(city)
	city.free()
	quit(int(failed))


func check_bridges(city: City) -> void:
	var landmarks := preload("res://scenery/nyc/landmarks/landmarks.gd").new()
	root.add_child(landmarks)
	landmarks.setup(city)
	for span in landmarks._bridges:
		var data: Dictionary = span.get_meta("extras")
		var hits := 0
		for x in range(0, int(data.profile[6]), 3):
			var deck := landmarks._deck(data.profile, x)
			for lane in [-0.48, 0.0, 0.48]:
				var p := span.transform * Vector3(x, deck, lane * data.width)
				if city.contact(p):
					hits += 1
		check(hits == 0, "%s: %d deck samples intersect buildings" % [span.name, hits])
	landmarks.free()


func check_detail(city: City) -> void:
	var camera := Camera3D.new()
	camera.position = Geo.world(-73.97, 40.758, 220)
	root.add_child(camera)
	city.set_quality(1)
	city.set_draw_distance(1.0)
	var cell := "Cell_13_9"
	for frame in 500:
		await process_frame
		if city.has_node(cell):
			break
	var block := city.get_node_or_null(cell) as MeshInstance3D
	check(block != null and block.mesh.get_surface_count() == 1, "Real residential blocks and roads")
	if block:
		var traffic := block.get_node_or_null("Traffic") as MultiMeshInstance3D
		var lights := block.get_node_or_null("Streetlights") as MultiMeshInstance3D
		check(block.has_node("Trees"), "Mapped canopy")
		check(traffic != null and traffic.multimesh.instance_count >= 1000, "Busy Midtown traffic")
		check(lights != null and lights.multimesh.instance_count > 10, "Street lighting")
		city.set_traffic_time(15.5)
		city.set_street_weather(0.75, 1.0)
		if traffic and lights:
			var routes: Texture2D = traffic.material_override.get_shader_parameter("routes")
			check(routes.get_height() > 300, "Traffic spread across Midtown streets")
			check(traffic.material_override.get_shader_parameter("elapsed") == 15.5, "Replay clock")
			check(lights.visible and lights.material_override.get_shader_parameter("night") == 1.0, "After dark")
			check(city.facades.get_shader_parameter("wetness") == 0.75, "Wet pavement")
			check(city.facades.get_shader_parameter("avenues") == true, "Lane paint enabled locally")
			city.set_street_weather(0, 0)
			check(not lights.visible, "Dawn turns street lighting off")
			var near := camera.position
			camera.position.y = 3400.0
			await process_frame
			await process_frame
			var distant := traffic.multimesh.visible_instance_count
			check(distant > 0 and distant < 400, "Distant fleet is thinned, not hidden")
			camera.position = near
			await process_frame
			await process_frame
			check(traffic.multimesh.visible_instance_count >= 1000, "Street density recovers on descent")
	camera.position = Geo.world(-74.18, 40.7, 500)
	await process_frame
	await process_frame
	check(not city.has_node(cell), "Cut evicts old district")
	camera.free()


func check_stream(city: City) -> void:
	city.set_world_mode(1)
	var stream := city.stream
	check(not stream.source.online, "Cache mode")
	check(stream.key_at(Vector3.ZERO, 12) == Vector3i(1206,1540,12), "NYC Mercator origin")
	check(stream.key_at(Vector3.ZERO, 14) == Vector3i(4824,6160,14), "Detail origin")
	var east := Vector3i(1210,1540,12)
	var camera := Vector3(Geo.BOUNDS.end.x + 500, 300, 500)
	check(stream.key_at(camera, 12) == east and not stream.covered(camera), "Missing outer tile")
	check(not stream.covered(Vector3(-1500, 0, 34700)), "SF approach not present in NYC")
	var cache := Cache.new("user://nyc-terrain-%d" % Time.get_ticks_usec())
	stream.source._cache = cache
	var png := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	png.fill(Color8(128, 85, 0))
	cache.store(east, png.save_png_to_buffer())
	for i in 500:
		stream.update(camera, camera, 1)
		if stream.covered(camera):
			break
		await process_frame
	check(city.height_at(camera.x, camera.z) == 85, "Real worker publication at the eastern edge")
	var edge := Geo.BOUNDS.end.x
	check(absf(city.height_at(edge - 0.1, 500) - city.height_at(edge + 0.1, 500)) < 2, "Stitched seam")
	for key in stream.resident:
		check(not Geo.TILES.has_point(Vector2i(key.x, key.y)), "No online overlays on the local region")
	city.set_world_mode(2)
	check(city.stream.source.online and city.stream.covered(Vector3.ZERO), "Online source still honors the pack")
	city.set_world_mode(0)
	check(not city.stream and city.height_at(camera.x, camera.z) == 0, "Return to offline")
