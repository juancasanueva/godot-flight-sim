extends "res://tests/lighting.gd"
## The baked light of a cockpit, here the MiG-29's: its sheets, the paint of every surface, windows and
## words, the shadows of the sun, the look at the sky, and nothing of it in other cockpits.
const Craft := preload("res://flight/cockpit/craft.gd")
const Station := preload("res://flight/cockpit/station.gd")
const SHADERS := [Craft.Crafted, Craft.Print, Craft.Glass, Craft.Dial, preload("res://flight/cockpit/crafted_ball.gdshader")]
## What differs from one jet to the next; viper_light.gd has its own.
var jet := "Fulcrum"
var station: GDScript = load("res://flight/cockpit/fulcrum.gd")
var sheets := "fulcrum"
var mute := ["seat"] # Models without words.
var sunken := [] # Windows at the bottom of narrow slots, where little of the sky arrives.
var windows := {"Attitude": true, "Course": true, "Fuel": true, "Telltales": true, "Repeater": false, "Ekran": false} # Printed or glowing.
var gauge := "Fuel" # A tall window,
var gauge_shape := 105 / 29.6 # and its height by its width in the model.


func test() -> void:
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_6)
	key(KEY_ENTER)
	key(KEY_I)
	game.effects.trim.airframe = jet
	game.move_camera(0)
	var dash = game.panel.dashboard
	if dash.get_script() != station:
		push_error(jet + " needs its modelled cockpit")
		quit(1)
		return
	check_sheets()
	check_surfaces(dash)
	check_windows(dash)
	check_shadows()
	check_day(dash)
	check_others(dash)
	print(jet, " light: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func check_sheets() -> void:
	for part in ["front", "sides", "canopy", "seat"]:
		for title in ["sky", "sky_sides", "bounce", "bounce_sides", "lamps", "edges"]:
			var path := Craft.FOLDER + "%s_%s_%s.webp" % [sheets, part, title]
			check(ResourceLoader.exists(path) and load(path) is Texture2D, "A sheet of light is missing: " + path)
		if part not in mute:
			check(ResourceLoader.exists(Craft.FOLDER + "%s_%s_print.webp" % [sheets, part]), "Words are missing: " + part)


# Every surface of the models has its paint; only lamps and clear lids keep the engine's.
func check_surfaces(dash: Node3D) -> void:
	var made := 0
	for part: MeshInstance3D in dash.find_children("*", "MeshInstance3D", true, false):
		if part.get_viewport() != dash.get_viewport() or not part.mesh is ArrayMesh:
			continue
		for i in part.mesh.get_surface_count():
			var title: String = part.mesh.surface_get_material(i).resource_name.get_slice(".", 0)
			var paint := part.get_active_material(i)
			var bulb := title.trim_prefix("Print ")
			var plain: bool = bulb.begins_with("Lamp ") or bulb.begins_with("Aoa") or bulb in ["Combiner", "MasterCaution", "Gear locked",
				"Glass edge", "Projector", "Phosphor", "MFD green", "Clear lid", "Smoked glass", "Mirror"]
			check(plain or paint is ShaderMaterial and paint.shader in SHADERS, "No paint for %s on %s" % [title, part.name])
			if paint is ShaderMaterial and paint.shader == Craft.Crafted:
				made += 1
				for map in ["sky_map", "sky_sides", "bounce_map", "bounce_sides", "lamps_map", "edge_map", "relief", "wear", "skylight", "shade_map"]:
					check(paint.get_shader_parameter(map) is Texture, "%s has no %s" % [title, map])
				check(part.mesh.surface_get_format(i) & Mesh.ARRAY_FORMAT_TEX_UV2 != 0, "No place on the sheet for " + title)
	check(made > 60, "%d painted surfaces" % made)


func check_windows(dash: Node3D) -> void:
	for title: String in windows:
		var glass: ShaderMaterial = dash.get_node(title).material_override
		check(glass.shader == Craft.Dial, title + " takes the light of the cockpit")
		check(glass.get_shader_parameter("printed") == (1.0 if windows[title] else 0.0), title + " glows or is printed")
		var middle: Vector2 = glass.get_shader_parameter("sheet_middle")
		var across: Vector2 = glass.get_shader_parameter("sheet_right")
		var up: Vector2 = glass.get_shader_parameter("sheet_up")
		check(Rect2(0, 0, 1, 1).has_point(middle) and absf(across.normalized().dot(up.normalized())) < .02, title + " lies square on the sheet")
	# Wider than tall in the panel, wider than tall on the sheet.
	var face: ShaderMaterial = dash.get_node(gauge).material_override
	var ratio: float = face.get_shader_parameter("sheet_up").length() / face.get_shader_parameter("sheet_right").length()
	check(absf(ratio - gauge_shape) < .1, "%s keeps its shape on the sheet: %.2f" % [gauge, ratio])


# A window that the bake left out, as it does with clear materials, stays black by day.
func check_baked_windows() -> void:
	for part in ["front", "sides", "canopy"]:
		var model: Node = load("res://models/interior/%s_%s.glb" % [sheets, part]).instantiate()
		var sheet: Image = load(Craft.FOLDER + "%s_%s_sky.webp" % [sheets, part]).get_image()
		sheet.decompress()
		for window: MeshInstance3D in model.find_children("Screen *", "MeshInstance3D", true, false):
			var place := Craft.light_of(window.mesh)
			var light := 0.0
			for i in 25:
				var at: Vector2 = place[0] + place[1] * (i % 5 - 2) * .45 + place[2] * (i / 5 - 2) * .45
				light += sheet.get_pixelv(Vector2i(at * sheet.get_width())).get_luminance() / 25
			check(light > (.03 if window.name in sunken else .1), "%s receives skylight: %.3f" % [window.name, light])
		model.free()


# A place lands where the camera that looks from the sun sees it, and higher when nearer to it.
func check_shadows() -> void:
	var shared: ShaderInclude = load("res://flight/cockpit/crafted.gdshaderinc")
	check(shared.code.contains("SHADE_SIDE = %d.0;" % Craft.SHEET), "The shader knows the size of the sheet of shadows")
	for sun: Vector3 in [Vector3(0, 1, 0), Vector3(-.93, .29, .23).normalized(), Vector3(.2, .1, -1).normalized(), Vector3(.1, .97, .1).normalized()]:
		var frame := Craft.shadow_frame(sun)
		var axes := Craft._toward(sun)
		check(absf(axes.determinant() - 1) < .001 and axes.z.dot(sun) > .999, "A camera from the sun at %s" % sun)
		for at: Vector3 in [Craft.MIDDLE, Vector3(.3, -.2, -.6), Vector3(-.4, .3, .1)]:
			var seen := frame * Vector4(at.x, at.y, at.z, 1)
			var away := at - Craft.MIDDLE
			var expected := Vector3(.5 + away.dot(axes.x) / Craft.SPAN, .5 - away.dot(axes.y) / Craft.SPAN, away.dot(sun))
			check(Vector3(seen.x, seen.y, seen.z).distance_to(expected) < .0001, "Shadow of %s under the sun at %s" % [at, sun])


func check_day(dash: Node3D) -> void:
	game.weather.set_hour(12)
	dash.craft._wait = 0
	dash.fly(game, .016, 0, 1)
	check(dash.craft._drawn.y > .3, "The shadows follow the sun")
	check(dash.craft._air.sky == game.weather.env.sky, "The probe looks at the sky of the game")
	var words: ShaderMaterial = dash._letters[0]
	check(words.get_shader_parameter("glow") < .01, "Letters are dark at noon")
	game.weather.set_hour(23)
	dash.fly(game, .016, 0, 1)
	check(words.get_shader_parameter("glow") > .3, "Letters burn at night")
	dash.fly(game, .016, 0, 0)
	check(words.get_shader_parameter("glow") < .01, "Letters go out with the lamps")
	game.panel.fly(game, .016)
	check(not game.panel.optics.lamps.any(func(lamp) -> bool: return lamp.visible), "Its lamps are baked")
	dash.suspend()
	check(dash.craft._probe.render_target_update_mode == SubViewport.UPDATE_DISABLED
		and dash.craft._shade.render_target_update_mode == SubViewport.UPDATE_DISABLED, "No work outside the cockpit")


# The cockpits without a model of their own keep the lamps of optics.gd.
func check_others(_dash: Node3D) -> void:
	game.panel.select_aircraft("Plain")
	var other: Node3D = game.panel.standard
	check(other.visible and not game.panel.dashboard is Station, "A jet without a model has the common cockpit")
	game.weather.set_hour(23)
	game.panel.fly(game, .016)
	check(game.panel.optics.lamps.all(func(lamp) -> bool: return lamp.visible), "Its lamps light it")
	for part: MeshInstance3D in other.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var paint := part.get_active_material(i) as ShaderMaterial
			check(paint == null or paint.shader not in SHADERS, "Its parts have no baked light")
