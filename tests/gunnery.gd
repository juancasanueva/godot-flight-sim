extends "res://tests/chart.gd"

func trigger(pressed: bool, at := Vector2.ZERO, twice := false) -> void:
	var mouse := InputEventMouseButton.new()
	mouse.button_index = MOUSE_BUTTON_LEFT
	mouse.pressed = pressed
	mouse.position = at
	mouse.double_click = twice
	screen.push_input(mouse, true)

func ticks(n: int) -> void:
	for i in n:
		game._physics_process(1.0/60)
	game._process(1.0/60)

func space(pressed: bool, repeat := false) -> void:
	var event := InputEventKey.new()
	event.keycode = KEY_SPACE
	event.pressed = pressed
	event.echo = repeat
	screen.push_input(event, true)

func gun_controls() -> void:
	var gun = game.cannon.rounds
	var sight = game.cannon.sight
	space(true)
	space(false)
	ticks(1)
	check(game.state == game.FLYING and not sight.visible, "Space launches with guns safe and no sight")
	space(true)
	trigger(true)
	ticks(3)
	check(game.state == game.FLYING and gun.count == 0, "Safe triggers neither fire nor pause")
	key(KEY_Z)
	var echo := InputEventKey.new()
	echo.keycode = KEY_Z
	echo.pressed = true
	echo.echo = true
	screen.push_input(echo, true)
	space(true,true)
	ticks(3)
	check(sight.visible and gun.count == 0, "Arming requires a fresh trigger press")
	space(false)
	trigger(false)
	space(true)
	ticks(8)
	var shots: int = gun.count
	check(shots > 1, "Holding Space fires a burst")
	trigger(true)
	space(false)
	ticks(6)
	check(gun.count > shots, "Releasing Space leaves the mouse trigger active")
	trigger(false)
	shots = gun.count
	space(true)
	for i in 4:
		key(KEY_Z)
	ticks(4)
	check(not sight.visible and gun.count == shots, "Disarm cancels held and queued shots")
	key(KEY_Z)
	ticks(4)
	check(sight.visible and gun.count == shots, "Rearming does not resume a burst")
	space(false)
	space(true)
	space(false)
	ticks(1)
	check(gun.count > shots, "A short Space tap fires")
	shots = gun.count
	ticks(5)
	check(gun.count == shots, "Space release stops the burst")
	space(true)
	key(KEY_ENTER)
	check(game.state == game.PAUSED, "Enter pauses while armed")
	key(KEY_ESCAPE)
	ticks(3)
	check(game.state == game.FLYING and sight.visible and gun.count == shots, "Resume keeps arm state but releases trigger")
	space(false)
	var button := InputEventJoypadButton.new()
	button.device = 15
	button.button_index = JOY_BUTTON_A
	button.pressed = true
	game._unhandled_input(button)
	check(game.state == game.PAUSED, "Gamepad A still pauses instead of firing")
	button.pressed = false
	game._unhandled_input(button)
	space(true)
	space(false)
	ticks(3)
	check(game.state == game.FLYING and gun.count == shots, "Space resumes without firing")
	for overlay in [KEY_F1, KEY_P, KEY_F2, KEY_L]:
		space(true)
		key(overlay)
		space(false)
		if overlay == KEY_F2:
			key(KEY_TAB)
			space(true)
			check(game.settings.listening, "Space still selects a keybinding")
			key(KEY_ESCAPE)
		else:
			key(KEY_Z)
		if overlay == KEY_L:
			space(true)
			space(false)
		else:
			key(KEY_ESCAPE)
		ticks(3)
		check(gun.count == shots and sight.visible, "Overlay consumes gun controls and clears held fire")
	key(KEY_R)
	ticks(1)
	check(not sight.visible and gun.count == 0, "Restart returns to safe")

