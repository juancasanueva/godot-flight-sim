extends "res://tests/viper_light.gd"
## The baked light of the F-14A cockpit.


func _init() -> void:
	jet = "Tomcat"
	station = load("res://flight/cockpit/tomcat.gd")
	sheets = "tomcat"
	mute = ["seat"]
	windows = {"VerticalDisplay": false, "HorizontalDisplay": false, "Threat": false, "Fuel": true, "Rpm": true, "Alpha": true, "Sweep": true,
		"Gear State": true, "Surfaces": true, "Caution": true, "Uhf": true}
	gyros = ["Standby"]
	gauge = "Caution"
	gauge_shape = 108 / 138.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	for display: String in dash.monitors:
		check(dash.get_node(display).material_override.get_shader_parameter("phosphor") == 1.0, "Both tubes glow green")
	check_baked_windows()
	for title in ["COMPASS", "CARD"]:
		var card: Mesh = dash.moving[title].mesh
		var places := {}
		for i in card.get_surface_count():
			for place in card.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV2]:
				places[place] = true
		check(places.size() == 1, "The same light all round: " + title)
