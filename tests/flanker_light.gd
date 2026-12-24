extends "res://tests/viper_light.gd"
## The baked light of the Su-35S cockpit.


func _init() -> void:
	jet = "Flanker"
	station = load("res://flight/cockpit/flanker.gd")
	sheets = "flanker"
	mute = []
	windows = {"LeftDisplay": false, "RightDisplay": false, "SideDisplay": false, "Entry": false, "Radio": false, "Azimuth": false, "Standby": false}
	gyros = []
	gauge = "Radio"
	gauge_shape = 14 / 54.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check_baked_windows()
