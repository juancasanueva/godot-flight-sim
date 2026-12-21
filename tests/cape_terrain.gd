extends SceneTree
## Exercise the shipped survey, then cross into a cache-only neighbour.
const Geo := preload("res://scenery/cape/geo.gd")
const City := preload("res://scenery/cape/terrain/city.gd")
const Airports := preload("res://scenery/cape/airports/sites.gd")
const Source := preload("res://scenery/world/source.gd")
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _run() -> void:
	var city := City.new()
	city.fields = Airports.fields()
	root.add_child(city)
	check(not city.stream and city._survey.size() == 576, "Complete offline survey")
	check(city.map_texture.get_size() == Vector2(Geo.TILES.size * 256), "Chart extent")
	check(city.elevation.get_size() == city.map_texture.get_size(), "Wave texture alignment")
	check(city.find_children("Skyline_*", "MeshInstance3D", false, false).size() > 5, "Persistent skyline")
	for p in [Geo.project(18.46, -33.88), Geo.project(18.60, -34.13), Geo.project(18.32, -33.97)]:
		check(city.height_at(p.x, p.y) == 0.0, "Table Bay, False Bay and Atlantic: %s" % p)
	var mountain := Geo.project(18.425, -33.962)
	check(city.height_at(mountain.x, mountain.y) > 1000, "Table Mountain plateau")
	var dam := Geo.project(18.410, -33.977)
	check(city.height_at(dam.x, dam.y) > 700, "Mountain reservoirs must not excavate the plateau")
	check(not city.contact(Geo.world(18.58656, -34.04087, 500)), "No phantom kilometre-high roof on the Flats")
	check(city.contact(Geo.world(18.42346, -33.91893, 90)), "City Bowl tower collision before streaming")
	var terminal: Vector2 = city.fields[0].chart_origin + Vector2(-655, -524)
	check(city.contact(Vector3(terminal.x, 20, terminal.y)), "FACT terminal collision")
	check(not city.contact(Vector3(terminal.x, 60, terminal.y)), "Clear above the terminal")
	_check_suburbs(city)
	for hall in [[18.46064, -33.95806], [18.46159, -33.95733], [18.46179, -33.95935]]:
		var p: Vector2 = Geo.project(hall[0], hall[1])
		var ground := city.height_at(p.x, p.y)
		check(ground > 80 and ground < 140, "UCT terrace: %.0f m" % ground)
		check(not city.contact(Vector3(p.x, ground + 3, p.y)), "Modelled UCT halls replace the survey's")
	check(city.facades.get_shader_parameter("cape"), "Cape finishes on every facade")
	_check_roots(city)
	await _downtown(city)
	await _boundary(city)
	city.free()
	quit(int(failed))


# Streets without mapped buildings are lined with houses at bake time.
# Keep the carriageways open and stay within a proven district size.
func _check_suburbs(city: City) -> void:
	for site in [["Mitchells Plain", 18.615, -34.045], ["Gugulethu", 18.57, -33.985]]:
		var place: Vector2 = Geo.project(site[1], site[2]) - Geo.BOUNDS.position
		var records: Array = city._survey[Vector2i(place / (Geo.WIDTH / 4))]
		var shapes: PackedVector3Array = records[0]
		var centers := {}
		var houses := 0
		var i := 0
		while i < shapes.size():
			var corners := int(shapes[i].x)
			var center := Vector2.ZERO
			for j in range(i + 1, i + corners + 1):
				center += Vector2(shapes[j].x, shapes[j].y) / corners
			centers[Vector2i(center)] = true
			houses += 1
			i += corners + 1
		check(houses > 2500 and houses < 8500, "%s has houses: %d" % [site[0], houses])
		var roads: PackedVector2Array = records[1]
		var blocked := 0
		i = 0
		while i < roads.size():
			var end := i + int(roads[i].x)
			for j in range(i + 1, end + 1):
				if absf(roads[i].y) >= 3.0 and centers.has(Vector2i(roads[j])):
					blocked += 1
			i = end + 1
		check(blocked == 0, "%s streets stay clear: %d" % [site[0], blocked])


