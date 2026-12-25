extends "res://tests/cockpit_systems.gd"

const Field := preload("res://flight/gunnery/range.gd")
const Faces := preload("res://flight/cockpit/falcon_faces.gd")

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
	for part in ["Panel", "Consoles", "Seat", "Canopy", "Radar", "Map", "Altitude", "Attitude", "Standby",
			"Compass", "Data", "CombinerHUD", "Threats", "FuelFlow", "Alpha", "Climb", "Dispenser", "Total", "Faults"]:
		check(dash.get_node(part).is_visible_in_tree(), "Mounted " + part)
	var camera = game.camera
	for part in ["CombinerHUD", "Radar", "Map", "Altitude", "Data"]:
		check(camera.is_position_in_frustum(dash.get_node(part).global_position), "Framing: " + part)
	for part in ["Radar", "Map"]:
		check(dash.get_node(part).material_override.get_shader_parameter("atlas") == dash.displays.get_texture(),
			part + " shows a live display")
	check_attitude(dash)
	check_gauges(dash)
	await check_displays(dash)
	check_faults(dash)
	await shot("forward")
	if DisplayServer.get_name() != "headless":
		game.plane.roll = PI/6
		game.plane.pitch = 0.0
		lean_in()
		await shot("bank")
		# Positive bank projects the level horizon down to the right.
		var image: Image = screen.get_texture().get_image()
		for ball in ["Attitude", "Standby"]:
			var part: Node3D = dash.get_node(ball)
			var reach: float = part.mesh.size.x * .3
			var side := func(x: float) -> Color:
				return image.get_pixelv(camera.unproject_position(part.global_transform * Vector3(x, reach * .25, 0)))
			var left: Color = side.call(-reach)
			var right: Color = side.call(reach)
			check(left.r - left.b > right.r - right.b + .1, "%s shows earth left and sky right: %s %s" % [ball, left, right])
		image = dash.faces.get_viewport().get_texture().get_image()
		var level: Vector2 = Faces.FRAME.get_center() + Faces.through(Vector3.FORWARD, dash.picture.eye)
		check(brightest(image, level + Vector2(80, 0).rotated(PI / 6)) > .5 and brightest(image, level + Vector2(80, 0).rotated(-PI / 6)) < .3,
			"HUD horizon slopes down to the right")
		game.plane.roll = 0.0
		lean_in()
	key(KEY_Z)
	var bore: Vector2 = camera.unproject_position(camera.global_position - pit.global_basis.z * 1000)
	check(bore.y >= screen.size.y * .3 and bore.y <= screen.size.y * .37,
		"The sightline leaves room for the panel below it")
	var short_radius := 0.0
	for mode in ["short", "long", "maverick"]:
		key(KEY_Z)
		game._process(0)
		var lock = game.cannon.sight.targets
		check(lock.ring_center.distance_to(bore) < 3, mode + " ring follows the forward sightline")
		check(lock.ring_center.y - lock.radius > 0, mode + " ring stays on screen")
		if mode == "short":
			short_radius = lock.radius
		elif mode == "long":
			check(lock.radius > short_radius, "Long ring stays larger than short")
		check_ring_edge(camera, game.cannon.missile, lock, mode)
		await shot(mode)
		var inside: float = lock.radius
		key(KEY_I)
		game._process(0)
		check(is_equal_approx(inside, lock.radius), "%s ring is as large as outside: %s, %s" % [mode, inside, lock.radius])
		key(KEY_I)
		game._process(0)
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
	check(pit.switches.active and not pit.switches.visible and pit.reading, "Shift+I frees the mouse for the panel's own controls")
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
	game.start(game.RANGE, game.FLYING)
	key(KEY_I)
	key(KEY_Z)
	key(KEY_Z)
	game.move_camera(0)
	check_missile_view(game.panel.dashboard)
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

