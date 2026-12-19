extends SceneTree

const Vectors := preload("res://scenery/world/vectors.gd")
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func slope(x: float, z: float) -> float:
	check(x >= 0 and x <= 100 and z >= 0 and z <= 100, "Sample inside the tile")
	return x * 0.1 + z * 0.2


# Small protobuf fields with one-byte lengths. Put features before their tag tables.
func field(key: int, data: PackedByteArray) -> PackedByteArray:
	return PackedByteArray([key, data.size()]) + data


func layer(name: String, kind: int, geometry: Array, key: String, value: PackedByteArray) -> PackedByteArray:
	var feature := PackedByteArray([18, 2, 0, 0, 24, kind]) + field(34, geometry)
	var body := field(10, name.to_ascii_buffer()) + field(18, feature)
	body += field(26, key.to_ascii_buffer()) + field(34, value)
	return field(26, body + PackedByteArray([40, 100, 120, 2]))


# Repeat the feature in a single layer, retaining its original tag table.
func dense(single: PackedByteArray, count: int) -> PackedByteArray:
	var start := 4 + single[3]
	var end := start + 2 + single[start+1]
	var body := single.slice(2,start)
	var feature := single.slice(start,end)
	for i in count:
		body.append_array(feature)
	body.append_array(single.slice(end))
	var prefix := PackedByteArray([26])
	var n := body.size()
	while n >= 128:
		prefix.append(128 | (n & 127))
		n >>= 7
	prefix.append(n)
	return prefix + body


func check_textures(arrays: Array) -> void:
	if arrays[Mesh.ARRAY_TEX_UV] == null or arrays[Mesh.ARRAY_TEX_UV2] == null:
		check(false, "Missing metre coordinates and building styles")
		return
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var styles: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	check(uv.size() == vertices.size() and styles.size() == vertices.size(), "Texture attributes per vertex")
	check(styles[0].x != 0 and styles[0].y == 12, "Roof carries building style and height")
	for i in vertices.size():
		if vertices[i].z > 40:
			check(styles[i] == Vector2.ZERO, "Asphalt has no glazing or roof texture")
		else:
			check(styles[i] == styles[0], "One style across the whole building")
			if i < 4:
				check(uv[i].abs().is_equal_approx(Vector2(10, 10)), "Centre roof texture on footprint")
			else:
				check(is_equal_approx(uv[i].y, vertices[i].y - 9), "Storeys start at local grade")
	for i in range(4, 20, 4):
		check(is_equal_approx(uv[i+1].x - uv[i].x, 20), "Wall texture follows edge in metres")


func _initialize() -> void:
	var vectors := Vectors.new()
	# Square from (10,10) to (30,30), float render_height of 12 m.
	var house := layer("building", 3, [9,20,20,26,40,0,0,40,39,0,15], "render_height", [21,0,0,64,65])
	# Buffered road from (-5,55) to (105,55), including a multibyte delta.
	var road := layer("transportation", 2, [9,9,110,10,220,1,0], "class", field(10, "primary".to_ascii_buffer()))
	check(vectors.build(house + road, 100, slope), "Decode OpenMapTiles geometry")
	if not vectors.arrays.is_empty():
		var vertices: PackedVector3Array = vectors.arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = vectors.arrays[Mesh.ARRAY_NORMAL]
		check(vertices.size() == normals.size() and vertices.size() == vectors.arrays[Mesh.ARRAY_COLOR].size(), "Batched attributes")
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, vectors.arrays)
		check(mesh.get_surface_count() == 1, "One renderable surface")
		check_textures(vectors.arrays)
		var walls := 0
		var roof := 0
		var street := Rect2()
		for i in vertices.size():
			var p := vertices[i]
			var ground := slope(p.x, p.z)
			if p.z > 40:
				check(p.y > ground and p.y < ground + 1, "Road follows terrain")
				var point := Vector2(p.x, p.z)
				street = Rect2(point, Vector2.ZERO) if street == Rect2() else street.expand(point)
			elif normals[i].y > 0.9:
				check(is_equal_approx(p.y, 21), "Level roof above highest corner")
				roof += 1
			elif p.y <= ground:
				walls += 1
		check(walls >= 4 and roof >= 4, "Building reaches the ground")
		check(street.position.x == 0 and street.size.x == 100 and street.size.y > 4, "Clip road to tile")
		print("Vector tile: ", vertices.size(), " vertices, road bounds ", street)
	else:
		check(false, "Missing buildings and roads")
	# A second 20 m square, rotated along a (12,16) edge.
	var rotated := layer("building", 3, [9,80,40,26,24,32,31,24,23,31,15], "render_height", [40,12])
	check(vectors.build(house + rotated, 100, slope), "Decode adjacent buildings")
	if vectors.arrays[Mesh.ARRAY_TEX_UV2] != null:
		var styles: PackedVector2Array = vectors.arrays[Mesh.ARRAY_TEX_UV2]
		var uv: PackedVector2Array = vectors.arrays[Mesh.ARRAY_TEX_UV]
		check(styles[0] != styles[20], "Separate footprints vary in finish")
		for i in range(20, 24):
			check(uv[i].abs().is_equal_approx(Vector2(10, 10)), "Align roof courses to rotated building")
		check(vectors.build(rotated + house, 100, slope), "Rebuild in reverse order")
		check(vectors.arrays[Mesh.ARRAY_TEX_UV2][0] == styles[20], "Finish independent of decode order")
	# A dense first layer must not starve the second, in either order.
	for data in [dense(house, 8000) + road, dense(road, 8000) + house]:
		check(vectors.build(data, 100, slope), "Decode dense tile")
		if not vectors.arrays.is_empty():
			var colors: PackedColorArray = vectors.arrays[Mesh.ARRAY_COLOR]
			check(colors.size() <= Vectors.MAX_VERTICES, "Bound total tile vertices")
			check(colors.has(Vectors.ROOF) and colors.has(Vectors.ROAD), "Keep buildings and roads on dense tiles")
		else:
			check(false, "Missing dense tile geometry")
	# Buffered building crosses the west edge; the outer ring must survive clipping.
	var buffered := layer("building", 3, [9,9,20,26,40,0,0,40,39,0,15], "render_height", [40,12])
	check(vectors.build(buffered, 100, slope) and not vectors.arrays.is_empty(), "Clip buffered building")
	check(vectors.build([], 100, slope) and vectors.arrays.is_empty(), "Empty tile clears geometry")
	check(not vectors.build(house + road.slice(0, -1), 100, slope) and vectors.arrays.is_empty(), "Reject partial results")
	var broken := layer("building", 3, [9,20,20,26,40], "render_height", [40,12])
	check(not vectors.build(broken, 100, slope), "Reject truncated commands")
	check(not vectors.build([26,128,128,128,128,128,128,128,128,128,128,1], 100, slope), "Bound varints")
	quit(1 if failed else 0)
