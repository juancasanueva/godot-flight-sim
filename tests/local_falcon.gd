extends "res://tests/lighting.gd"

func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var local := ResourceLoader.exists("res://models/local/falcon.glb")
	if OS.get_environment("BAY_REQUIRE_FALCON") == "1":
		check(local, "Downloaded Falcon must be installed")
	var body := "FalconBody" if local else "jet"
	check(game.jet.has_node(body), "Flight uses the selected aircraft")
	if local:
		var plume: MeshInstance3D = game.effects.plume
		var start := plume.position + Vector3.FORWARD * plume.get_aabb().size.z * 0.5
		# Center of the imported model's last circular mesh ring.
		var rim := Vector3(0, -0.1125, 6.42)
		check(start.distance_to(rim) < 0.025 and start.z <= rim.z, "Glow meets the Falcon exhaust")
		var haze := plume.get_child(0) as MeshInstance3D
		var cone := haze.mesh as CylinderMesh
		var base := plume.position + haze.transform * (Vector3.DOWN * cone.height * 0.5)
		check(base.is_equal_approx(start) and cone.bottom_radius <= 0.41, "Shimmer fits the same opening")
	key(KEY_TAB)
	var display: Node3D = game.hangar.effects.get_parent()
	check(display.has_node(body) and display != game.jet, "Hangar has its own matching aircraft")
	var label := "Fighting Falcon" if local else "Pacific Haze"
	check(game.effects.livery_name(0) == label, "Aircraft paint label")
	if local and display.has_node(body):
		var finish = game.hangar.effects.trim.finish
		for texture in ["livery", "wear", "rivets"]:
			var map := finish.get_shader_parameter(texture) as Texture2D
			check(map != null and map.get_size() == Vector2(4096, 4096), "4K map: " + texture)
		check(not display.get_node("FalconClosed").visible, "Closed covers hidden on the ground")
		var gear = game.hangar.effects.trim.gear
		check(gear.get_child_count() == 3, "All three assemblies imported")
		for leg in gear.get_children():
			check(absf(leg.position.y + leg.axle - leg.radius + 2.0) < 0.02, "Wheel rests on floor")
	await shot("falcon-studio")
	key(KEY_2)
	game.hangar.advance(1.0)
	await shot("falcon-seat")
	key(KEY_3)
	game.hangar.advance(1.0)
	await shot("falcon-wheels")
	key(KEY_ESCAPE)
	key(KEY_1)
	key(KEY_SPACE)
	key(KEY_H)
	await shot("falcon-flight")
	if local and game.jet.has_node(body):
		check(game.jet.get_node("FalconClosed").visible and not game.effects.trim.gear.visible,
			"Closed covers replace the gear in flight")
		game.effects.set_livery(1)
		check(game.effects.trim.finish.get_shader_parameter("scheme") == 1, "Alternate paint")
		await shot("falcon-paint")
		check_trails()
	quit(1 if failed else 0)


func check_trails() -> void:
	var plane = game.plane
	plane.speed = 250
	plane.pitch = 1.0
	var wake = game.effects.vapor
	wake.clear()
	for bank in [0.0, 1.2, -1.2]:
		plane.roll = bank
		for tick in 2:
			plane.position += plane.attitude() * Vector3.FORWARD * 4
			game.effects.update(plane, true, game.camera, 1.0/60, false)
		var flex := 0.039 * smoothstep(0.0, 1.36, absf(bank))
		for i in 2:
			var vertices: PackedVector3Array = wake.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
			var center := (vertices[0] + vertices[1]) * 0.5
			var local_tip: Vector3 = plane.attitude().inverse() * (center - plane.position)
			var expected := Vector3(-4.60 if i == 0 else 4.60, 0.006 + flex * (4.60 - 1.54), 3.13)
			check(local_tip.distance_to(expected) < 0.015, "Trail %d meets the wing at bank %.1f" % [i, bank])
