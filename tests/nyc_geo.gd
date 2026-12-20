extends SceneTree

func _initialize() -> void:
	var geo = load("res://scenery/nyc/geo.gd")
	if not geo:
		quit(1)
		return
	var sites := [
		Vector2(-74.0445,40.6892), Vector2(-73.7781,40.6413),
		Vector2(-73.8740,40.7769), Vector2(-74.1745,40.6895)
	]
	for site in sites:
		var point: Vector2 = geo.project(site.x, site.y)
		if not geo.BOUNDS.has_point(point) or geo.lon_lat(point).distance_to(site) > .00002:
			push_error("NYC projection or coverage failed at %s" % site)
			quit(1)
			return
	var origin: Vector2 = geo.project(-74.00390625,40.71395582628604)
	if origin.length() > .1 or geo.BOUNDS.position != Vector2(-22260,-22260):
		quit(1)
		return
	print("NYC projection checks: OK")
	quit()
