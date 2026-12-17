extends "res://tests/lighting.gd"

func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var falcon := "FalconBody" if game.jet.has_node("FalconBody") else "jet"
	var length: float = game.jet.get_node(falcon).get_aabb().size.z
	var original: Transform3D = game.jet.transform
	key(KEY_TAB)
	var room = game.hangar
	key(KEY_RIGHT)
	var display: Node3D = room.effects.get_parent()
	if not ResourceLoader.exists("res://models/local/hornet.glb"):
		check(OS.get_environment("BAY_REQUIRE_HORNET") != "1", "Super Hornet must be installed")
		var next := falcon
		if ResourceLoader.exists("res://models/local/eagle.glb"):
			next = "EagleBody"
		elif ResourceLoader.exists("res://models/local/strike.glb"):
			next = "StrikeBody"
		elif room.choices.has("Tomcat"):
			next = "TomcatBody"
		elif room.choices.has("Flanker"):
			next = "FlankerBody"
		elif room.choices.has("Barak"):
			next = "BarakBody"
		check(display.has_node(next), "Skip absent Hornet")
		quit(1 if failed else 0)
		return
	if not display.has_node("HornetBody"):
		push_error("Right arrow selects the Super Hornet in the hangar")
		quit(1)
		return
	var size3: Vector3 = display.get_node("HornetBody").get_aabb().size
	check(size3.z > length * 1.15 and size3.z < length * 1.28, "F-18 is larger at the same scale")
	check(not room.effects.trim.pilot.is_visible_in_tree() and not room.effects.plume.visible, "Empty display")
	check(not room.effects.trim.pilot.get_node("RearPilot").is_visible_in_tree(), "Rear seat is empty too")
	check(room.effects.trim.gear.get_child_count() == 3, "All gear assemblies present")
	for leg in room.effects.trim.gear.get_children():
		# The axle can be correctly positioned while the tire mesh is offset.
		var wheel: MeshInstance3D = leg.wheel
		var bottoms := [INF, INF] if leg.name == "NoseGear" else [INF]
		for surface in wheel.mesh.get_surface_count():
			var vertices: PackedVector3Array = wheel.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
			for vertex in vertices:
				var point := wheel.to_global(vertex)
				var side := int(bottoms.size() == 2 and point.x > 0)
				bottoms[side] = minf(bottoms[side], point.y)
		for bottom in bottoms:
			check(absf(bottom + 2.0) < .002, "%s tire touches floor (y=%.4f)" % [leg.name, bottom])
	check(game.jet.has_node(falcon) and game.jet.transform == original, "Preview leaves live flight alone")
	await shot("hornet-studio")
	var body := display.get_node("HornetBody") as MeshInstance3D
	var edges := await leading_edges(body)
	var tip: Vector3 = room.effects.trim.starboard.position
	key(KEY_Y)
	room.advance(.8)
	var midway: float = room.effects.trim.starboard.position.y
	room.advance(2)
	check(tip.y < midway and midway < room.effects.trim.starboard.position.y, "Fold progressively")
	check(room.effects.trim.port.position.y > 2.3, "Both tips raised")
	await shot("hornet-folded")
	if not edges.is_empty():
		check(edges == await leading_edges(body), "Both inboard leading edges stay fixed during fold")
	key(KEY_Y)
	room.advance(3)
	check(room.effects.trim.starboard.position.is_equal_approx(tip), "Unfold to exact rest position")
	for i in [KEY_2, KEY_3, KEY_4]:
		key(i)
		room.advance(1.0)
		await shot("hornet-view-" + str(i - KEY_0))
	key(KEY_Y)
	room.advance(3)
	key(KEY_SPACE)
	room.advance(2.5)
	check(room.effects.trim.starboard.position.is_equal_approx(tip), "Unfold before departure")
	key(KEY_SPACE)
	check(game.state == game.FLYING and game.jet.has_node("HornetBody"), "Fly the selected aircraft")
	check(game.effects.trim.pilot.is_visible_in_tree(), "Crew visible in flight")
	check(game.effects.trim.pilot.get_node("RearPilot").is_visible_in_tree(), "Rear crew in flight")
	var plume = game.effects.plume
	var other = plume.get_child(1)
	check(plume.position.x < 0 and is_equal_approx(plume.position.x * 2, -other.position.x),
		"Twin exhausts are centered on opposite sides")
	check(game.effects.trim.trail_tip.distance_to(Vector3(6.40,0.52,4.04)) < .02, "Hornet wingtip trail")
	check(game.effects.livery_name(0) == "Super Hornet", "Aircraft paint follows the selection")
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("hornet-flight")
	check(game.jet.get_node("HornetClosed").visible, "Gear is stowed in flight")
	if DisplayServer.get_name() != "headless":
		await check_exhausts()
	game.effects.set_livery(2)
	game.cinema.record(game.plane,game)
	var pose: Transform3D = game.jet.transform
	key(KEY_TAB)
	key(KEY_LEFT)
	check(room.effects.get_parent().has_node(falcon), "Left arrow previews the F-16")
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	click.position = room._slot(1).get_center()
	game._unhandled_input(click)
	key(KEY_ESCAPE)
	check(game.jet.has_node("HornetBody") and not game.cinema.history.is_empty(),
		"Returning to the same selection preserves the replay")
	key(KEY_TAB)
	click.position = room._slot(0).get_center()
	game._unhandled_input(click)
	key(KEY_ESCAPE)
	check(game.jet.has_node(falcon) and game.jet.transform == pose, "Switch back without respawning")
	check(game.effects.livery == 2 and game.cinema.history.is_empty(), "Keep paint but not stale replay")
	quit(1 if failed else 0)


