extends SceneTree

func _initialize() -> void:
	var geo = load("res://scenery/paris/geo.gd")
	if not geo:
		quit(1)
		return
	var sites := [
		Vector2(2.2945,48.8584), Vector2(2.295,48.8738),
		Vector2(2.55,49.01), Vector2(2.37,48.73), Vector2(2.44,48.97)
	]
	for site in sites:
		var point: Vector2 = geo.project(site.x, site.y)
		if not geo.BOUNDS.has_point(point) or geo.lon_lat(point).distance_to(site) > .00002:
			push_error("Paris projection or coverage failed at %s" % site)
			quit(1)
			return
	var origin: Vector2 = geo.project(2.373046875,48.86471476180278)
	if origin.length() > .1 or geo.BOUNDS.position != Vector2(-25748,-25748):
		quit(1)
		return
	print("Paris projection checks: OK")
	quit()
