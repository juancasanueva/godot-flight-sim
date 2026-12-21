extends SceneTree
## Infilled districts: favelas, tall beachfront, drawable and clear of roads.
const City := preload("res://scenery/rio/terrain/city.gd")
const Geo := preload("res://scenery/rio/geo.gd")
const RioBlock := preload("res://scenery/rio/terrain/block.gd")
const OUTLINES := preload("res://scenery/rio/landmarks/outlines.json")
const WALKS := preload("res://scenery/rio/beach/walks.json")
const Reserves := preload("res://scenery/rio/landmarks/reserves.gd")
var failed := false
var side := Geo.WIDTH / 4.0


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _run() -> void:
	var city := City.new()
	root.add_child(city)
	# Mapped buildings alone left most northern districts with under ten.
	for place in [["Rocinha", -43.2475, -22.988, 3000], ["Alemão", -43.272, -22.863, 4000],
			["Madureira", -43.336, -22.874, 3500], ["Copacabana", -43.186, -22.969, 2500]]:
		var key := _cell(place[1], place[2])
		var count := _buildings(city, key).size()
		print("%s: %d buildings" % [place[0], count])
		check(count > place[3], "%s has only %d buildings" % [place[0], count])
	_check_favela(city)
	_check_beachfront(city)
	_check_promenade(city)
	_check_skyline(city)
	_check_budget(city)
	_check_roads(city)
	_check_outlines(city)
	city.free()
	quit(int(failed))


func _cell(lon: float, lat: float) -> Vector2i:
	return Vector2i(((Geo.project(lon, lat) - Geo.BOUNDS.position) / side).floor())


func _buildings(city: City, key: Vector2i) -> Array:
	var result := []
	for records: PackedVector3Array in [city._survey[key][0], city._survey[key][4]]:
		var i := 0
		while i < records.size():
			var center := Vector2.ZERO
			for j in int(records[i].x):
				center += Vector2(records[i + 1 + j].x, records[i + 1 + j].y) / records[i].x
			result.append([center, records[i].y, i])
			i += 1 + int(records[i].x)
	return result


# The shader recognises brick houses by an odd eighth in their height.
func _check_favela(city: City) -> void:
	var key := _cell(-43.2475, -22.988)
	var center := Geo.project(-43.2475, -22.988) - Geo.BOUNDS.position - Vector2(key) * side
	var brick := 0
	for building in _buildings(city, key):
		var eighth := fposmod(building[1] * 4.0, 1.0)
		if building[0].distance_to(center) < 220.0:
			brick += int(absf(eighth - 0.5) < 0.02)
	print("Rocinha: %d brick houses within 220 m" % brick)
	check(brick > 600, "Dense houses in Rocinha")


func _check_beachfront(city: City) -> void:
	var key := _cell(-43.186, -22.969)
	var heights := []
	var center := Geo.project(-43.186, -22.969) - Geo.BOUNDS.position - Vector2(key) * side
	for building in _buildings(city, key):
		if building[0].distance_to(center) < 350.0:
			heights.append(building[1])
	heights.sort()
	print("Copacabana: median height %.1f m of %d" % [heights[heights.size() / 2], heights.size()])
	check(heights[heights.size() / 2] > 20.0, "Copacabana is a district of apartment blocks")


# Towers belong across the avenue, not among the kiosks.
func _check_promenade(city: City) -> void:
	var tall := 0
	for walk: Dictionary in WALKS.data:
		for i in range(0, walk.points.size(), 3):
			var p := Geo.project(walk.points[i], walk.points[i + 1])
			for side_step in 8:
				var q := p + Vector2.from_angle(side_step * TAU / 8) * 10.0
				tall += int(city.contact(Vector3(q.x, city.height_at(q.x, q.y) + 12.0, q.y)))
	check(tall == 0, "%d samples of the promenade lie inside buildings" % tall)


# A building beyond the vertex budget would be solid but invisible.
func _check_budget(city: City) -> void:
	for key: Vector2i in city._survey:
		var records: PackedVector3Array = city._survey[key][0]
		var vertices := 0
		var i := 0
		while i < records.size():
			vertices += 5 * int(records[i].x)
			i += 1 + int(records[i].x)
		check(vertices <= RioBlock.WALLS, "Invisible buildings in %s" % key)


# Every tower drawn in the skyline is also solid.
func _check_skyline(city: City) -> void:
	var key := _cell(-43.186, -22.969)
	var towers: PackedVector3Array = city._survey[key][4]
	var hits := 0
	var count := 0
	var i := 0
	while i < towers.size():
		var center := Vector2.ZERO
		for j in int(towers[i].x):
			center += Vector2(towers[i + 1 + j].x, towers[i + 1 + j].y) / towers[i].x
		if towers[i].x == 4.0:
			var p := center + Vector2(key) * side + Geo.BOUNDS.position
			count += 1
			hits += int(city.contact(Vector3(p.x, city.height_at(p.x, p.y) + 15.0, p.y)))
		i += 1 + int(towers[i].x)
	print("Copacabana: %d of %d towers are solid" % [hits, count])
	check(count > 300 and hits > count * 0.97, "Towers without contact")


func _check_roads(city: City) -> void:
	var key := _cell(-43.336, -22.874)
	var buildings := _buildings(city, key)
	var roads: PackedVector2Array = city._survey[key][1]
	var blocked := 0
	for n in range(0, buildings.size(), 9):
		var p: Vector2 = buildings[n][0]
		var i := 0
		while i < roads.size():
			var end := i + int(roads[i].x)
			for j in range(i + 2, end + 1):
				if Geometry2D.get_closest_point_to_segment(p, roads[j - 1], roads[j]).distance_to(p) < absf(roads[i].y):
					blocked += 1
			i = end + 1
	check(blocked < 5, "%d sampled houses stand in the road" % blocked)


func _check_outlines(city: City) -> void:
	for index: String in OUTLINES.data:
		var site: Array = Reserves.SITES[int(index)]
		var key := _cell(site[0], site[1])
		var at := Geo.project(site[0], site[1]) - Geo.BOUNDS.position - Vector2(key) * side
		var buildings := _buildings(city, key)
		for flat: Array in OUTLINES.data[index]:
			var ring := PackedVector2Array()
			for i in range(0, flat.size(), 2):
				ring.append(at + Vector2(flat[i], flat[i + 1]))
			for building in buildings:
				check(not Geometry2D.is_point_in_polygon(building[0], ring), "Site %s still has a building" % index)
