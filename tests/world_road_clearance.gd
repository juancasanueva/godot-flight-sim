extends "res://tests/world_life.gd"
## Exercise the same worker path used by cached and downloaded streets.

const Terrain := preload("res://scenery/world/terrain.gd")
const SIZE := 640.0


func _initialize() -> void:
	var image := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	image.fill(Color8(128, 10, 0))
	# A ridge under the centre of a motorway in detail tile (1, 2).
	for x in [83, 84]:
		for z in [147, 148]:
			image.set_pixel(x, z, Color8(128, 60, 0))
	var data := image.save_png_to_buffer()
	_check_road(data, {}, Vector2i(1, 2), [9,20,40,10,80,0], 13.0)

	# The high-resolution local neighbour contributes an extra vertex halfway
	# along each boundary edge. Each one forms a ridge to the interior corner.
	var edge := PackedFloat32Array()
	for i in Terrain.PIXELS + 1:
		edge.append(60.0 if i % 2 else 10.0)
	_check_road(data, {"west": edge}, Vector2i(0, 1), [9,0,20,10,0,80], 6.5)
	_check_road(data, {"east": edge}, Vector2i(3, 1), [9,128,1,20,10,0,80], 6.5)
	_check_road(data, {"north": edge}, Vector2i(1, 0), [9,20,0,10,80,0], 6.5)
	_check_road(data, {"south": edge}, Vector2i(1, 3), [9,20,128,1,10,80,0], 6.5)
	_check_budget(data)
	quit(int(failed))


func _check_budget(data: PackedByteArray) -> void:
	var terrain := Terrain.new()
	check(terrain.build(data, SIZE * 4, {}), "Build dense tile terrain")
	var roads := PackedByteArray()
	for i in 128:
		roads += piece("transportation", 2, "motorway", [9,0,20,34,120,0,119,2,120,0,119,2])
	var job := Stream.Build.new()
	job.key = Vector3i(1, 2, 14)
	job.streets(roads, SIZE, terrain)
	if not job.valid or job.arrays.is_empty():
		check(false, "Missing dense road tile")
		return
	var count: int = job.arrays[Mesh.ARRAY_VERTEX].size()
	check(count > 31000 and count <= Vectors.ROAD_BUDGET, "Use the streamed road budget without exceeding it")
	for index in job.arrays[Mesh.ARRAY_INDEX]:
		if index < 0 or index >= count:
			check(false, "No references to discarded strips")
			break


func _check_road(data: PackedByteArray, edges: Dictionary, cell: Vector2i,
		geometry: Array, width: float) -> void:
	var terrain := Terrain.new()
	check(terrain.build(data, SIZE * 4, edges), "Build terrain")
	var job := Stream.Build.new()
	job.key = Vector3i(cell.x, cell.y, 14)
	var road := piece("transportation", 2, "motorway", geometry)
	job.streets(road, SIZE, terrain)
	if not job.valid or job.arrays.is_empty():
		check(false, "Missing road in detail tile %s" % cell)
		return
	var vertices: PackedVector3Array = job.arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = job.arrays[Mesh.ARRAY_INDEX]
	var styles: PackedVector2Array = job.arrays[Mesh.ARRAY_TEX_UV2]
	var area := 0.0
	var low := INF
	var high := -INF
	for i in range(0, indices.size(), 3):
		var a := vertices[indices[i]]
		var b := vertices[indices[i + 1]]
		var c := vertices[indices[i + 2]]
		area += absf((b - a).cross(c - a).y) * 0.5
		for p: Vector3 in [a, b, c, (a + b + c) / 3.0, (a + b) / 2.0, (b + c) / 2.0, (c + a) / 2.0]:
			var clearance := p.y - terrain.height_at(p.x + cell.x * SIZE, p.z + cell.y * SIZE)
			low = minf(low, clearance)
			high = maxf(high, clearance)
	check(absf(area - 400.0 * width) < 0.01, "Keep the clipped strip intact")
	check(low > 0.34 and high < 0.36, "Detail tile %s: clearance %.3f to %.3f m" % [cell, low, high])
	check(styles.count(Vector2(0, 6.5)) == vertices.size(), "Keep the radius across drape cuts")
