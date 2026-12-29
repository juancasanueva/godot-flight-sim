extends SceneTree
## Exercise the presentation through the same key events as a player.

var failed := false
var game
var screen := SubViewport.new()

func _initialize() -> void:
	call_deferred("test")

func key(code: int) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	game._unhandled_input(event)

# In flight the first press only asks, see tests/restart.gd.
func restart() -> void:
	for press in 2:
		key(KEY_R)

func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)

func shot(label: String) -> void:
	for i in 16:
		await process_frame
	var folder := OS.get_environment("BAY_CAPTURE")
	if not folder.is_empty() and DisplayServer.get_name() != "headless":
		screen.get_texture().get_image().save_png(folder.path_join(label + ".png"))

func test() -> void:
	await lighting()
	key(KEY_U)
	check(game.sun_preset == 0 and game.bay.facades.get_shader_parameter("night") == 0.0, "daylight restored")
	quit(1 if failed else 0)

func lighting() -> void:
	screen.size = Vector2i(1600, 900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_5)
	key(KEY_SPACE)
	key(KEY_H)
	check(game.route == 4 and game.plane.position.y < 160, "low bridge pass")
	var env: Environment = game.weather.env
	check(env.volumetric_fog_enabled, "marine layer active")
	await shot("marine")
	key(KEY_F)
	check(not env.volumetric_fog_enabled, "fog switch")
	await shot("clear")
	key(KEY_F)
	key(KEY_2)
	for i in 3:
		key(KEY_U)
	check(game.sun_preset == 3 and env.adjustment_enabled, "night grade")
	var field = game.bay.ground.get_shader_parameter("field")
	check(field != null and game.bay.street.get_shader_parameter("field") == field,
		"Street light color matches the surrounding terrain")
	await shot("night")
	key(KEY_H)
