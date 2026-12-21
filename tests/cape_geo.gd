extends SceneTree

func _initialize() -> void:
	var geo = load("res://scenery/cape/geo.gd")
	if not geo:
		quit(1)
		return
	var sites := [
		Vector2(18.411,-33.904), Vector2(18.428,-33.926),
		Vector2(18.60,-33.97), Vector2(18.40,-33.96), Vector2(18.48,-33.78)
	]
	for site in sites:
		var point: Vector2 = geo.project(site.x, site.y)
		if not geo.BOUNDS.has_point(point) or geo.lon_lat(point).distance_to(site) > .00002:
			push_error("Cape Town projection or coverage failed at %s" % site)
			quit(1)
			return
	var origin: Vector2 = geo.project(18.544921875,-33.94335994657881)
	if origin.length() > .1 or geo.BOUNDS.position != Vector2(-24351,-24351):
		quit(1)
		return
	print("Cape Town projection checks: OK")
	quit()
