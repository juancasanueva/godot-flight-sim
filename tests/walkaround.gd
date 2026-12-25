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


func check_staff(room) -> void:
	for role in ["marshaller", "inspector"]:
		var at: Vector3 = room.stage.service.staff[role].global_position
		check(not room.walk._clear(Vector2(at.x, at.z), false, Vector2.ZERO), "Cannot walk through the %s" % role)


func check_orbit_clearance(room) -> void:
	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_DOWN
	wheel.pressed = true
	for i in 6:
		game._unhandled_input(wheel)
	check(is_equal_approx(room.zoom, 1.37), "Wheel reaches the wide hangar view")
	# Everything that stands or hangs before a side wall: rails, decks, benches and equipment.
	var frame: Array[MeshInstance3D] = []
	for piece: MeshInstance3D in room.stage.find_children("*", "MeshInstance3D", true, false):
		var box: AABB = piece.global_transform * piece.get_aabb()
		if piece.layers == room.stage.BUILDING and box.size.x < 8 and absf(box.get_center().x) > 14:
			frame.append(piece)
	check(frame.size() == 6, "Gallery, benches and equipment on both sides")
	for side in [-1, 1]:
		for pitch in [.105, .44]:
			room.angles = Vector2(side * PI / 2, pitch)
			room.advance(1.0)
			var clear := true
			for piece in frame:
				var near_side: bool = (piece.global_transform * piece.get_aabb()).get_center().x * side > 0
				var opacity := 1.0 - piece.transparency if piece.is_visible_in_tree() else 0.0
				clear = clear and is_equal_approx(opacity, 0.0 if near_side else 1.0)
			check(clear, "Clear near-side steelwork only: %s, pitch %s" % [side, pitch])
	room.angles = Vector2(PI / 4, .105)
	room.advance(1.0)
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	for i in 12:
		game._unhandled_input(wheel)
	room.advance(1.0)
	for piece in frame:
		check(piece.is_visible_in_tree() and piece.transparency == 0, "Restore steelwork on zoom-in")
	key(KEY_1)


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
	check_orbit_clearance(room)
	key(KEY_V)
	room.advance(.1)
	check_loader(room)
	check_staff(room)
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
