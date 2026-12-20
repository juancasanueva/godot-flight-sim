extends "res://tests/lighting.gd"

func click(p: Vector2) -> void:
	var mouse := InputEventMouseButton.new()
	mouse.button_index = MOUSE_BUTTON_LEFT
	mouse.position = p
	mouse.pressed = true
	game._unhandled_input(mouse)

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	await process_frame
	game.set_physics_process(false)
	key(KEY_SPACE)
	var pos: Vector3 = game.plane.position
	key(KEY_M)
	game._physics_process(0.1)
	check(game.plane.position == pos,"map suspends motion")
	if not "chart" in game:
		quit(1)
		return
	await shot("map")
	key(KEY_ESCAPE)
	game._physics_process(0.1)
	check(game.plane.position != pos and not game.chart.visible,"return to live flight")
	key(KEY_M)
	key(KEY_DOWN)
	key(KEY_ENTER)
	check(game.route == 1 and game.state == game.FLYING,"keyboard launch")
	key(KEY_M)
	click(game.chart.pin(10))
	await shot("tour_map")
	click(game.chart.LAUNCH.get_center())
	check(game.route == 10 and game.beacon.visible,"tour marker launch")
	await shot("sightseeing")
	key(KEY_M)
	var point := Vector2(10230,12700)
	click(game.chart.project(point))
	key(KEY_RIGHT)
	await shot("custom")
	key(KEY_SPACE)
	var spawn: Vector3 = game.plane.position
	check(Vector2(spawn.x,spawn.z).distance_to(point)<2 and game.clearance >= 350,"custom safe spawn")
	key(KEY_R)
	check(game.plane.position == spawn,"custom retry")
	key(KEY_0)
	check(game.weather.condition == 1 and game.route == 9 and game.runway.assist == false,"dusk challenge")
	await shot("dusk")
	if DisplayServer.get_name() != "headless":
		await check_fighter()
	print("Chart: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func check_fighter() -> void:
	# Use open water so pins and labels can't be mistaken for the jet.
	key(KEY_M)
	for page in ["routes", "airports"]:
		for course in [0,90]:
			game.plane.spawn(Vector3(12000,500,16500),course)
			game.chart.queue_redraw()
			await shot("fighter_%s_%d" % [page,course])
			var center: Vector2 = game.chart.location(game.plane.position)
			var direction := Vector2.UP.rotated(deg_to_rad(course))
			var img := screen.get_texture().get_image()
			var nose := img.get_pixelv(Vector2i(center + direction * 15))
			var wing := img.get_pixelv(Vector2i(center + direction.orthogonal() * 9 - direction * 3))
			check(nose.b > 0.75 and wing.b > 0.75, "%s fighter at heading %d" % [page,course])
		key(KEY_TAB)
