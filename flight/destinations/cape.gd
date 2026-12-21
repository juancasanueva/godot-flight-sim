extends "res://flight/destinations/regional.gd"

const Geo := preload("res://scenery/cape/geo.gd")


func _ready() -> void:
	cape = true
	weather.locate(-33.93, 18.42, 30.0)
	weather.hour = weather.solar_clock(weather.hour)
	weather.fair_air_density = BAY_FAIR_DENSITY
	panel.switches.field_name = "CPT"
	flight_bounds = Geo.BOUNDS
	regional_fields = preload("res://scenery/cape/airports/sites.gd").fields()
	configure_region(preload("res://scenery/cape/terrain/city.gd").new(),
		preload("res://scenery/cape/harbor.gd").new(),
		preload("res://scenery/cape/landmarks/landmarks.gd").new(), "user://cape-logbook")
	# Stay offshore around the Twelve Apostles, then turn into Table Bay.
	book.tours = [
		[Geo.world(18.309,-34.020,480), Geo.world(18.342,-33.988,430),
			Geo.world(18.354,-33.956,380), Geo.world(18.364,-33.928,330),
			Geo.world(18.385,-33.901,280), Geo.world(18.421,-33.894,250)],
		[Geo.world(18.449,-33.811,380), Geo.world(18.467,-33.836,330),
			Geo.world(18.476,-33.863,280), Geo.world(18.466,-33.889,260),
			Geo.world(18.443,-33.904,300), Geo.world(18.417,-33.908,360)],
	]
	starts = [
		[Geo.world(18.413,-33.893,246), 179.0, "DHL Stadium"],
		[Geo.world(18.393,-33.954,1135), 86.0, "Table Mountain Cableway"],
		[Geo.world(18.435,-33.922,202), 224.0, "Castle of Good Hope"],
		[Geo.world(18.680,-33.788,3220), 224.0, "Above the clouds"],
		[Geo.world(18.426,-33.914,180), 118.0, "Foreshore flyovers"],
		[Vector3.ZERO,0.0,"Cape Town departure"],
		[Vector3.ZERO,0.0,"Cape Town approach"],
		[Geo.world(18.341,-33.817,460), 60.0, "Robben Island"],
		[Geo.world(18.357,-33.965,410), 45.0, "Camps Bay"],
		[Vector3.ZERO,0.0,"Rain at dusk"],
		[Geo.world(18.300,-34.052,520), 13.0, "Atlantic Seaboard tour"],
		[Geo.world(18.425,-33.790,450), 137.0, "Table Bay tour"],
		[Geo.world(18.341,-34.102,710), 49.0, "Chapman’s Peak"],
		[Geo.world(18.522,-34.128,360), 304.0, "False Bay"],
		[Geo.world(18.469,-34.005,860), 321.0, "Kirstenbosch"],
		[Vector3.ZERO,0.0,"Custom start"],
	]
	cinema.spots = [
		[Geo.project(18.406,-33.900),Geo.project(18.41115,-33.90345)],
		[Geo.project(18.406,-33.945),Geo.project(18.403,-33.9574)],
		[Geo.project(18.432,-33.923),Geo.project(18.4276,-33.926)],
	]
	life.orbits = [
		[Geo.world(18.416,-33.900,350),1320.0],
		[Geo.world(18.403,-33.953,1250),1650.0],
		[Geo.world(18.362,-33.952,520),1200.0],
	]
	life.colonies = [Geo.world(18.393,-33.895,58), Geo.world(18.438,-33.898,72),
		Geo.world(18.367,-33.939,55), Geo.world(18.374,-33.814,65),
		Geo.world(18.355,-34.063,50), Geo.world(18.497,-34.114,64)]
	life.fire_sites = {}
	super()
	var tablecloth := preload("res://scenery/cape/landmarks/tablecloth.gd").new()
	add_child(tablecloth)
	tablecloth.setup(bay, weather)
