extends "res://tests/viper_light.gd"
## The baked light of the Gripen cockpit.


func _init() -> void:
	jet = "Gripen"
	station = load("res://flight/cockpit/gripen.gd")
	sheets = "gripen"
	windows = {"LeftDisplay": false, "RightDisplay": false, "CentreDisplay": false, "SystemsPage": false, "Radio": false,
		"CaptionPanel": false, "Keypad": false}
	gyros = []
	gauge = "CaptionPanel"
	gauge_shape = 528 / 672.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check_baked_windows()
