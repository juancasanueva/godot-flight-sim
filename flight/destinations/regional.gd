extends "res://flight/main.gd"
## Configure the selected region before Flight adds the survey to the tree.
## Each destination preloads only its own heavy assets.

func configure_region(city: Node3D, fleet_node: Node3D, monuments: Node3D, journal: String) -> void:
	airport.use_airports(regional_fields)
	runway.use_airports(regional_fields)
	bay.free()
	city.fields = regional_fields
	bay = city
	harbor.free()
	harbor = fleet_node
	landmarks = monuments
	book = preload("res://flight/activity/logbook.gd").new(journal)
	book.home = regional_fields[0].code

func _ready() -> void:
	for site in regional_fields:
		var strip: Array = site.strips[0]
		var normal: Vector2 = strip[0].direction_to(strip[1]).orthogonal()
		cinema.spots.append([strip[0] + normal * 85,strip[1] - normal * 85])
	super()