# Both horizons turn with the jet; the standby one even without power.
func check_attitude(dash: Node3D) -> void:
	for pose in [Vector2(0, 0), Vector2(.3, 0), Vector2(-.2, PI / 3), Vector2(.1, -2.6)]:
		game.plane.pitch = pose.x
		game.plane.roll = pose.y
		game.move_camera(0)
		var up: Vector3 = game.plane.attitude().inverse() * Vector3.UP
		for ball in ["Attitude", "Standby"]:
			var shown: Basis = dash.get_node(ball).material_override.get_shader_parameter("attitude")
			var drawn := shown.inverse() * Vector3.UP
			check(drawn.is_equal_approx(up) or (shown * Vector3.UP).is_equal_approx(up),
				"%s follows %s: %s %s" % [ball, pose, drawn, up])
	game.plane.pitch = 0.0
	game.plane.roll = 0.0
	game.move_camera(0)


# Or back, when already close.
func lean_in() -> void:
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)


func check_displays(dash: Node3D) -> void:
	var pit = game.panel
	var screens: Array = dash.displays.screens
	var Page = screens[0].get_script()
	check(screens[0].page == Page.FCR and screens[1].page == Page.HSD, "Radar left, map right")
	for i in Page.TITLES.size():
		screens[0].refresh()
		await process_frame
		check(screens[0]._video.visible == (screens[0].page == Page.TGP)
			and screens[0]._chart.visible == (screens[0].page == Page.HSD), "Layers of " + Page.TITLES[screens[0].page])
		game.move_camera(0)
		check((dash.displays.pod.mode != 0) == (screens[0].page == Page.TGP), "The camera works only while shown")
		key(KEY_MINUS)
	check(screens[0].page == Page.FCR and screens[1].page == Page.HSD, "- goes round the left pages only")
	key(KEY_EQUAL)
	check(screens[1].page == Page.SMS, "= turns the right page")
	shift(KEY_EQUAL)
	shift(KEY_MINUS)
	check(screens[1].page == Page.HSD and screens[0].page == Page.TGP, "Shift goes back")
	key(KEY_MINUS)

	key(KEY_Z)
	game.cannon.present(game, true)
	check(game.cannon.sight.visible, "Sight before reading the panel")
	lean_in()
	game.cannon.present(game, true)
	check(pit.closeness == 1 and game.camera.fov < 40 and not game.cannon.sight.visible, "J leans in and clears the sight")
	for part in ["Radar", "Map", "Standby", "Attitude"]:
		check(game.camera.is_position_in_frustum(dash.get_node(part).global_position), "Leaning in still frames " + part)
	lean_in()
	game.cannon.present(game, true)
	check(pit.closeness == 0 and game.cannon.sight.visible, "J leans back")

	while game.cannon.armed:
		key(KEY_Z)

	pit.panel.powered = false
	dash.displays.refresh(false, 0, game.bay.height_at)
	check(screens[0].awake < 0 and not screens[0].shown(), "Dark without power")
	pit.panel.powered = true
	dash.displays.refresh(true, .1, game.bay.height_at)
	check(screens[0].awake >= 0 and not screens[0].shown(), "Self-test at power up")
	dash.displays.refresh(true, 3, game.bay.height_at)
	check(screens[0].shown(), "Ready after the self-test")


