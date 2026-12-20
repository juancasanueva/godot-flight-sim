extends "res://flight/main.gd"
## Keep each visit scene-local: changing destination discards the survey,
## routes and traffic without changing the next flight's coordinates.
const Geo := preload("res://scenery/nyc/geo.gd")

func _ready() -> void:
	nyc = true
	panel.switches.field_name = "JFK"
	flight_bounds = Geo.BOUNDS
	regional_fields = preload("res://scenery/nyc/airports/sites.gd").fields()
	airport.use_airports(regional_fields)
	runway.use_airports(regional_fields)
	bay.free()
	var city := preload("res://scenery/nyc/terrain/city.gd").new()
	city.fields = regional_fields
	bay = city
	harbor.free()
	harbor = preload("res://scenery/nyc/harbor.gd").new()
	landmarks = preload("res://scenery/nyc/landmarks/landmarks.gd").new()
	book = preload("res://flight/activity/logbook.gd").new("user://nyc-logbook")
	book.home = "KJFK"
	book.tours = [
		[Geo.world(-74.025,40.710,310), Geo.world(-74.018,40.730,360),
			Geo.world(-74.010,40.756,375), Geo.world(-73.996,40.782,390),
			Geo.world(-73.974,40.814,370), Geo.world(-73.952,40.851,350)],
		[Geo.world(-74.005,40.699,240), Geo.world(-73.995,40.706,250),
			Geo.world(-73.978,40.710,260), Geo.world(-73.963,40.725,290),
			Geo.world(-73.962,40.742,315), Geo.world(-73.947,40.762,310)],
	]
	starts = [
		[Geo.world(-74.048,40.682,175), 25.0, "Statue of Liberty"],
		[Geo.world(-73.972,40.736,575), 321.0, "Midtown skyline"],
		[Geo.world(-73.963,40.837,420), 208.0, "Hudson River"],
		[Geo.world(-74.124,40.773,3220), 116.0, "Above the clouds"],
		[Geo.world(-74.009,40.696,195), 42.0, "Brooklyn Bridge"],
		[Vector3.ZERO,0.0,"JFK departure"],
		[Vector3.ZERO,0.0,"JFK approach"],
		[Geo.world(-73.951,40.803,510), 209.0, "Central Park"],
		[Geo.world(-74.044,40.582,215), 353.0, "Verrazzano Narrows"],
		[Vector3.ZERO,0.0,"Rain at dusk"],
		[Geo.world(-74.032,40.694,310), 18.4, "Hudson tour"],
		[Geo.world(-74.020,40.687,240), 43.5, "East River tour"],
		[Geo.world(-73.961,40.561,260), 319.0, "Coney Island"],
		[Geo.world(-73.908,40.844,420), 224.0, "Yankee Stadium"],
		[Geo.world(-74.033,40.721,510), 119.0, "One World Trade Center"],
		[Vector3.ZERO,0.0,"Custom start"],
	]
	cinema.spots = [
		[Geo.project(-74.0436,40.689),Geo.project(-74.0154,40.702)],
		[Geo.project(-74.0024,40.7059),Geo.project(-73.9965,40.702)],
		[Geo.project(-73.972,40.767),Geo.project(-74.011,40.748)],
	]
	for site in regional_fields:
		var strip: Array = site.strips[0]
		var normal: Vector2 = strip[0].direction_to(strip[1]).orthogonal()
		cinema.spots.append([strip[0] + normal * 85,strip[1] - normal * 85])
	life.orbits = [
		[Geo.world(-74.037,40.690,240),1240.0],
		[Geo.world(-73.980,40.764,590),2210.0],
		[Geo.world(-73.831,40.614,185),1540.0],
	]
	life.colonies = [Geo.world(-74.042,40.690,42),Geo.world(-74.017,40.701,34),
		Geo.world(-74.023,40.73,85),Geo.world(-73.964,40.777,78),
		Geo.world(-73.855,40.628,50),Geo.world(-74.04,40.61,80)]
	life.fire_sites = {"Palisades":Geo.project(-73.939,40.889),
		"Greenbelt":Geo.project(-74.125,40.583),"ForestPark":Geo.project(-73.850,40.702)}
	super()
