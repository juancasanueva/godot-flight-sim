extends "res://tests/viper_light.gd"
## The baked light of the Rafale cockpit.


func _init() -> void:
	jet = "Rafale"
	station = load("res://flight/cockpit/rafale.gd")
	sheets = "rafale"
	mute = ["canopy"]
	windows = {"LeftDisplay": false, "RightDisplay": false, "LevelDisplay": false, "TouchPanel": false, "PilotWindow": false,
		"StandbyDisplay": false, "EngineWindow": false, "RadioWindow": false}
	gyros = []
	gauge = "TouchPanel"
	gauge_shape = 62 / 71.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check_baked_windows()
