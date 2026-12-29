extends "res://tests/gunnery.gd"

func check_weapon_notice() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var image := screen.get_texture().get_image()
	var gold := 0
	for y in range(screen.size.y - 170, screen.size.y - 149):
		for x in range(screen.size.x / 2 - 60, screen.size.x / 2 + 60):
			var pixel := image.get_pixel(x, y)
			if pixel.r > .8 and pixel.g > .55 and pixel.b < .4:
				gold += 1
	check(gold > 50, "Lower HUD shows: " + game.cinema.hint)

func check_diamond() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var lock = game.cannon.sight.targets
	var image := screen.get_texture().get_image()
	var center: Vector2i = Vector2i(lock.contacts.filter(func(c): return c.id == lock.locked)[0].box.get_center())
	# Sample the diamond diagonals, not the surrounding square or the target itself.
	var red := 0
	for x in range(-10, 11):
		for y in range(-10, 11):
			if absi(absi(x) + absi(y) - 10) <= 2:
				var pixel := image.get_pixelv(center + Vector2i(x, y))
				if pixel.r > .75 and pixel.g < .6 and pixel.b < .6:
					red += 1
	check((red > 30) == lock.marked, "Rendered diamond matches the lock on the selected target")

func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_process(false)
	game.set_physics_process(false)
	# Refresh the sight after window focus changes without advancing the simulation.
	process_frame.connect(game._process.bind(0.0))
	game.start(game.RANGE, game.FLYING)
	var cannon = game.cannon
	var field = cannon.training
	var lock = cannon.sight.targets
	key(KEY_Z)
	ticks(1)
	check(cannon.sight.visible and lock.locked == 0, "First Z selects guns")
	await shot("guns")
	check_weapon_notice()
	# Look up toward the airborne targets for the tighter acquisition rings.
	game.orbit.y = -.14
	key(KEY_Z)
	ticks(1)
	if not cannon.sight.visible:
		push_error("Second Z should show the short-range missile sight")
		quit(1)
		return
	check(cannon.mode == cannon.Weapon.SHORT and lock.contacts.size() == 15, "Short mode sees only drones")
	var short_radius: float = lock.radius
	check(is_equal_approx(short_radius, screen.size.y * .15), "Short ring spans 30% of the view")
	check(lock.locked == 2 and lock.acquired and not lock.shoot, "In circle but too far: square only")
	check(lock.get("marked") == false, "And no red lock")
	await shot("short")
	check_weapon_notice()
	check_diamond()
	space(true)
	ticks(1)
	check(cannon.missiles.shots.is_empty(), "No launch beyond range")
	key(KEY_T)
	ticks(1)
	var selected: int = lock.locked
	check(selected != 2 and field.targets[selected].kind == field.DRONE, "T cycles drones")
	key(KEY_Z)
	ticks(1)
	check(is_equal_approx(lock.radius, screen.size.y * .18) and short_radius < lock.radius,
		"Long ring spans 36% of the view and is wider than short")
	check(cannon.mode == cannon.Weapon.LONG and lock.locked == selected and lock.shoot,
		"Long range keeps the selected drone and adds SHOOT")
	game._process(0)
	await shot("long")
	check_weapon_notice()
	check_diamond()
	space(true, true)
	ticks(1)
	check(cannon.missiles.shots.is_empty(), "Changing modes with Space held never fires")
	space(false)
	space(true)
	ticks(12)
	check(cannon.missiles.shots.size() == 1 and field.score(cannon.rounds.elapsed) == 0,
		"One launch for a press, however long; no early damage")
	check(lock.shoot, "Another one can follow it")
	check(lock.get("marked") == true, "The red square and diamond stay on the target while the missile flies")
	await shot("launch")
	check_diamond()
	ticks(30)
	await shot("trail")
	var missile = cannon.missiles.shots[0]
	var recorded: Vector3 = missile.model.position
	var sample_time: float = cannon.rounds.elapsed
	check(missile.model.visible and cannon.missiles.plume.get_surface_count() == 3,
		"Missile has a burning motor and smoke trail")
	space(false)
	key(KEY_Z)
	ticks(1)
	check(cannon.armed and lock.contacts.size() == 4, "Long to Maverick replaces the drone lock")
	key(KEY_Z)
	ticks(1)
	check(not cannon.armed and not cannon.sight.visible and lock.locked == -1, "Maverick to safe")
	await shot("safe")
	check_weapon_notice()
	ticks(ceili((missile.end - cannon.rounds.elapsed) * 60) + 8)
	await shot("burst")
	check(field.score(cannon.rounds.elapsed) == 1 and field.targets[selected].fire.visible and
		cannon.rounds.hits.back().surface == "explosion", "Missile reaches the selected drone even after disarm")
	check(cannon.rounds.count == 0, "Missile triggers never fire bullets")
	check(missile.point(missile.end).distance_to(field.targets[selected].pose(missile.end).origin) < .1 and
		missile.point(missile.end).distance_to(field.targets[selected].pose(missile.start).origin) > 20,
		"Flight ends at the moving drone, not its position at launch")
	key(KEY_L)
	game.cinema.seek(sample_time)
	game._process(0)
	check(game.cinema.replay and missile.model.visible and not field.targets[selected].fire.visible and
		missile.model.position.distance_to(recorded) < 30, "Replay reconstructs the flight before impact")
	key(KEY_L)
	key(KEY_Z)
	ticks(1)
	check(cannon.mode == cannon.Weapon.GUN and lock.locked == 0, "Back to gun targeting")
	key(KEY_R)
	ticks(1)
	check(not cannon.armed and cannon.missiles.shots.is_empty() and field.score(0) == 0, "Retry resets the range")
	key(KEY_Z)
	key(KEY_Z)
	var drone = field.targets[2]
	var station: Vector3 = drone.station
	drone.station = game.jet.position + Vector3(300, 180, -1800)
	ticks(1)
	check(lock.shoot and lock.locked == 2, "Close drone enables short-range launch")
	drone.station.x += 1150
	key(KEY_T)
	ticks(1)
	# Select the near drone explicitly; automatic selection prefers a drone in the ring.
	for i in lock.contacts.size():
		if lock.locked == 2:
			break
		key(KEY_T)
		ticks(1)
	check(lock.locked == 2 and not lock.acquired and not lock.shoot, "Outside circle: square only")
	trigger(true)
	trigger(false)
	check(cannon.missiles.shots.is_empty(), "No launch outside circle")
	drone.station.x -= 1150
	ticks(1)
	trigger(true)
	trigger(false)
	ticks(240)
	check(field.score(cannon.rounds.elapsed) == 1 and drone.fire.visible, "Left click launches short missile")
	drone.station = station
	_salvo()
	await _mavericks()
	_mixed()
	quit(int(failed))

