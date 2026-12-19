extends SceneTree
## Convert the grouped exteriors from bake_blocks.py to DataSF-style records.


func simplify(ring: PackedVector2Array, height: float) -> bool:
	var tolerance := 0.4 if height > 25 else 1.1
	for i in range(ring.size() - 1, -1, -1):
		if ring.size() < 3:
			return false
		var foot := Geometry2D.get_closest_point_to_segment(
				ring[i], ring[i-1], ring[(i+1) % ring.size()])
		if ring[i].distance_to(foot) < tolerance:
			ring.remove_at(i)
	var local := Transform2D(0.0, -ring[0]) * ring
	var area := 0.0
	for i in local.size():
		area += local[i-1].cross(local[i])
	return area >= 50 and not Geometry2D.triangulate_polygon(local).is_empty()


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		printerr("Usage: bake_blocks.gd -- <buildings.bin>")
		quit(2)
		return
	var source := FileAccess.open(args[0], FileAccess.READ)
	if not source:
		printerr("Cannot open building input: ", args[0])
		quit(1)
		return
	var cells := {}
	var origins := {}
	var count := 0
	var skipped := 0
	var max_vertices := 0
	while source.get_position() < source.get_length():
		var cell := Vector2i(source.get_32(), source.get_32())
		var raw := source.get_buffer(source.get_32()).to_float32_array()
		var points := PackedVector2Array()
		var origin := Vector2(INF, INF)
		var vertices := 0
		var i := 0
		while i < raw.size():
			var n := int(raw[i])
			var height := raw[i+1]
			i += 2
			var ring := PackedVector2Array()
			for j in n:
				ring.append(Vector2(raw[i], raw[i+1]))
				i += 2
			if not simplify(ring, height):
				skipped += 1
				continue
			for p in ring:
				origin = origin.min(p)
			points.append(Vector2(ring.size(), height))
			points.append_array(ring)
			vertices += 5 * ring.size()
			count += 1
		if not points.is_empty():
			cells[cell] = points
			origins[cell] = origin.floor()
			max_vertices = maxi(max_vertices, vertices)
	var data := Resource.new()
	data.set_meta("cells", cells)
	data.set_meta("origins", origins)
	var result := ResourceSaver.save(data, "res://scenery/region/blocks.res", ResourceSaver.FLAG_COMPRESS)
	print(count, " buildings in ", cells.size(), " cells; skipped ", skipped,
			" small or invalid caps. Peak vertices: ", max_vertices)
	quit(result)
