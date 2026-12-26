extends "res://tests/viper_light.gd"
## The baked light of the Mirage 2000 cockpit.


func _init() -> void:
	jet = "Mirage"
	station = load("res://flight/cockpit/mirage.gd")
	sheets = "mirage"
	mute = []
	sunken = ["Screen TAPE G", "Screen TAPE D"]
	windows = {"RadarDisplay": false, "WarningScope": true, "Pca 1": true, "Pca 2": true, "Altitude": true, "Tape G": true, "Tape D": true,
		"Contents": true, "Pannes": true, "Train": true, "Gouvernes": true, "Pcn": true}
	gauge = "Pannes"
	gauge_shape = 68 / 122.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check(dash.get_node("RadarDisplay").material_override.get_shader_parameter("phosphor") == 1.0
		and dash.get_node("WarningScope").material_override.get_shader_parameter("phosphor") != 1.0, "Only the radar display is all green")
	check_baked_windows()
	for title in ["CARD", "MACH"]:
		var card: Mesh = dash.moving[title].mesh
		var places := {}
		for i in card.get_surface_count():
			for place in card.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV2]:
				places[place] = true
		check(places.size() == 1, "The same light all round: " + title)
