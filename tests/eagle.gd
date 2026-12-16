extends "res://tests/lighting.gd"

func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var original: Node3D = game.jet
	key(KEY_TAB)
	var room = game.hangar
	var strike := ResourceLoader.exists("res://models/local/strike.glb")
	key(KEY_LEFT)
	if strike:
		key(KEY_LEFT)
	if not ResourceLoader.exists("res://models/local/eagle.glb"):
		check(OS.get_environment("BAY_REQUIRE_EAGLE") != "1", "Eagle must be installed")
		check(not room.effects.get_parent().has_node("EagleBody"), "Skip absent Eagle")
		quit(1 if failed else 0)
		return
	var display: Node3D = room.effects.get_parent()
	if not display.has_node("EagleBody"):
		push_error("The F-15EX precedes the optional F-15E")
		quit(1)
		return
	var bounds: AABB = display.get_node("EagleBody").get_aabb()
	check(absf(bounds.size.z - 19.4) < .15 and absf(bounds.size.x - 13.0) < .15, "Eagle scale")
	check(not room.effects.trim.pilot.is_visible_in_tree() and not room.effects.plume.visible, "Empty studio")
	check(not room.effects.trim.pilot.get_node("RearPilot").is_visible_in_tree(), "Rear seat is empty")
	check(game.jet == original, "Preview leaves live aircraft untouched")
	for leg in room.effects.trim.gear.get_children():
		var wheel: MeshInstance3D = leg.wheel
		var world_bounds := wheel.global_transform * wheel.get_aabb()
		check(absf(world_bounds.position.y + 2.0) < .002, "%s touches floor" % leg.name)
	await shot("eagle-studio")
	for i in [KEY_2, KEY_3, KEY_4]:
		key(i)
		room.advance(1.0)
		await shot("eagle-view-" + str(i - KEY_0))
	key(KEY_RIGHT)
	if strike:
		key(KEY_RIGHT)
	check(room.effects.trim.airframe == "Falcon", "Right wraps to Falcon")
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	var last := 2 if ResourceLoader.exists("res://models/local/hornet.glb") else 1
	click.position = room._slot(last).get_center()
	game._unhandled_input(click)
	key(KEY_SPACE)
	key(KEY_SPACE)
	check(game.state == game.FLYING and game.jet.has_node("EagleBody"), "Click and fly the Eagle")
	check(game.effects.livery_name(0) == "Eagle II", "Eagle paint label")
	check(game.effects.trim.pilot.get_node("RearPilot").is_visible_in_tree(), "Crew in flight")
	check(not game.effects.trim.gear.visible, "Retracted gear")
	var plume = game.effects.plume
	check(plume.get_child_count() == 2 and is_equal_approx(plume.position.x * -2, plume.get_child(1).position.x),
		"Twin exhaust effects")
	check(absf(game.effects.trim.trail_tip.x - 6.46) < .1, "Trails at Eagle tips")
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("eagle-flight")
	var pose: Transform3D = game.jet.transform
	key(KEY_TAB)
	key(KEY_RIGHT)
	if strike:
		key(KEY_RIGHT)
	key(KEY_ESCAPE)
	check(game.effects.trim.airframe == "Falcon" and game.jet.transform == pose, "Switch back without respawn")
	quit(1 if failed else 0)
