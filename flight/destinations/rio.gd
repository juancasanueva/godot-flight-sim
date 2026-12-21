extends "res://flight/destinations/regional.gd"

const Geo := preload("res://scenery/rio/geo.gd")


func _ready() -> void:
	rio = true
	weather.locate(-22.91, -43.18, -45.0)
	weather.hour = weather.solar_clock(weather.hour)
	weather.fair_air_density = BAY_FAIR_DENSITY
	panel.switches.field_name = "GIG"
	flight_bounds = Geo.BOUNDS
	regional_fields = preload("res://scenery/rio/airports/sites.gd").fields()
	configure_region(preload("res://scenery/rio/terrain/city.gd").new(),
		preload("res://scenery/rio/harbor.gd").new(),
		preload("res://scenery/rio/landmarks/landmarks.gd").new(), "user://rio-logbook")
	book.tours = [
		[Geo.world(-43.236,-22.993,380), Geo.world(-43.211,-22.992,320),
			Geo.world(-43.187,-22.991,280), Geo.world(-43.170,-22.980,260),
			Geo.world(-43.154,-22.962,300), Geo.world(-43.144,-22.940,360)],
		[Geo.world(-43.144,-22.924,360), Geo.world(-43.143,-22.902,310),
			Geo.world(-43.151,-22.884,275), Geo.world(-43.159,-22.866,270),
			Geo.world(-43.170,-22.847,360), Geo.world(-43.186,-22.833,450)],
	]
	starts = [
		[Geo.world(-43.200,-22.950,816), 265.0, "Christ the Redeemer"],
		[Geo.world(-43.146,-22.957,525), 309.0, "Sugarloaf Mountain"],
		[Geo.world(-43.181,-22.989,210), 33.0, "Copacabana"],
		[Geo.world(-43.343,-22.870,3220), 116.0, "Above the clouds"],
		[Geo.world(-43.158,-22.889,172), 359.5, "Rio–Niterói Bridge"],
		[Vector3.ZERO,0.0,"Galeão departure"],
		[Vector3.ZERO,0.0,"Galeão approach"],
		[Geo.world(-43.227,-22.994,250), 84.0, "Ipanema"],
		[Geo.world(-43.105,-22.923,310), 304.0, "Niterói"],
		[Vector3.ZERO,0.0,"Rain at dusk"],
		[Geo.world(-43.263,-22.996,440), 83.0, "Atlantic coast tour"],
		[Geo.world(-43.143,-22.944,420), 357.0, "Guanabara Bay tour"],
		[Geo.world(-43.301,-22.986,1180), 35.0, "Tijuca Forest"],
		[Geo.world(-43.365,-23.022,285), 73.0, "Barra da Tijuca"],
		[Geo.world(-43.194,-22.886,355), 153.0, "Centro"],
		[Vector3.ZERO,0.0,"Custom start"],
	]
	cinema.spots = [
		[Geo.project(-43.206,-22.950),Geo.project(-43.21049,-22.95191)],
		[Geo.project(-43.151,-22.957),Geo.project(-43.15664,-22.94954)],
		[Geo.project(-43.158,-22.876),Geo.project(-43.158,-22.871)],
	]
	life.orbits = [
		[Geo.world(-43.2105,-22.952,920),1280.0],
		[Geo.world(-43.157,-22.950,540),1450.0],
		[Geo.world(-43.175,-22.972,410),1610.0],
	]
	life.colonies = [Geo.world(-43.219,-22.974,60), Geo.world(-43.181,-22.976,55),
		Geo.world(-43.151,-22.953,72), Geo.world(-43.147,-22.899,65),
		Geo.world(-43.122,-22.922,50), Geo.world(-43.321,-23.022,59)]
	life.fire_sites = {}
	super()
