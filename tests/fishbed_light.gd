extends "res://tests/viper_light.gd"
## The baked light of the MiG-21bis cockpit.


func _init() -> void:
	jet = "Fishbed"
	station = load("res://flight/cockpit/fishbed.gd")
	sheets = "fishbed"
	mute = ["canopy"] # No words on it.
	gyros = []
	sunken = ["Screen SCOPE"]
	windows = {"RadarScope": false, "Attitude": true, "Distance": true}
	gauge = "Distance"
	gauge_shape = 16.3 / 42.3


func check_windows(dash: Node3D) -> void:
	super(dash)
	check_baked_windows()
	var card: Mesh = dash.moving["CARD"].mesh
	var places := {}
	for i in card.get_surface_count():
		for place in card.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV2]:
			places[place] = true
	check(places.size() == 1, "The same light all round the compass card")
