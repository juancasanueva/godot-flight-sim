extends SceneTree
## These mid-block junctions were severed by the district duplicate mask.
const SITES := [Vector2(6792.57, 3561.56), Vector2(6569.58, 3501.83)]
var failed := false


func _initialize() -> void:
	var cells: Dictionary = preload("res://scenery/region/roads.res").get_meta("cells")
	var district := preload("res://scenery/buildings/districts/blocks.gd").new()
	district._streets()
	for site: Vector2 in SITES:
		var distance := INF
		for cell in [Vector2i(18, 23), Vector2i(18, 24)]:
			var paths: PackedVector2Array = cells[cell]
			var i := 0
			while i < paths.size():
				var end := i + 1 + int(paths[i].x)
				for k in range(i + 2, end):
					var closest := Geometry2D.get_closest_point_to_segment(site, paths[k-1], paths[k])
					distance = minf(distance, closest.distance_to(site))
				i = end
		var openings := 0
		var parked := INF
		for batch in district._batches["Street"].values():
			for pose: Transform3D in batch.poses:
				for side in [-.5, .5]:
					var end: Vector3 = pose.origin + pose.basis.z * side
					if site.distance_to(Vector2(end.x, end.z)) < 4:
						openings += 1
		for batch in district._batches["Parked"].values():
			for pose: Transform3D in batch.poses:
				parked = minf(parked, site.distance_to(Vector2(pose.origin.x, pose.origin.z)))
		print(site, ": approach ", distance, " m, curb cuts ", openings, ", parking ", parked, " m")
		if distance > 3 or openings < 2 or parked < 7:
			push_error("Blocked intersection at %s" % site)
			failed = true
	quit(1 if failed else 0)
