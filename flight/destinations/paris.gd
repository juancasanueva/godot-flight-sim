extends "res://flight/destinations/regional.gd"
## Keep each visit scene-local: changing destination discards the survey,
## routes and traffic without changing the next flight's coordinates.
const Geo := preload("res://scenery/paris/geo.gd")

func _ready() -> void:
	paris = true
	weather.locate(48.857, 2.350, 15.0)
	weather.hour = weather.solar_clock(weather.hour)
	weather.fair_air_density = BAY_FAIR_DENSITY
	panel.switches.field_name = "CDG"
	flight_bounds = Geo.BOUNDS
	regional_fields = preload("res://scenery/paris/airports/sites.gd").fields()
	configure_region(preload("res://scenery/paris/terrain/city.gd").new(),
		preload("res://scenery/paris/harbor.gd").new(),
		preload("res://scenery/paris/landmarks/landmarks.gd").new(), "user://paris-logbook")
	book.tours = [
		[Geo.world(2.288,48.855,280), Geo.world(2.297,48.862,260),
			Geo.world(2.312,48.864,225), Geo.world(2.330,48.861,210),
			Geo.world(2.347,48.856,205), Geo.world(2.365,48.846,230)],
		[Geo.world(2.251,48.891,450), Geo.world(2.279,48.881,400),
			Geo.world(2.295,48.874,350), Geo.world(2.320,48.865,320),
			Geo.world(2.336,48.860,290), Geo.world(2.350,48.853,280)],
	]
	starts = [
		[Geo.world(2.2792,48.8664,245), 129.0, "Eiffel Tower"],
		[Geo.world(2.304,48.8702,130), 308.0, "Arc de Triomphe"],
		[Geo.world(2.375,48.838,210), 321.0, "Seine River"],
		[Geo.world(2.209,48.934,3220), 116.0, "Above the clouds"],
		[Geo.world(2.305,48.8635,128), 82.0, "Pont Alexandre III"],
		[Vector3.ZERO,0.0,"CDG departure"],
		[Vector3.ZERO,0.0,"CDG approach"],
		[Geo.world(2.359,48.849,168), 293.0, "Notre-Dame"],
		[Geo.world(2.269,48.884,425), 297.0, "La Défense"],
		[Vector3.ZERO,0.0,"Rain at dusk"],
		[Geo.world(2.282,48.848,300), 29.5, "Seine tour"],
		[Geo.world(2.231,48.901,465), 127.0, "Historic axis tour"],
		[Geo.world(2.354,48.896,285), 218.0, "Montmartre"],
		[Geo.world(2.145,48.799,320), 246.0, "Versailles"],
		[Geo.world(2.326,48.862,145), 92.0, "Louvre"],
		[Vector3.ZERO,0.0,"Custom start"],
	]
	cinema.spots = [
		[Geo.project(2.286,48.861),Geo.project(2.2945,48.85826)],
		[Geo.project(2.303,48.871),Geo.project(2.295,48.87379)],
		[Geo.project(2.337,48.858),Geo.project(2.350,48.853)],
	]
	life.orbits = [
		[Geo.world(2.297,48.858,410),1240.0],
		[Geo.world(2.350,48.855,365),2210.0],
		[Geo.world(2.251,48.891,495),1540.0],
	]
	life.colonies = [Geo.world(2.292,48.860,54),Geo.world(2.316,48.864,45),
		Geo.world(2.333,48.859,72),Geo.world(2.369,48.842,55),
		Geo.world(2.254,48.864,95),Geo.world(2.425,48.830,96)]
	life.fire_sites = {}
	super()