func leading_edges(body: MeshInstance3D) -> Array[Rect2i]:
	var edges: Array[Rect2i] = []
	if DisplayServer.get_name() == "headless":
		return edges
	# Front silhouette at 100 px/m. Clip behind the slats so the rear
	# wing skin can't hide a lifted edge. Use the actual hangar shader.
	var probe := SubViewport.new()
	probe.own_world_3d = true
	probe.transparent_bg = true
	probe.size = Vector2i(1000, 100)
	probe.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(probe)
	var skin := MeshInstance3D.new()
	skin.mesh = body.mesh
	skin.material_override = body.get_active_material(0)
	probe.add_child(skin)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 1.0
	camera.position = Vector3(0, .7, -1)
	camera.rotation.y = PI
	camera.far = 3.0
	probe.add_child(camera)
	await RenderingServer.frame_post_draw
	var frame := probe.get_texture().get_image()
	for x in [90, 840]:
		var bounds := frame.get_region(Rect2i(x, 0, 70, 100)).get_used_rect()
		check(bounds.has_area(), "Leading edge visible between 3.4 and 4.1 m from center")
		edges.append(bounds)
	probe.free()
	return edges


func check_exhausts() -> void:
	# Look down through both openings at the sunlit bay, without glow masking gaps.
	game.set_process(false)
	game.effects.plume.hide()
	var camera: Camera3D = game.camera
	var pose := camera.global_transform
	var lens := camera.fov
	camera.fov = 20
	camera.global_position = game.jet.to_global(Vector3(0, 1.85, 12))
	camera.look_at(game.jet.to_global(Vector3(0, .55, 8)))
	await shot("hornet-exhausts")
	var frame := screen.get_texture().get_image()
	for side in [-1, 1]:
		var center := camera.unproject_position(game.jet.to_global(Vector3(.47 * side, .56, 8.18)))
		var color := frame.get_pixelv(Vector2i(center))
		check(color.v < .25, "Exhaust interior occludes the bright bay on side %d" % side)
	camera.global_transform = pose
	camera.fov = lens
	game.effects.plume.show()
	game.set_process(true)
