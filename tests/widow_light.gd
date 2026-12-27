extends "res://tests/viper_light.gd"
## The baked light of the YF-23 cockpit.


func _init() -> void:
	jet = "Widow"
	station = load("res://flight/cockpit/widow.gd")
	sheets = "widow"
	mute = ["canopy"]
	gyros = ["Standby"]
	windows = {"LeftDisplay": false, "RightDisplay": false, "CentreDisplay": false, "Engines": false, "Radio": false}
	for i in 6:
		windows["Upfront %d" % i] = false
	gauge = "Engines"
	gauge_shape = 182 / 82.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check_baked_windows()