# The right display rides a missile, then returns to its page.
func check_missile_view(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	var Page = screens[0].get_script()
	var targets: Array = game.cannon.training.targets.filter(func(item: Field.Target) -> bool:
		return item.kind in game.cannon.missile.kinds)
	game.cannon.missiles.launch(targets[0], game.cannon.rounds.elapsed,
		game.jet.transform, game.cannon.missile)
	var shots: Array = game.cannon.missiles.shots
	if shots.is_empty():
		check(false, "A missile leaves the rail")
	else:
		game.cannon.advance(.05, game.jet.transform, Vector3.ZERO)
		game.move_camera(0)
		check(screens[1].page == Page.TGP and dash.displays.pod.mode == dash.displays.pod.MISSILE, "Missile view")
		var map: Node3D = dash.get_node(dash.monitors[1])
		var right: Vector2 = game.camera.unproject_position(map.global_transform * Vector3(Page.Look.KEYS / 512 * dash.edge, -.6 * dash.edge, 0))
		check(game.panel.touch(game.camera, right) and screens[1].page == Page.FCR, "The button beside TGP opens its page during the flight")
		game.move_camera(0)
		check(screens[1].page == Page.FCR, "And the missile view stays away")
		screens[1].page = Page.HSD
		dash.displays._refused.clear()
		game.move_camera(0)
		check(screens[1].page == Page.TGP, "Missile view again")
		key(KEY_EQUAL)
		game.move_camera(0)
		check(screens[1].page == Page.HSD, "= dismisses the missile view")
		game.cannon.missiles.launch(targets[1], game.cannon.rounds.elapsed, game.jet.transform, game.cannon.missile)
		game.move_camera(0)
		check(shots.size() == 2 and screens[1].page == Page.TGP, "The next missile shows its own view")
		key(KEY_EQUAL)
		shots.pop_back().model.queue_free()
		game.move_camera(0)
		check(screens[1].page == Page.HSD, "The first one stays dismissed when the second is gone")
		for i in 400:
			game.cannon.advance(.1, game.jet.transform, Vector3.ZERO)
		game.move_camera(0)
		check(screens[1].page == Page.HSD, "Map after the hit")


func check_faults(dash: Node3D) -> void:
	var lamp: StandardMaterial3D = dash.lamps["ENG FIRE"][0]
	game.move_camera(0)
	var dark := lamp.emission_energy_multiplier
	var systems = dash.picture.systems
	systems.faults["ENG FIRE"] = game.cannon.rounds.elapsed
	dash.picture.now = 0.0
	dash._lights(true, 1)
	check(lamp.emission_energy_multiplier > dark * 5, "ENG FIRE lights up")
	systems.faults.clear()
	game.move_camera(0)
	check(lamp.emission_energy_multiplier == dark, "ENG FIRE goes out")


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
		"Consoles": ["Console", "Cockpit enamel", "Guards"],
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
		check(pending.is_empty(), station + ": missing finishes " + str(pending))

# --- Round gauges and tapes ----------------------------------------------------------------

func check_gauges(dash: Node3D) -> void:
	for scale: Array in [dash.KNOTS, dash.RPM, dash.FTIT, dash.FUEL]:
		for mark: Array in scale:
			check(absf(Faces.read(scale, mark[0]) - mark[1]) < .001, "A needle stands on its mark: %s" % [mark])
	var panel = dash.faces.panel
	var turn := func(needle: String) -> float:
		return (dash._rest[needle].basis.inverse() * dash.moving[needle].transform.basis).get_rotation_quaternion().get_angle()
	var knots: float = panel.speed_kt
	var feet: float = panel.altitude_ft
	for reading in [[80.0, 20.0], [150.0, 91.0], [300.0, 193.0]]:
		panel.speed_kt = reading[0]
		dash._dials(true)
		var angle: float = rad_to_deg(turn.call("KNOTS"))
		check(absf(angle - minf(reading[1], 360 - reading[1])) < .5, "Airspeed needle at %d knots: %.1f" % [reading[0], angle])
	panel.altitude_ft = 12250.0
	dash._dials(true)
	check(absf(rad_to_deg(turn.call("ALTITUDE")) - 90) < .5, "One turn of the altimeter is a thousand feet")
	panel.speed_kt = knots
	panel.altitude_ft = feet
	dash._dials(true)


# The brightest green near a point, as a line may fall between pixels.
func brightest(image: Image, at: Vector2) -> float:
	var best := 0.0
	for x in range(-2, 3):
		for y in range(-2, 3):
			best = maxf(best, image.get_pixelv(Vector2i(at) + Vector2i(x, y)).g)
	return best
