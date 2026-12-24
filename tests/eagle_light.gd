extends "res://tests/viper_light.gd"
## The baked light of the F-15EX cockpit.


func _init() -> void:
	jet = "Eagle"
	station = load("res://flight/cockpit/eagle.gd")
	sheets = "eagle"
	mute = ["seat"]
	windows = {"LargeDisplay": false, "Keypad": false, "Engines": false, "Standby": false, "Cautions": true}
	gyros = []
	gauge = "Cautions"
	gauge_shape = 102 / 58.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check_baked_windows()
	var card: Mesh = dash.moving["COMPASS"].mesh
	var places := {}
	for i in card.get_surface_count():
		for place in card.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV2]:
			places[place] = true
	check(places.size() == 1, "The compass card has the same light all round")
