extends SceneTree

const Terrain := preload("res://scenery/world/terrain.gd")
const SIZE := 2560.0
const WIDTH := Terrain.STEPS + 1

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	var data := _fixture()
	var tile := Terrain.new()
	var oversized := data.duplicate()
	oversized[16] = 127
	check(not tile.build(oversized, SIZE, {}), "Reject oversized PNG before decoding")
	check(not tile.build(data.slice(0, 20), SIZE, {}), "Reject incomplete header")
	check(tile.arrays.is_empty(), "Invalid tiles do not publish partial meshes")
	if not tile.build(data, SIZE, {}):
		push_error("Expected a valid Terrarium tile")
		quit(1)
		return

	var arrays := tile.arrays
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	check(mesh.get_surface_count() == 1, "Ready to upload with no conversion")
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	check(vertices.size() == WIDTH * WIDTH and vertices[0] == Vector3(0, 255.5, 0)
		and vertices[-1] == Vector3(SIZE, 1020.5, SIZE), "NW origin, RGB carries and fractions")
	check(indices.size() == Terrain.STEPS * Terrain.STEPS * 6, "Two triangles per cell")
	var middle := 64 * WIDTH + 64
	check(vertices[middle] == Vector3(1280, 638, 1280), "Average texels around the grid point")
	check(normals[middle].is_equal_approx(Vector3(-0.1, 1, -0.2).normalized()),
		"Normal follows the rise east and south in meters")
	check(colors.size() == vertices.size() and colors[middle] != colors[0], "Relief colors")
	check(vertices[Terrain.STEPS].y < 0 and vertices[-WIDTH].y < 0
		and tile.height_at(SIZE, 0) == 0 and tile.height_at(0, SIZE) == 0, "Sea hides bathymetry")

	# The SE corner of this cell rises an extra 40 m. A bilinear query would
	# lift the NW triangle, which doesn't share that corner.
	check(indices.slice(0, 6) == PackedInt32Array([0, 1, WIDTH, 1, WIDTH + 1, WIDTH]),
		"Clockwise, NE-SW split")
	check(tile.height_at(5, 5) == 256.625 and tile.height_at(15, 15) == 278.875,
		"Both triangles give the exact rendered altitude")
	check(tile.height_at(SIZE, SIZE) == vertices[-1].y, "Inclusive far endpoint")

	var neighbor := Terrain.new()
	check(neighbor.build(data, SIZE, {"west": tile.edge("east"), "north": tile.edge("south")}),
		"Accept existing neighbors")
	check(neighbor.edge("west") == tile.edge("east") and neighbor.edge("north") == tile.edge("south"),
		"Shared vertices, including edge endpoints")
	check(neighbor.height_at(0, 995) == tile.height_at(SIZE, 995)
		and neighbor.height_at(995, 0) == tile.height_at(995, SIZE), "No step between seam vertices")
	check(not tile.build(data, SIZE, {"south": neighbor.edge("north")}), "Published tile is final")
	vertices[0] = Vector3.ZERO
	check(tile.arrays[Mesh.ARRAY_VERTEX][0].y == 255.5, "Consumers cannot mutate the published mesh")
	quit(1 if failed else 0)


func _fixture() -> PackedByteArray:
	var image := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	for y in 256:
		for x in 256:
			var meters := 255 + x + 2 * y
			if x in [1, 2] and y in [1, 2]:
				meters += 40
			image.set_pixel(x, y, Color((128 + (meters >> 8)) / 255.0, (meters % 256) / 255.0, 128 / 255.0))
	image.set_pixel(255, 0, Color(128 / 255.0, 0, 0))
	image.set_pixel(0, 255, Color(127 / 255.0, 0, 0))
	var path := "user://world-terrain-test-%d.png" % Time.get_ticks_usec()
	check(image.save_png(path) == OK, "Write local test fixture")
	var data := FileAccess.get_file_as_bytes(path)
	DirAccess.remove_absolute(path)
	return data