func targeting() -> void:
	var sight = game.cannon.sight
	var display = sight.targets
	game._process(0)
	var count: int = game.cannon.training.total()
	check(display.locked == 0 and display.contacts.size() == count, "Acquire nearest board with all targets in view")
	for contact in display.contacts:
		check(contact.box.size.x == contact.box.size.y, "HUD lock frame is square for every target")
		var item = game.cannon.training.targets[contact.id]
		var point: Vector3 = Vector3(0, 2, 0) if contact.kind == game.cannon.training.SHIP else item.get_aabb().get_center()
		check(contact.box.get_center().is_equal_approx(game.camera.unproject_position(item.global_transform * point)),
			"Lock sits on ship hulls and preserves all other mesh centers")
	var board = display.contacts.front()
	check(absf(board.distance - 997) < 2 and board.bearing == 0 and board.heading == -1,
		"Stationary target shows aircraft range and north bearing, not a heading")
	var target = game.cannon.training.targets[0]
	var center: Vector3 = target.global_transform * target.get_aabb().get_center()
	var camera_start: Vector3 = game.camera.global_position
	game.camera.global_position = camera_start.lerp(center, .9)
	sight.update_sight(game, game.cannon)
	check(display.locked == 0 and display.contacts.front().box.size == board.box.size
		and display.contacts.front().box.get_center().is_equal_approx(game.camera.unproject_position(center)),
		"Lock square stays centered and the same size ten times closer")
	game.camera.global_position = camera_start
	sight.update_sight(game, game.cannon)
	var light: int = game.sun_preset
	key(KEY_T)
	game._process(0)
	check(display.locked == 1 and game.sun_preset == light, "T selects the next target, not lighting")
	var ship = display.contacts[1]
	check(ship.heading > 90 and ship.heading < 120, "Moving vessel shows heading")
	key(KEY_U)
	game._process(0)
	check(game.sun_preset != light and display.locked == 1, "U changes lighting and retains manual lock")
	for i in count - 1:
		key(KEY_T)
		game._process(0)
		check(display.locked == display.contacts[(i+2)%count].id, "T advances exactly one target")
	check(display.locked == 0, "Cycle wraps to the nearest")
	key(KEY_T)
	game._process(0)
	var pose: Transform3D = game.camera.global_transform
	game.camera.rotate_y(PI)
	sight.update_sight(game, game.cannon)
	check(display.locked == -1 and display.contacts.is_empty(), "Contacts behind the camera are excluded")
	game.camera.global_transform = pose
	game._process(0)
	check(display.locked == 0, "Reacquire nearest after losing sight")
	key(KEY_T)
	game._process(0)
	for i in 4:
		key(KEY_Z)
	check(display.locked == -1 and not sight.visible, "Disarm clears target data")
	light = game.sun_preset
	key(KEY_U)
	check(game.sun_preset != light, "U changes lighting with guns safe")
	key(KEY_P)
	light = game.sun_preset
	key(KEY_T)
	check(game.sun_preset == light, "T does not change photo lighting")
	key(KEY_U)
	check(game.sun_preset != light, "U controls photo lighting")
	key(KEY_P)
	key(KEY_Z)
	game._process(0)
	check(display.locked == 0, "Re-arm reacquires the closest target")

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_process(false)
	game.set_physics_process(false)
	gun_controls()
	key(KEY_M)
	if game.chart.starts.size() != 15 or game.get("cannon") == null:
		push_error("Missing SF Bay cannon range and gun")
		quit(1)
		return
	var gun = game.cannon.rounds
	var range_set = game.cannon.training
	click(game.chart.pin(14))
	await shot("gun-map")
	click(game.chart.LAUNCH.get_center())
	ticks(1)
	check(game.route == 14 and gun.count == 0, "Launch without accidental fire")
	var entry: Vector3 = game.chart.starts[game.RANGE]
	check(entry == Vector3(13000, 30, 16600) and game.plane.position.distance_to(entry) < 4,
		"Map pin and departure agree on the SF Bay range")
	for target in range_set.targets:
		for second in 106:
			var p: Vector3 = target.pose(second).origin
			check(game.bay.height_at(p.x, p.z) <= 0, "Target course stays over water")
	var safe_light: int = game.sun_preset
	key(KEY_T)
	game._process(0)
	check(not game.cannon.sight.visible and game.sun_preset == safe_light,
		"Safe T neither selects a target nor changes lighting")
	key(KEY_Z)
	targeting()
	var start: Vector3 = game.jet.position
	trigger(true)
	ticks(1)
	var speed: Vector3 = (game.jet.position-start)*60
	var first = gun.at_index(0)
	check(absf((first.velocity-speed).length()-870)<1, "Inherit actual flight velocity")
	ticks(15)
	check(gun.count > 4 and game.cannon.sight.visible, "Left button fires in chase")
	await shot("gun-burst")
	key(KEY_I)
	ticks(12)
	check(game.panel.visible and game.cannon.sight.visible, "Cockpit aim and counter")
	await shot("gun-cockpit")
	key(KEY_I)
	trigger(false)
	var ammo: int = gun.ammo
	ticks(64)
	check(ammo == gun.ammo and range_set.score(gun.elapsed) == 1, "Release stops firing; rounds destroy the board")
	check(game.cannon.sight.targets.locked == 1 and game.cannon.sight.targets.contacts.size() == range_set.total() - 1,
		"Destroyed target drops out and the nearest survivor locks")
	check(game.cannon.impacts.visible, "Explosion and impacts")
	check(first.hit.surface == "metal" and first.hit.target_id == 0 and gun.hits[2].surface == "explosion",
		"Impacts progress from metal to destruction")
	await shot("gun-kill")
	key(KEY_L)
	key(KEY_G)
	check(game.cinema.rate == .25, "Slow round camera")
	game.cinema.seek(.32)
	game._process(0)
	check(game.camera.position.distance_to(game.jet.position) > 90 and not range_set.targets[0].fire.visible,
		"Follow a projectile before destruction")
	await shot("gun-flightcam")
	key(KEY_G)
	check(game.cannon.lens.subject.hit.surface == "explosion", "Prioritize target destruction")
	game.cinema.seek(1.44)
	game._process(0)
	check(game.camera.position.distance_to(range_set.targets[0].station) < 110 and range_set.targets[0].fire.visible,
		"Cut to the hit, relight the wreck")
	await shot("gun-hitcam")
	game.cinema.seek(.03)
	game._process(0)
	check(not range_set.targets[0].fire.visible and not game.cannon.impacts.visible, "Seeking back clears damage")
	trigger(true)
	key(KEY_L)
	ticks(3)
	check(gun.ammo == ammo and range_set.targets[0].fire.visible and range_set.score(gun.elapsed) == 1, "Replay never changes live damage or ammo")
	for action in [KEY_P, KEY_ENTER, KEY_F1, KEY_M]:
		trigger(true)
		key(action)
		ticks(5)
		key(action)
		ticks(2)
		check(gun.ammo == ammo, "Suspension releases the trigger")
	key(KEY_R)
	check(gun.count == 0 and range_set.score(0) == 0 and gun.ammo > ammo, "Restart resets ammunition and targets")
	key(KEY_1)
	check(not range_set.visible, "Range hidden on ordinary routes")
	game.plane.position = entry + Vector3.UP * 85
	game.plane.pitch = -.25
	key(KEY_Z)
	trigger(true)
	ticks(32)
	trigger(false)
	check(not gun.hits.is_empty() and gun.hits[0].surface == "water", "Fire over open water on a regular route")
	ticks(22)
	await shot("gun-water")
	key(KEY_L)
	key(KEY_G)
	key(KEY_G)
	game.cinema.seek(.83)
	game._process(0)
	check(game.cannon.impacts.visible and game.cannon.lens.mode == game.cannon.lens.IMPACT, "Replay the splash")
	await shot("gun-spray")
	key(KEY_G)
	check(game.cinema.rate == 1 and game.cannon.lens.mode == 0, "Return to the normal replay director")
	key(KEY_L)
	if ResourceLoader.exists("res://models/local/flagon.glb"):
		game._switch_aircraft("Flagon")
		var pods = game.jet.get_node("FlagonGunPods")
		pods.hide()
		key(KEY_Z)
		trigger(true)
		ticks(3)
		check(gun.count == 0, "No gunfire from removed pods")
		pods.show()
		ticks(5)
		check(gun.count > 0, "Fire the fitted gun pods")
		trigger(false)
	if ResourceLoader.exists("res://models/local/warthog.glb"):
		game._switch_aircraft("Warthog")
		check(game.cannon.flash.rotor.visible and gun.count == 0, "Fit the rotary gun after changing aircraft")
		game.weather.set_hour(23)
		game.sync_lights()
		game.profile_view = true
		key(KEY_Z)
		trigger(true)
		ticks(15)
		await shot("gun-warthog")
		trigger(false)
		_rollover()
	_prior_routes()
	_deflection()
	_armed_mirage()
	game.cannon.release()
	await create_timer(.14).timeout
	print("Gun integration: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func _rollover() -> void:
	key(KEY_M)
	var point: Vector2 = game.chart.row(14).get_center()
	trigger(true,point,true)
	trigger(false,point)
	ticks(1)
	var gun = game.cannon.rounds
	var fx = game.cannon.flash
	var board = game.cannon.training.targets[0]
	check(game.route == 14 and gun.count == 0, "Double click launches without firing")
	var stopped: Basis = fx.rotor.basis
	key(KEY_Z)
	trigger(true)
	ticks(16)
	check(fx.rotor.visible and fx.rotor.basis != stopped and fx.lamp.light_energy > 1, "Night rotary burst")
	key(KEY_I)
	ticks(4)
	check(fx.sound.stream == fx.interior and fx.ribbon.get_surface_count()==1, "Cockpit burst")
	trigger(false)
	ticks(85)
	check(gun.count == 11 and game.cannon.sight.ammo == 10989, "Display remaining rounds")
	key(KEY_H)
	ticks(1)
	check(not game.cannon.sight.visible, "Hide the sight with the HUD")
	key(KEY_H)
	# Exercise the last 1,089 rounds without flying beyond the range.
	gun.ammo = 1089
	trigger(true)
	ticks(2130)
	trigger(false)
	check(gun.ammo == 0 and gun.count == 1100 and gun.first > 0, "Empty a belt longer than the pool")
	check(game.cannon.sight.visible and game.cannon.sight.ammo == 0, "Armed sight stays on at zero")
	key(KEY_L)
	key(KEY_G)
	game._process(0)
	check(board.fire.visible and absf(game.cinema.gun_time-(gun.elapsed-game.cinema.duration()))<.05,
		"Persistent fire at oldest retained sample")
	game.cinema.seek(game.cinema.duration()-.85)
	game._process(0)
	check(absf(game.cinema.gun_time-(gun.elapsed-.85))<.001 and fx.ribbon.get_surface_count()==1,
		"Seek across the ring boundary")
	key(KEY_L)
	ticks(1)
	check(gun.ammo == 0 and board.fire.visible, "Live state restored after rollover")
	key(KEY_R)
	ticks(1)
	check(gun.ammo == 11000 and gun.hits.is_empty() and not board.fire.visible, "Fresh belts and range")

func _prior_routes() -> void:
	for route in 14:
		key(KEY_M)
		click(game.chart.row(route).get_center())
		key(KEY_ENTER)
		for action in [KEY_G,KEY_G,KEY_I,KEY_I,KEY_V,KEY_C,KEY_H,KEY_H,KEY_L,KEY_L]:
			key(action)
			ticks(1)
		check(route == game.route and not game.cinema.replay and game.cannon.rounds.count == 0,
			"Previous route and camera controls do not fire")

func _turn(turn: float, fire: bool) -> Vector2:
	var cannon = game.cannon
	var jet: Node3D = game.jet
	cannon.reset("Falcon", false)
	key(KEY_Z)
	jet.transform = Transform3D(Basis.IDENTITY, Vector3(0,2000,0))
	for i in 36:
		jet.basis = Basis(Vector3.UP, turn * maxf(0, i - 6) / 30)
		var speed := -jet.basis.z * 150
		jet.position += speed / 60
		cannon.trigger(fire and i == 6)
		cannon.advance(1.0/60, jet.transform, speed)
	game.camera.transform = jet.transform
	cannon.sight.update_sight(game, cannon)
	return cannon.sight.aim

func _deflection() -> void:
	var cannon = game.cannon
	var gun = cannon.rounds
	for turn in [0.0, .18, -.18]:
		var cue := _turn(turn, false)
		check(gun.count == 0, "Sight works before firing")
		var fired := _turn(turn, true)
		var expected: Vector2 = game.camera.unproject_position(gun.at_index(0).point(gun.elapsed))
		check(gun.count == 1 and fired.distance_to(expected) < 1 and cue.distance_to(expected) < 1,
			"Green pipper tracks the half-second round through turn %s" % turn)
		cannon.reset("Falcon", false)
		cannon.sight.update_sight(game, cannon)
		check(absf(cannon.sight.aim.x - screen.size.x * .5) < 5, "Sortie reset clears prior turn")
	var ink: Color = cannon.sight.color
	check(ink.g > .9 and ink.r < .4 and ink.b < .5, "Bright HUD green")

func _armed_mirage() -> void:
	var cannon = game.cannon
	game.start(game.RANGE, game.FLYING)
	key(KEY_Z)
	space(true)
	ticks(2)
	space(false)
	cannon.reset("Mirage", true)
	check(not cannon.armed and cannon.fitted() and cannon.rounds.count == 0 and not cannon.flash.sound.playing,
		"Switching to the Mirage clears the previous burst")
	for weapon in [cannon.Weapon.GUN, cannon.Weapon.SHORT, cannon.Weapon.LONG, cannon.Weapon.MAVERICK, cannon.Weapon.SAFE]:
		key(KEY_Z)
		check(cannon.mode == weapon and game.cinema.hint == cannon.WEAPON_NOTICES[weapon], "Z brings weapon %d of the Mirage" % weapon)
	key(KEY_Z)
	trigger(true)
	ticks(12)
	check(cannon.rounds.count > 2 and cannon.flash.sound.playing, "Both its guns fire")
	trigger(false)
	var combat := preload("res://flight/missions/combat.gd").new()
	for id in 2:
		cannon.reset("Mirage", true)
		combat.begin(game, id)
		check(cannon.armed, "Combat mission %d arms the Mirage" % id)
	cannon.reset("Falcon", true)
