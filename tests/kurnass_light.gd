extends "res://tests/viper_light.gd"
## The baked light of the F-4E cockpit.


func _init() -> void:
	jet = "Kurnass"
	station = load("res://flight/cockpit/kurnass.gd")
	sheets = "kurnass"
	mute = ["seat"]
	windows = {"RadarScope": false, "WarningScope": false, "Fuel": true, "Tas": true, "Turn": true, "Altitude": true,
		"Gear State": true, "Surfaces": true, "Caution": true, "Release": false, "Uhf Set": true}
	gauge = "Caution"
	gauge_shape = 630 / 540.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check(dash.get_node("RadarScope").material_override.get_shader_parameter("phosphor") == 1.0
		and dash.get_node("WarningScope").material_override.get_shader_parameter("phosphor") == 0.0, "Only the radar scope is all green")
	check_baked_windows()
	for title in ["COMPASS", "CARD", "MACH"]:
		var card: Mesh = dash.moving[title].mesh
		var places := {}
		for i in card.get_surface_count():
			for place in card.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV2]:
				places[place] = true
		check(places.size() == 1, "The same light all round: " + title)
