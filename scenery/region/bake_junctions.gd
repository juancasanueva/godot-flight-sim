extends SceneTree
## Cut district curbs where regional streets actually meet the city grid.
## The source strips stay whole for traffic, export and future rebakes.

const GRID := 40.0


func _initialize() -> void:
	var district := preload("res://scenery/buildings/districts/blocks.gd").new()
	district._streets(false)
	var grid := {}
	for batch in district._batches["Street"].values():
		for pose: Transform3D in batch.poses:
			var center := Vector2(pose.origin.x, pose.origin.z)
			var line := Vector2(pose.basis.z.x, pose.basis.z.z)
			var steps := ceili(line.length() / (GRID * .5))
			for j in steps + 1:
				var p := center + line * (float(j) / steps - .5)
				var key := Vector2i((p / GRID).floor())
				if not grid.has(key):
					grid[key] = {}
				grid[key][center] = line

	var cuts := {}
	var cells: Dictionary = preload("res://scenery/region/roads.res").get_meta("cells")
	for cell: Vector2i in cells:
		var paths: PackedVector2Array = cells[cell]
		var i := 0
		while i < paths.size():
			var end := i + 1 + int(paths[i].x)
			for k in range(i + 2, end):
				_intersections(paths[k-1], paths[k], grid, cuts)
			i = end

	var count := 0
	for center in cuts:
		var positions := PackedFloat32Array()
		var sorted: Array = cuts[center]
		sorted.sort()
		for position in sorted:
			if positions.is_empty() or position - positions[-1] > 12:
				positions.append(position)
		cuts[center] = positions
		count += positions.size()
	print(count, " openings across ", cuts.size(), " district streets")
	var data := Resource.new()
	data.set_meta("cuts", cuts)
	quit(ResourceSaver.save(data, "res://scenery/region/junctions.res", ResourceSaver.FLAG_COMPRESS))


func _intersections(a: Vector2, b: Vector2, grid: Dictionary, cuts: Dictionary) -> void:
	var key := Vector2i((a / GRID).floor())
	for x in range(key.x - 1, key.x + 2):
		for z in range(key.y - 1, key.y + 2):
			var nearby = grid.get(Vector2i(x, z))
			if nearby == null:
				continue
			for center: Vector2 in nearby:
				var line: Vector2 = nearby[center]
				var axis := line.normalized()
				var delta := b - a
				var cross := delta.cross(axis)
				if absf(cross) < .42 * delta.length() or is_zero_approx(cross):
					continue
				# Allow up to 3 m of centreline registration error between surveys.
				var t := (center - a).cross(axis) / cross
				var pad := 3.0 / absf(cross)
				if t < -pad or t > 1 + pad:
					continue
				var along := (a + delta * t - center).dot(axis) + .5 * line.length()
				if along > 10 and along < line.length() - 10:
					if not cuts.has(center):
						cuts[center] = []
					cuts[center].append(along)
