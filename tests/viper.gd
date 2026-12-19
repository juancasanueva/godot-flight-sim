extends "res://tests/cockpit_systems.gd"

const Field := preload("res://flight/gunnery/range.gd")

func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_6)
	key(KEY_ENTER)
	key(KEY_I)
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash.has_node("CombinerHUD"):
		push_error("Falcon needs its Blender cockpit with live HUD")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	check_finishes(dash)
	for part in ["Panel", "Consoles", "Seat", "Radar", "Map", "Airspeed", "Altitude",
			"Attitude", "Compass", "Data", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree(), "Mounted " + part)
	var camera = game.camera
	for part in ["CombinerHUD", "Radar", "Map", "Airspeed", "Altitude"]:
		check(camera.is_position_in_frustum(dash.get_node(part).global_position), "Framing: " + part)
	check(dash.get_node("Radar").material_override.albedo_texture == pit.atlas.get_texture(),
		"Radar uses live flight avionics")
	await shot("forward")
	if DisplayServer.get_name() != "headless":
		game.plane.roll = PI/6
		game.plane.pitch = 0.0
		game.move_camera(0)
		await shot("bank")
		# Positive bank projects the level horizon down to the right.
		var image: Image = dash.faces.get_viewport().get_texture().get_image()
		var left := image.get_pixel(624 - 45, 336 + 10)
		var right := image.get_pixel(624 + 45, 336 + 10)
		check(left.r > left.b and right.b > right.r, "ADI shows earth left and sky right")
		check(image.get_pixel(256 + 69, 256 + 40).g > .5, "HUD horizon slopes down to the right")
		game.plane.roll = 0.0
		game.move_camera(0)
	key(KEY_Z)
	var bore: Vector2 = camera.unproject_position(camera.global_position - pit.global_basis.z * 1000)
	check(bore.y >= screen.size.y * .45 and bore.y <= screen.size.y * .5,
		"Level F-16 sightline just above screen center")
	var glass: MeshInstance3D = dash.get_node("CombinerHUD")
	var clearance := hud_clearance(camera, glass, bore)
	var short_radius := 0.0
	for mode in ["short", "long", "maverick"]:
		key(KEY_Z)
		game._process(0)
		var lock = game.cannon.sight.targets
		check(lock.ring_center.distance_to(bore) < 3, mode + " ring follows the forward sightline")
		check(lock.radius > 0 and lock.radius + 4 < clearance, mode + " ring fits inside the HUD")
		if mode == "short":
			short_radius = lock.radius
		elif mode == "long":
			check(lock.radius > short_radius, "Long ring stays larger than short")
		check_ring_edge(camera, game.cannon.missile, lock, mode)
		await shot(mode)
	key(KEY_Z)
	game.dragging = true
	for view in [["center",0,.45], ["left",1.20,.83], ["right",-1.2,.83], ["down",0,1.10]]:
		game.orbit = Vector2(view[1],view[2])
		game.move_camera(0)
		await shot(view[0])
	game.dragging = false
	game.orbit = Vector2.ZERO
	shift(KEY_I)
	game.move_camera(0)
	check(pit.switches.is_visible_in_tree(), "Shift+I exposes interactive rail")
	await shot("controls")
	key(KEY_ESCAPE)
	for i in 3:
		key(KEY_U)
	game.move_camera(0)
	check(not pit.switches.visible and pit.panel.night, "Unobstructed night panel")
	await shot("night")
	var depression: float = pit.view_depression("Falcon")
	var panel_mesh: Mesh = dash.get_node("Panel").mesh
	pit.select_aircraft("Barak")
	check(pit.dashboard.has_node("Panel") and pit.dashboard.get_node("Panel").mesh == panel_mesh
		and not pit.switches.visible and not pit.lights.visible, "Barak shares the Falcon cockpit")
	check(depression > 0 and pit.view_depression("Barak") == depression, "Same F-16 pilot framing")
	pit.select_aircraft("Falcon")
	check(pit.dashboard.has_node("CombinerHUD") and not pit.switches.visible, "Remount Falcon")
	await check_gun_view("Falcon")
	if ResourceLoader.exists("res://models/local/barak.glb"):
		game._switch_aircraft("Barak")
		await check_gun_view("Barak")
	print("F-16C cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func check_gun_view(model: String) -> void:
	var cannon = game.cannon
	var fx = cannon.flash
	game.move_camera(0)
	key(KEY_Z)
	cannon.trigger(true)
	cannon.advance(.01, game.jet.transform, Vector3.ZERO)
	cannon.trigger(false)
	cannon.present(game, true)
	var burst: Vector3 = game.jet.to_local(fx.lamp.global_position)
	var spill: float = fx.lamp.light_energy
	check(fx.lamp.light_energy > 0 and burst.x < 0 and burst.y < 0
		and game.camera.is_position_behind(fx.cloud.global_position), model + " muzzle behind pilot on left")
	var streak: Vector3 = game.jet.to_local(fx.ribbon.get_aabb().get_center())
	check(streak.x < 0 and streak.y < 0 and streak.z < 0, model + " tracers pass below the left window")
	await shot(model + "-gun")
	key(KEY_I)
	cannon.present(game, false)
	var source: Vector3 = game.jet.to_local(fx.lamp.global_position)
	check(fx.lamp.light_energy > spill, model + " cockpit receives only indirect gun light")
	check(source.distance_to(cannon.rounds.muzzle + Vector3.FORWARD * .65) < .01,
		model + " exterior flash stays at the aircraft gun")
	key(KEY_I)

func hud_clearance(camera: Camera3D, glass: MeshInstance3D, bore: Vector2) -> float:
	var corners: Array[Vector2] = []
	for corner in [Vector2(-1,-1), Vector2(-1,1), Vector2(1,1), Vector2(1,-1)]:
		var p: Vector2 = corner * glass.mesh.size * .5
		corners.append(camera.unproject_position(glass.to_global(Vector3(p.x, p.y, 0))))
	var clearance := INF
	for i in 4:
		var edge := corners[(i + 1) % 4] - corners[i]
		clearance = minf(clearance, absf(edge.normalized().cross(bore - corners[i])))
	return clearance

func check_ring_edge(camera: Camera3D, missile, ring, mode: String) -> void:
	var field := Field.new()
	screen.add_child(field)
	var target := Field.Target.new()
	field.add_child(target)
	field.targets.append(target)
	target.mesh = BoxMesh.new()
	target.add_child(target.fire)
	target.add_child(target.glow)
	target.kind = Field.TANK if mode == "maverick" else Field.DRONE
	var lock := preload("res://flight/gunnery/target_lock.gd").new()
	for gap in [-2, 2]:
		var point: Vector2 = ring.ring_center + Vector2.RIGHT * (ring.radius + gap)
		target.global_position = camera.project_position(point, 1000)
		lock.update(field, camera, camera.global_position, 0, Vector2(screen.size), 1,
			missile, false, game.panel.view_depression("Falcon"))
		check(lock.locked == 0 and lock.acquired == (gap < 0) and lock.shoot == (gap < 0),
			mode + " acquisition and SHOOT agree with the drawn ring")
	field.free()

func check_finishes(dash: Node3D) -> void:
	var finishes := {"Panel": ["Powder coat", "Cast magnesium", "Glare shield"],
		"Consoles": ["Console", "Anodized sill", "Molded resin"],
		"Seat": ["Sage cushion", "Harness webbing", "Seat castings"]}
	for station in finishes:
		var part: MeshInstance3D = dash.get_node(station)
		var pending: Array = finishes[station]
		for i in part.mesh.get_surface_count():
			var source := part.mesh.surface_get_material(i) as StandardMaterial3D
			if not source.resource_name in pending:
				continue
			pending.erase(source.resource_name)
			var label: String = station + ": " + source.resource_name
			check(part.mesh.surface_get_format(i) & Mesh.ARRAY_FORMAT_TEX_UV != 0, label + " UVs")
			check(source.albedo_texture != null, label + " texture")
			var active := part.get_active_material(i)
			if active is ShaderMaterial:
				check(active.get_shader_parameter("finish_map") == source.albedo_texture, label + " live map")
		check(pending.is_empty(), station + ": missing finishes " + str(pending))
