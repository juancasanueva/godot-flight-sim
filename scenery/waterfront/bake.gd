extends SceneTree
## Convert the same DataSF centerlines as the light atlas to straight drivable blocks.

var bay := preload("res://scenery/bay.gd").new()
var roads := PackedVector2Array()


func project(coord: String) -> Vector2:
	var ll := coord.split(" ", false)
	var u := (ll[0].to_float() + 180.0) / 360.0
	var v := 0.5 - asinh(tan(deg_to_rad(ll[1].to_float()))) / TAU
	var p := Vector2(u * 4096 - 653, v * 4096 - 1580)
	return p * 256 * bay.PIXEL - bay.ORIGIN


func _initialize() -> void:
	var source := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.READ)
	var header := source.get_csv_line()
	while not source.eof_reached():
		var row := source.get_csv_line()
		if row.size() != header.size() or row[header.find("active")] != "true":
			continue
		if row[header.find("layer")] != "STREETS":
			continue
		var rank := row[header.find("classcode")].to_int()
		if rank < 2 or rank > 4:
			continue
		var line := row[header.find("line")].trim_prefix("LINESTRING (").trim_suffix(")").split(",")
		var a := project(line[0])
		var b := project(line[-1])
		if a.distance_to(b) < 70 or a.distance_to(b) > 400:
			continue
		var straight := true
		for coord in line:
			var p := project(coord)
			var near := Geometry2D.get_closest_point_to_segment(p, a, b)
			if p.distance_to(near) > 1.8 or bay.height_at(p.x, p.y) < 0.5:
				straight = false
				break
		if not straight:
			continue
		var way := row[header.find("oneway")]
		if way == "T":
			var swap := a
			a = b
			b = swap
		roads.append(a)
		roads.append(b)
		roads.append(Vector2(19 - 2 * rank, float(way == "B")))
	var result := Resource.new()
	result.set_meta("roads", roads)
	print("Drivable blocks: ", roads.size() / 3)
	bay.free()
	quit(ResourceSaver.save(result, "res://scenery/waterfront/roads.res", ResourceSaver.FLAG_COMPRESS))
