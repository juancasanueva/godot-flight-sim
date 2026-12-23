extends "res://tests/viper_light.gd"
## The baked light of the A-10 cockpit.


func _init() -> void:
	jet = "Warthog"
	station = load("res://flight/cockpit/warthog.gd")
	sheets = "warthog"
	mute = []
	windows = {"LeftDisplay": false, "RightDisplay": false, "Threats": false, "Clock": false, "Signals": false, "Control": false,
		"Course": true, "Knots": true, "Height": true, "Total": true, "Cautions": true, "Whiskey": true, "Radio": true}
	gauge = "Signals"
	gauge_shape = 22 / 94.0


# Dark marks on the pale half of the horizon; other jets print both halves alike.
func check_windows(dash: Node3D) -> void:
	super(dash)
	for title in ["Attitude", "Standby"]:
		var ball: ShaderMaterial = dash.get_node(title).material_override
		var above: Color = ball.get_shader_parameter("mark_above")
		check(above.a == 1 and above.get_luminance() < .3, title + " can be read against its white sky")
	check_baked_windows()


# A window that the bake left out, as it does with clear materials, stays black by day.
func check_baked_windows() -> void:
	for part in ["front", "sides", "canopy"]:
		var model: Node = load("res://models/interior/warthog_%s.glb" % part).instantiate()
		var sheet: Image = load("res://models/interior/light/warthog_%s_sky.webp" % part).get_image()
		sheet.decompress()
		for window: MeshInstance3D in model.find_children("Screen *", "MeshInstance3D", true, false):
			var place := Craft.light_of(window.mesh)
			var light := 0.0
			for i in 25:
				var at: Vector2 = place[0] + place[1] * (i % 5 - 2) * .45 + place[2] * (i / 5 - 2) * .45
				light += sheet.get_pixelv(Vector2i(at * sheet.get_width())).get_luminance() / 25
			check(light > .1, "%s receives skylight: %.3f" % [window.name, light])
		model.free()


func check_others(dash: Node3D) -> void:
	super(dash)
	game.panel.select_aircraft("Falcon")
	check(game.panel.dashboard.balls[0].get_shader_parameter("mark_above") == null, "The marks of the F-16 stay white")
