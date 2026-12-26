extends "res://tests/viper_light.gd"
## The baked light of the Su-15TM cockpit.


func _init() -> void:
	jet = "Flagon"
	station = load("res://flight/cockpit/flagon.gd")
	sheets = "flagon"
	mute = []
	gyros = []
	sunken = ["Screen SCOPE"]
	windows = {"RadarScope": false, "Attitude": true, "Fuel": true, "Breath": true, "Distance": true, "Radio": true, "Navset": true}
	gauge = "Fuel"
	gauge_shape = 25 / 44.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check(dash.get_node("RadarScope").material_override.get_shader_parameter("phosphor") == 1.0, "The scope only glows green")
	check_baked_windows()
	var card: Mesh = dash.moving["CARD"].mesh
	var places := {}
	for i in card.get_surface_count():
		for place in card.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV2]:
			places[place] = true
	check(places.size() == 1, "The same light all round the compass card")
