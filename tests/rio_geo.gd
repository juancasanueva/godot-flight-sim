extends SceneTree

func _initialize() -> void:
	var geo = load("res://scenery/rio/geo.gd")
	if not geo:
		quit(1)
		return
	var sites := [
		Vector2(-43.2105,-22.9519), Vector2(-43.1566,-22.9486),
		Vector2(-43.25,-22.81), Vector2(-43.165,-22.91), Vector2(-43.37,-22.99)
	]
	for site in sites:
		var point: Vector2 = geo.project(site.x, site.y)
		if not geo.BOUNDS.has_point(point) or geo.lon_lat(point).distance_to(site) > .00002:
			push_error("Rio projection or coverage failed at %s" % site)
			quit(1)
			return
	var origin: Vector2 = geo.project(-43.2421875,-22.917922936146034)
	if origin.length() > .1 or geo.BOUNDS.position != Vector2(-27036,-27036):
		quit(1)
		return
	print("Rio projection checks: OK")
	quit()
