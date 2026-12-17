extends "res://tests/lighting.gd"


func movement(code: Key, down: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.keycode = code
	event.pressed = down
	game._unhandled_input(event)


func check_loader(room) -> void:
	var loader: Node3D = room.stage.service.get_node_or_null("WeaponsLoader")
	if not ResourceLoader.exists("res://models/local/weapons_loader.glb"):
		check(not loader and OS.get_environment("BAY_REQUIRE_LOADER") != "1", "Optional hangar loader")
		return
	check(loader != null, "Park the weapons loader in the hangar")
	if not loader:
		return
	var vehicle := loader.find_child("Cube__0", true, false) as MeshInstance3D
	check(vehicle != null, "Use the supplied loader mesh")
	if vehicle:
		var floor_y := INF
		for vertex in vehicle.mesh.get_faces():
			floor_y = minf(floor_y, (vehicle.global_transform * vertex).y)
		check(absf(floor_y + 2.0) < .002, "Loader tires touch the floor")
	var phoenix := loader.get_node_or_null("AIM54") as MeshInstance3D
	if ResourceLoader.exists(preload("res://flight/airframe/us_pack.gd").PATH):
		check(phoenix != null, "Display the Phoenix from the US pack")
		if phoenix:
			var bounds := phoenix.transform * phoenix.get_aabb()
			check(absf(bounds.size.x - 3.96) < .01 and absf(bounds.get_center().x - 1.785) < .01,
				"Full-size Phoenix centered on the lifting pad")
	else:
		check(not phoenix, "Empty loader without the US pack")
	var center := Vector2(loader.position.x, loader.position.z)
	check(not room.walk._clear(center, false, Vector2.ZERO), "Cannot walk through the loader")


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var live: Transform3D = game.jet.transform
	key(KEY_TAB)
	var room = game.hangar
	var camera: Camera3D = room.camera
	key(KEY_V)
	room.advance(.1)
	check_loader(room)
	check(is_equal_approx(camera.position.y, -.34), "Walk at 1.66 m above the hangar floor")
	if failed:
		quit(1)
		return
	await shot("walkaround")
	var start := camera.position
	var front := -camera.basis.z
	movement(KEY_W, true)
	room.advance(.6)
	movement(KEY_W, false)
	check((camera.position - start).dot(front) > .9, "Walk forward along gaze")
	var stop := camera.position
	room.advance(.3)
	check(camera.position == stop, "Release stops movement")
	var drag := InputEventMouseMotion.new()
	drag.button_mask = MOUSE_BUTTON_MASK_RIGHT
	drag.relative = Vector2(220, -60)
	game._unhandled_input(drag)
	room.advance(.1)
	check(camera.position == stop and front.dot(-camera.basis.z) < .9, "Look around without orbiting")
	key(KEY_F)
	movement(KEY_D, true)
	room.advance(.5)
	movement(KEY_D, false)
	check(room.photo and camera.position.distance_to(stop) > .7, "Strafe while composing a photo")
	key(KEY_ESCAPE)
	key(KEY_ESCAPE)
	room.advance(1)
	check(room.visible and not room.photo and camera.fov < 45, "Escape steps back to orbit")
	# Approach the empty boarding spot, then recall the ladder around us.
	key(KEY_G)
	room.advance(2)
	key(KEY_V)
	room.advance(.1)
	var destination := Vector3(-2.2, camera.position.y, room.effects.trim.helmet.global_position.z)
	var direction := camera.position.direction_to(destination)
	drag.relative = Vector2((camera.rotation.y - atan2(-direction.x, -direction.z)) / .004, 0)
	game._unhandled_input(drag)
	movement(KEY_W, true)
	room.advance(camera.position.distance_to(destination) / 2.25)
	movement(KEY_W, false)
	check(camera.position.distance_to(destination) < .02, "Boarding spot opens when equipment clears")
	key(KEY_G)
	room.advance(2)
	movement(KEY_S, true)
	room.advance(.8)
	movement(KEY_S, false)
	check(camera.position.distance_to(destination) > 1, "Returning equipment cannot trap the inspector")
	key(KEY_V)
	for i in room.choices.size():
		if room.loadout.available:
			key(KEY_5)
		var mask: int = room.loadout.selected
		key(KEY_V)
		movement(KEY_W, true)
		room.advance(12)
		movement(KEY_W, false)
		check(camera.position.x < 0 and camera.position.x > -7, "Cannot cross the airframe")
		check(room.loadout.selected == mask, "Walking never changes loadout")
		movement(KEY_S, true)
		room.advance(25)
		movement(KEY_S, false)
		check(absf(camera.position.x) < 19 and absf(camera.position.z) < 22, "Stay inside hangar")
		key(KEY_3)
		room.advance(1)
		check(camera.fov < 45, "View presets leave walk mode")
		key(KEY_RIGHT)
	key(KEY_V)
	key(KEY_SPACE)
	room.advance(1)
	check(room.starting and camera.fov < 45 and game.jet.transform == live, "Departure takes camera control")
	key(KEY_ESCAPE)
	key(KEY_TAB)
	check(room.camera.fov < 45, "Reopen in orbit")
	quit(1 if failed else 0)
