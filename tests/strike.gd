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
	key(KEY_LEFT)
	for later in ["Barak", "Flanker", "Tomcat"]:
		if room.choices.has(later):
			key(KEY_LEFT)
	if not ResourceLoader.exists("res://models/local/strike.glb"):
		check(OS.get_environment("BAY_REQUIRE_STRIKE") != "1", "Strike Eagle must be installed")
		check(not room.choices.has("Strike"), "Absent artwork has no slot")
		quit(1 if failed else 0)
		return
	var display: Node3D = room.effects.get_parent()
	if not display.has_node("StrikeBody"):
		push_error("Select the F-15E")
		quit(1)
		return
	var bounds: AABB = display.get_node("StrikeBody").get_aabb()
	check(absf(bounds.size.z - 19.4) < .15 and absf(bounds.size.x - 13.4) < .15, "Strike Eagle scale")
	check(room.effects.trim.aircraft_label == "F-15E", "Model label distinguishes the F-15E")
	check(room.effects.livery_name(0) == "Strike Eagle", "Source paint label")
	check(game.jet == original, "Hangar preview does not swap the live aircraft")
	check(not room.effects.trim.pilot.is_visible_in_tree() and not room.effects.plume.visible, "Empty studio")
	check(not room.effects.trim.pilot.get_node("RearPilot").is_visible_in_tree(), "Rear seat is empty")
	for leg in room.effects.trim.gear.get_children():
		var wheel: MeshInstance3D = leg.wheel
		var bounds3 := wheel.global_transform * wheel.get_aabb()
		check(absf(bounds3.position.y + 2.0) < .002, "%s touches the floor" % leg.name)
	await shot("strike-studio")
	for i in [KEY_2, KEY_3, KEY_4]:
		key(i)
		room.advance(1.0)
		await shot("strike-view-" + str(i - KEY_0))
	key(KEY_RIGHT)
	for later in ["Tomcat", "Flanker", "Barak"]:
		if room.choices.has(later):
			key(KEY_RIGHT)
	check(room.effects.trim.airframe == "Falcon", "Right wraps to Falcon")
	var index := 1
	for model in ["hornet", "eagle"]:
		if ResourceLoader.exists("res://models/local/" + model + ".glb"):
			index += 1
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	click.position = room._slot(index).get_center()
	game._unhandled_input(click)
	key(KEY_SPACE)
	key(KEY_SPACE)
	check(game.state == game.FLYING and game.jet.has_node("StrikeBody"), "Fly the Strike Eagle")
	check(game.effects.trim.pilot.get_node("RearPilot").is_visible_in_tree(), "Both seats occupied")
	check(not game.effects.trim.gear.visible, "Gear stowed")
	var plume = game.effects.plume
	check(plume.get_child_count() == 2 and is_equal_approx(plume.position.x * -2, plume.get_child(1).position.x),
		"Twin exhausts")
	check(game.effects.trim.trail_tip.distance_to(Vector3(6.62,.55,4.45)) < .1, "Strike Eagle trails")
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("strike-flight")
	game.effects.set_livery(2)
	var body = game.jet.get_node("StrikeBody")
	for surface in body.mesh.get_surface_count():
		check(body.get_active_material(surface).get_shader_parameter("scheme") == 2, "All paint maps switch")
	await shot("strike-paint")
	key(KEY_TAB)
	key(KEY_LEFT)
	key(KEY_ESCAPE)
	if ResourceLoader.exists("res://models/local/eagle.glb"):
		check(game.jet.has_node("EagleBody"), "Switch directly back to the F-15EX")
	quit(1 if failed else 0)
