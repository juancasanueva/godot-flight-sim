extends "res://tests/viper_light.gd"
## The baked light of the Su-57 cockpit.


func _init() -> void:
	jet = "Felon"
	station = load("res://flight/cockpit/felon.gd")
	sheets = "felon"
	mute = []
	windows = {"WideDisplay": false, "UpperDisplay": false, "SideDisplay": false}
	gyros = []
	gauge = "SideDisplay"
	gauge_shape = 158 / 118.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	check_baked_windows()
