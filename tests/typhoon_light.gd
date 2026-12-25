extends "res://tests/viper_light.gd"
## The baked light of the Typhoon cockpit.


func _init() -> void:
	jet = "Typhoon"
	station = load("res://flight/cockpit/typhoon.gd")
	sheets = "typhoon"
	mute = ["canopy"]
	windows = {"LeftDisplay": false, "RightDisplay": false, "CentreDisplay": false, "DataWindow": false, "StandbyDisplay": false,
		"WarningPanel": false, "EntryWindow": false, "Tacan": false}
	gyros = []
	gauge = "WarningPanel"
	gauge_shape = 520 / 640.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check_baked_windows()
