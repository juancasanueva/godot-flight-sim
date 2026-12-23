extends "res://tests/fulcrum_light.gd"
## The baked light of the F-16 cockpit, and a panel that stays sharp at speed.

var gyros := ["Attitude", "Standby"]


func _init() -> void:
	jet = "Falcon"
	station = load("res://flight/cockpit/viper.gd")
	sheets = "viper"
	mute = ["seat", "canopy"]
	windows = {"Radar": false, "Map": false, "Data": false, "Threats": false, "Compass": false, "Dispenser": false, "Faults": false,
		"FuelFlow": true, "Alpha": true, "Climb": true, "Total": true}
	gauge = "Climb"
	gauge_shape = 124 / 36.0


func check_windows(dash: Node3D) -> void:
	super(dash)
	for title: String in gyros:
		check(dash.get_node(title).material_override.shader == preload("res://flight/cockpit/crafted_ball.gdshader"), title + " takes the light of the cockpit")


func check_day(dash: Node3D) -> void:
	var lens: ShaderMaterial = game.presentation.optics
	game.plane.speed = 250.0
	game.presentation.previous = -game.camera.global_basis.z
	game.presentation._camera(.016, 250.0)
	check(lens.get_shader_parameter("rush") == 0.0 and lens.get_shader_parameter("pan") == Vector2.ZERO, "Speed does not smear the panel")
	key(KEY_I)
	game.move_camera(0)
	game.presentation.previous = -game.camera.global_basis.z
	game.presentation._camera(.016, 250.0)
	check(lens.get_shader_parameter("rush") > 0.0, "Speed blurs the world outside the cockpit")
	key(KEY_I)
	game.move_camera(0)
	super(dash)
