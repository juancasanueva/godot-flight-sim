extends "res://tests/viper_light.gd"
## The baked light of the F-15E cockpit.


func _init() -> void:
	jet = "Strike"
	station = load("res://flight/cockpit/strike.gd")
	sheets = "strike"
	mute = ["seat"]
	windows = {"LeftDisplay": false, "RightDisplay": false, "CentreDisplay": false, "Engines": false, "Upfront 0": false, "Upfront 5": false,
		"Fuel": true, "Height": true, "Baro": true, "Cautions": true}
	gyros = ["Standby"]
	gauge = "Cautions"
	gauge_shape = 118 / 50.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	for side in 3:
		check(dash.get_node(dash.monitors[side]).material_override.get_shader_parameter("phosphor") == float(side != dash.CENTRE), "Only the low display has colours")
	check_baked_windows()
	var card: Mesh = dash.moving["COMPASS"].mesh
	var places := {}
	for i in card.get_surface_count():
		for place in card.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV2]:
			places[place] = true
	check(places.size() == 1, "The compass card has the same light all round")
