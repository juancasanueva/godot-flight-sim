extends SceneTree
## Offline conversion of DataSF Building Footprints (ynuv-fyni) to bay meters.

# Same zoom-12 frame as bay.gd. Keep this importer independent of the
# runtime scene so sf.res can be regenerated even if it is missing.
const PIXEL := 30.19036
const ORIGIN := Vector2(0.293824, 0.508361092) * (1280.0 * PIXEL)
# Replaced at runtime: Salesforce, Transamerica, and three Sutro Tower returns.
const CUSTOM := [548, 687, 9087, 62170, 168289]


func _initialize() -> void:
	var source := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.READ)
	var header := source.get_csv_line()
	var id := header.find("area_id")
	var shape := header.find("shape")
	var height := header.find("hgt_median_m")
	assert(mini(id, mini(shape, height)) >= 0)
	var footprints := PackedVector2Array()
	var count := 0
	while not source.eof_reached():
		var row := source.get_csv_line()
		if row.size() != header.size() or row[id].to_int() in CUSTOM:
			continue
		var h := row[height].to_float()
		if h < 2.5:
			continue
		var ring := PackedVector2Array()
		for coord in row[shape].trim_prefix("MULTIPOLYGON (((").get_slice(")", 0).split(","):
			var ll := coord.split(" ", false)
			var u := (ll[0].to_float() + 180.0) / 360.0
			var v := 0.5 - asinh(tan(deg_to_rad(ll[1].to_float()))) / TAU
			var p := Vector2((u * 4096 - 653) * 256, (v * 4096 - 1580) * 256)
			ring.append((p * PIXEL - ORIGIN).snapped(Vector2.ONE * 0.25))
		ring.resize(ring.size() - 1)
		# Simplify near-collinear survey points, preserving tower silhouette details.
		var tolerance := 0.4 if h > 25 else 1.5
		for i in range(ring.size() - 1, -1, -1):
			if ring.size() < 3:
				break
			var foot := Geometry2D.get_closest_point_to_segment(
				ring[i], ring[i - 1], ring[(i + 1) % ring.size()])
			if ring[i].distance_to(foot) < tolerance:
				ring.remove_at(i)
		var twice_area := 0.0
		for i in ring.size():
			twice_area += (ring[i - 1] - ring[0]).cross(ring[i] - ring[0])
		if absf(twice_area) < 70.0:
			continue
		if twice_area < 0:
			ring.reverse()
		# Simplification can pinch narrow courtyards into self-intersections.
		var local := Transform2D(0.0, -ring[0]) * ring
		if Geometry2D.triangulate_polygon(local).is_empty():
			continue
		footprints.append(Vector2(ring.size(), snappedf(h, 0.1)))
		footprints.append_array(ring)
		count += 1
	var data := Resource.new()
	data.set_meta("footprints", footprints)
	var result := ResourceSaver.save(data, "res://scenery/buildings/sf.res", ResourceSaver.FLAG_COMPRESS)
	print("DataSF footprints: ", count, ", vertices: ", footprints.size() - count)
	quit(result)