func _salvo() -> void:
	game.start(game.RANGE, game.FLYING)
	var c = game.cannon
	var lock = c.sight.targets
	key(KEY_Z)
	ticks(1)
	key(KEY_T)
	ticks(1)
	space(true)
	ticks(10)
	space(false)
	ticks(1)
	check(c.rounds.count > 0 and lock.locked == 1, "Gun burst keeps its own target")
	var before: int = c.rounds.count
	game.orbit.y = -.14
	key(KEY_Z)
	ticks(1)
	check(lock.radius > 0 and lock.acquired and not lock.shoot, "short initial ring")
	key(KEY_Z)
	ticks(1)
	var first: int = lock.locked
	check(lock.shoot, "long initial")
	space(true)
	space(false)
	ticks(2)
	trigger(true)
	trigger(false)
	ticks(1)
	check(c.missiles.shots.size() == 2 and c.missiles.shots[0].target == c.missiles.shots[1].target, "a second missile at the same target")
	key(KEY_T)
	ticks(1)
	var second: int = lock.locked
	check(first != second and lock.shoot, "second target available")
	trigger(true)
	trigger(false)
	ticks(15)
	check(c.missiles.shots.size() == 3 and c.missiles.plume.get_surface_count() == 9, "three burning missiles with trails")
	for i in 3:
		key(KEY_Z)
	ticks(1)
	check(lock.radius == 0 and lock.locked == 0 and c.rounds.count == before, "back to guns")
	space(true)
	ticks(8)
	space(false)
	ticks(245)
	check(c.training.targets[first].fire.visible and c.training.targets[second].fire.visible and
		c.training.score(c.rounds.elapsed) >= 2, "independent hits after switching weapons")
	check(c.rounds.hits.filter(func(hit): return hit.get("target_id") == first and hit.surface == "explosion").size() == 1,
		"what is down already does not go down again")
	check(c.missiles.shots.all(func(s): return s.resolved and s.burst < INF), "the one behind it bursts at the wreck")
	check(c.rounds.count > before, "gunfire concurrent with missile strikes")
	game.start(1, game.FLYING)
	for i in 3:
		key(KEY_Z)
		ticks(1)
	space(true)
	space(false)
	ticks(1)
	check(lock.radius > 0 and lock.locked == -1 and not lock.shoot and c.missiles.shots.is_empty(), "no stale locks outside range")

