extends "res://tests/viper_light.gd"
## The baked light of the F-22A cockpit.


func _init() -> void:
	jet = "Raptor"
	station = load("res://flight/cockpit/raptor.gd")
	sheets = "raptor"
	mute = ["seat"]
	windows = {"LeftDisplay": false, "RightDisplay": false, "MainDisplay": false, "CentreDisplay": false, "CrewDisplay": false, "StandbyDisplay": false,
		"Upfront 0": false, "Radio": false}
	gyros = []
	gauge = "CrewDisplay"
	gauge_shape = 360 / 500.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check_baked_windows()