func _check_roots(city: City) -> void:
	# The steep Atlantic face has the largest height errors in the raw survey.
	var key := Vector2i(1, 16)
	var block := city._new_block(key)
	block.build_tile(city._survey[key], city._heights)
	var surface := City.Block.new(key, Geo)
	var origin := surface.origin
	surface._height = func(x: float, z: float):
		return city.height_at(origin.x + x, origin.y + z)
	var count := 0
	var gap := 0.0
	for batch in block.stands if block.stands else []:
		for i in range(0, batch.size(), 16):
			var point := Vector2(batch[i + 3], batch[i + 11])
			gap = maxf(gap, batch[i + 7] - surface._surface(point))
			count += 1
	check(count > 100 and gap <= 1.01, "Tree roots meet the cliffs; largest gap: %f" % gap)


func _downtown(city: City) -> void:
	var camera := Camera3D.new()
	camera.position = Geo.world(18.42, -33.923, 200)
	root.add_child(camera)
	var key := Vector2i((Vector2(camera.position.x, camera.position.z) - Geo.BOUNDS.position) / (Geo.WIDTH / 4))
	var path := "Cell_%d_%d" % [key.x, key.y]
	for frame in 500:
		await process_frame
		if city.has_node(path):
			break
	var block := city.get_node_or_null(path) as MeshInstance3D
	check(block and block.mesh.get_surface_count() == 1, "Buildings and roads in the City Bowl")
	if block:
		var traffic := block.get_node_or_null("Traffic") as MultiMeshInstance3D
		var lights := block.get_node_or_null("Streetlights") as MultiMeshInstance3D
		check(block.has_node("Trees"), "Mapped canopy")
		check(traffic != null and traffic.multimesh.instance_count > 100, "City Bowl traffic")
		city.set_street_weather(0.75, 1.0)
		check(lights != null and lights.visible and lights.multimesh.instance_count > 10, "Street lighting")
		check(city.facades.get_shader_parameter("wetness") == 0.75, "Wet pavement")
	camera.free()


func _boundary(city: City) -> void:
	city.set_world_mode(1)
	var stream := city.stream
	check(not stream.source.online, "Cache mode")
	var cache := Source.Cache.new("user://cape-test-%d" % Time.get_ticks_usec())
	stream.source._cache = cache
	var png := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	png.fill(Color8(128, 85, 0))
	var edge := Geo.BOUNDS.end.x
	var outside := Vector3(edge + 500, 300, 500)
	var key := stream.key_at(outside, 12)
	check(not stream.covered(outside), "Missing outer tile")
	cache.store(key, png.save_png_to_buffer())
	for frame in 500:
		stream.update(outside, outside, 1)
		if stream.covered(outside):
			break
		await process_frame
	check(is_equal_approx(city.height_at(outside.x, outside.z), 85), "Cached relief")
	check(absf(city.height_at(edge - 0.1, 500) - city.height_at(edge + 0.1, 500)) < 2, "Eastern seam")
	check(stream._requests.has(key + Source.PHOTO), "Plan satellite coverage outside the survey")
	city.set_world_mode(2)
	var source := city.stream.source
	check(source.online and city.stream.covered(Vector3.ZERO), "Online honours bundled area")
	check(source._tile_url(key).ends_with("/terrarium/12/2262/2459.png"), "Online terrain")
	var path := "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/"
	check(source._tile_url(key + Source.PHOTO) == path + "12/2459/2262.jpg", "EOX base photo")
	var detail := city.stream.key_at(outside, 14)
	check(source._tile_url(detail + Source.PHOTO) == path + "14/9836/9048.jpg", "EOX detail photo")
	city.set_world_mode(0)
	check(not city.stream, "Return to offline")
