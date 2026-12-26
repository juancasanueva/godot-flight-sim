extends "res://tests/viper_light.gd"
## The baked light of the F-35 cockpit.


func _init() -> void:
	jet = "Lightning"
	station = load("res://flight/cockpit/lightning.gd")
	sheets = "lightning"
	mute = ["canopy"]
	windows = {"LargeDisplay": false, "StandbyDisplay": false, "BrakeCounter": false}
	gyros = []
	gauge = "StandbyDisplay"
	gauge_shape = 74 / 67.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check_baked_windows()
