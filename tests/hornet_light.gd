extends "res://tests/viper_light.gd"
## The baked light of the F/A-18F cockpit.


func _init() -> void:
	jet = "Hornet"
	station = load("res://flight/cockpit/hornet.gd")
	sheets = "hornet"
	mute = []
	windows = {"LeftDisplay": false, "RightDisplay": false, "CentreDisplay": false, "Touchscreen": false, "Engines": false, "Threats": false,
		"Height": true, "Baro": true, "Cautions": true}
	gyros = ["Standby"]
	gauge = "Cautions"
	gauge_shape = 52 / 74.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check_baked_windows()
	var card: Mesh = dash.moving["COMPASS"].mesh
	var places := {}
	for i in card.get_surface_count():
		for place in card.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV2]:
			places[place] = true
	check(places.size() == 1, "The compass card has the same light all round")
