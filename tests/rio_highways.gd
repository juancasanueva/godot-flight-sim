extends "res://tests/rio_roads.gd"
## Check actual road triangles, not just the source lines or the terrain sampler.

const Sites := preload("res://scenery/rio/airports/sites.gd")


func _run() -> void:
	var city := City.new()
	city.fields = Sites.fields()
	root.add_child(city)
	_read_relief(city)
	if DisplayServer.get_name() == "headless":
		relief = city._heights.image
	for key in [Vector2i(9, 7), Vector2i(10, 6), Vector2i(11, 7), Vector2i(11, 8), Vector2i(13, 11)]:
		var block := city._new_block(key)
		var roads: PackedVector2Array = city._survey[key][1]
		block.build_tile([PackedVector3Array(), roads], city._heights)
		_check(not block._roads_full, "Pavement budget exhausted in %s" % key)
		_check_surface(block.arrays, key)
		block.streets.begin_path()
		var fast := _highway_cars(block.streets)
		print(key, " motorway cars: ", fast, " of ", block.streets._cars.size())
		_check(fast > 40 and block.streets._cars.size() <= 1536, "Motorway traffic in %s" % key)
		if key == Vector2i(10, 6):
			var heights := _hits(block, Vector2(1360.271, 1488.432))
			_check(heights.size() > 0 and heights.min() >= 5.84 and heights.max() - heights.min() < .02,
				"Bridge drops at approach: %s" % [heights])
		if key == Vector2i(11, 7):
			_check(_hits(block, Vector2(1515, 1328)).size() == 1, "Overlapping carriageway markings")
	# A square bend used to leave an open outside corner and two inside faces.
	var bend := city._new_block(Vector2i(11, 7))
	bend.build_tile([PackedVector3Array(), PackedVector2Array([
		Vector2(3, 6), Vector2(90, 150), Vector2(150, 150), Vector2(150, 210)])], city._heights)
	for p in [Vector2(152, 147), Vector2(148, 153)]:
		_check(_hits(bend, p).size() == 1, "Bend coverage at %s" % p)
	# A bridge crossing a low street needs both surfaces, in either draw order.
	for sign in [-1, 1]:
		var crossing := city._new_block(Vector2i(11, 7))
		crossing.build_tile([PackedVector3Array(), PackedVector2Array([
			Vector2(2, 6 * sign), Vector2(300, 1630), Vector2(690, 1630),
			Vector2(2, -6 * sign), Vector2(487, 1420), Vector2(487, 1820)])], city._heights)
		var levels := _hits(crossing, Vector2(488, 1631))
		_check(levels.size() == 2 and levels.max() - levels.min() > 2.0,
			"Overpass must not cut through the road below: %s" % [levels])
	city.free()
	quit(int(failed))


func _check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _highway_cars(streets: City.Block.Streets) -> int:
	# The shader stores speed as trips/second. Only motorway routes exceed 18 m/s.
	var count := 0
	var lengths := {}
	for car in streets._cars:
		var row := roundi(car.r) * streets.SAMPLES
		if not lengths.has(row):
			var length := 0.0
			for i in range(row, row + streets.SAMPLES - 1):
				var u := streets._rows[i]
				var v := streets._rows[i + 1]
				length += Vector2(u.r, u.b).distance_to(Vector2(v.r, v.b))
			lengths[row] = length
		if lengths[row] * absf(car.b) > 18:
			count += 1
	return count


func _hits(block: City.Block, point: Vector2) -> Array[float]:
	var hits: Array[float] = []
	var indices: PackedInt32Array = block.arrays[Mesh.ARRAY_INDEX]
	var v: PackedVector3Array = block.arrays[Mesh.ARRAY_VERTEX]
	var styles: PackedVector2Array = block.arrays[Mesh.ARRAY_TEX_UV2]
	for i in range(0, indices.size(), 3):
		if styles[indices[i]].y < 6:
			continue
		var a := v[indices[i]]
		var b := v[indices[i + 1]]
		var c := v[indices[i + 2]]
		var x := Vector2(a.x, a.z) - point
		var y := Vector2(b.x, b.z) - point
		var z := Vector2(c.x, c.z) - point
		var area := (y - x).cross(z - x)
		if absf(area) < .0001:
			continue
		var weights := Vector3(y.cross(z), z.cross(x), x.cross(y)) / area
		if minf(weights.x, minf(weights.y, weights.z)) > -.001:
			hits.append(weights.dot(Vector3(a.y, b.y, c.y)))
	return hits