func _mavericks() -> void:
	game.start(game.RANGE, game.FLYING)
	var c = game.cannon
	var field = c.training
	var lock = c.sight.targets
	for i in 4:
		key(KEY_Z)
		ticks(1)
	if not c.armed:
		check(false, "Fourth Z selects Mavericks")
		return
	check(c.sight.missile_label == "AGM-65   6 KM" and lock.contacts.size() == 4,
		"Maverick HUD selects four surface contacts")
	for contact in lock.contacts:
		check(contact.kind in [field.TANK, field.SHIP], "No drones or boards in Maverick mode")
	var ship: int = lock.locked
	check(ship == 1 and lock.shoot, "Nearest moving ship is ready")
	check(field.targets[0].transparency == 0, "Board beside the ship stays opaque")
	await shot("maverick")
	check_weapon_notice()
	check_diamond()
	space(true)
	ticks(10)
	space(false)
	check(lock.shoot and c.missiles.shots.size() == 1 and field.score(c.rounds.elapsed) == 0,
		"One Maverick in flight, no instant damage")
	if c.missiles.shots.is_empty():
		return
	var first = c.missiles.shots[0]
	check(first.model.has_node("AGM65") and first.model.visible, "Uses the bundled Maverick model")
	key(KEY_T)
	ticks(1)
	var tank: int = lock.locked
	check(field.targets[tank].kind == field.TANK and lock.shoot, "T selects a tank")
	check(field.targets[0].transparency > .8, "Obstructing foreground board fades for a tank lock")
	key(KEY_H)
	ticks(1)
	check(field.targets[0].transparency == 0, "Hiding the sight restores the board")
	key(KEY_H)
	ticks(1)
	trigger(true)
	trigger(false)
	ticks(24)
	await shot("maverick-trail")
	check(c.missiles.shots.size() == 2 and c.rounds.count == 0, "Mouse launches at the tank without firing guns")
	ticks(140)
	check(field.score(c.rounds.elapsed) == 2 and field.targets[ship].fire.visible and field.targets[tank].fire.visible,
		"Ship and tank each count once")
	check(lock.contacts.size() == 2 and lock.locked not in [ship, tank], "Only surviving surface targets remain")
	for id in [ship, tank]:
		var target = field.targets[id]
		var hit = c.rounds.hits.filter(func(event): return event.target_id == id)
		check(hit.size() == 1 and hit[0].surface == "explosion" and
			hit[0].position.distance_to(target.pose(hit[0].time) * target.lock_center) < .1,
			"Blast coincides with the marked surface target")
	key(KEY_L)
	game.cinema.seek(.8)
	game._process(0)
	check(first.model.visible and not field.targets[ship].fire.visible and not field.targets[tank].fire.visible,
		"Seeking before surface impacts restores both targets")
	key(KEY_L)
	key(KEY_Z)
	ticks(1)
	check(not c.armed and lock.locked == -1 and field.targets[0].transparency == 0, "Maverick cycles back to safe")

func _mixed() -> void:
	game.start(game.RANGE, game.FLYING)
	var c = game.cannon
	var field = c.training
	var lock = c.sight.targets
	for i in 3:
		if i == 1:
			game.orbit.y = -.14
		key(KEY_Z)
		ticks(1)
		check(c.sight.missile_label == ["", "AIM-9X   3 KM", "AIM-120   9 KM"][i], "Each missile by its name")
	var drone: int = lock.locked
	space(true)
	space(false)
	ticks(1)
	game.orbit.y = 0
	key(KEY_Z)
	ticks(1)
	for i in 4:
		check(lock.shoot, "Fresh surface lock %d" % i)
		for j in 2:
			space(true)
			space(false)
			ticks(1)
		check(c.missiles.shots.size() == 2 * i + 3, "Two for every target")
		key(KEY_T)
		ticks(1)
	check(lock.shoot, "And more if need be")
	key(KEY_Z)
	key(KEY_Z)
	ticks(1)
	check(lock.locked == 0 and lock.radius == 0 and field.targets[0].transparency == 0, "Gun lock restored")
	ticks(210)
	check(field.score(c.rounds.elapsed) == 5 and field.targets[drone].fire.visible, "Mixed salvo scores five")
	for target in field.targets:
		if target.kind in [field.TANK, field.SHIP]:
			check(target.fire.visible, "All four surface targets destroyed")
	for i in 3:
		key(KEY_Z)
		ticks(1)
	space(true)
	space(false)
	check(lock.contacts.is_empty() and not lock.shoot and c.missiles.shots.size() == 9, "No launches after surface targets exhausted")
