extends "res://tests/controls.gd"

# The debrief waits until the last wreck is down. Returns the seconds that took.
func aftermath() -> float:
	var won: float = game.cannon.rounds.elapsed
	game._physics_process(.1)
	check(not game.missions.board.modal and game.state == game.FLYING, "The flight goes on after the last kill")
	while not game.missions.board.modal and game.cannon.rounds.elapsed < won + 30:
		game._physics_process(1.0 / 60)
	return game.cannon.rounds.elapsed - won

func test() -> void:
	screen.size = Vector2i(1280,720)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_F3)
	var ops = game.get("missions")
	if not ops or not ops.board.modal:
		push_error("F3 opens mission briefings")
		quit(1)
		return
	ops.folder = "user://test-medals-%d" % Time.get_ticks_usec()
	ops.bests.fill(0)
	await shot("briefing")
	key(KEY_ENTER)
	check(ops.id == 0 and not ops.board.modal and game.cannon.mode == game.cannon.Weapon.LONG,
		"Air intercept launches armed")
	var field = game.cannon.training
	check(field.total() == 3, "Only mission drones")
	await shot("intercept")
	game._physics_process(.1)
	key(KEY_F3)
	var before: Vector3 = game.plane.position
	game._physics_process(.1)
	check(game.plane.position == before and not game.mouse_aim.accepts(game), "Briefing suspends flight")
	key(KEY_ESCAPE)
	game._physics_process(.1)
	check(game.plane.position != before, "Resume mission")
	for i in field.total():
		for j in field.targets[i].armor:
			field.strike(i, game.cannon.rounds.elapsed)
	var won: float = game.cannon.rounds.elapsed
	var falling: float = sqrt(field.targets[0].pose(won).origin.y / 9.81)
	var waited := aftermath()
	check(waited > falling and waited < falling + 6, "Watch the last drone fall: %s of %s s" % [waited, falling])
	check(ops.board.modal and ops.bests[0] == 3, "Combat completion grants gold")
	check(absf(ops.board._elapsed - won) < .2, "The clock stops at the last kill: %s" % ops.board._elapsed)
	# Whatever happens to the jet afterwards, the mission is won.
	key(KEY_ENTER)
	for target in field.targets:
		for j in target.armor:
			field.strike(field.targets.find(target), game.cannon.rounds.elapsed)
	game._physics_process(.1)
	game.plane.position.y = -1
	game._physics_process(.01)
	game._process(1.5)
	check(ops.board.modal and ops.board._medal == 3 and ops.board._reason == "", "A crash after the win keeps the medal")
	await shot("debrief")
	key(KEY_ENTER)
	check(not ops.board.modal and ops.combat.progress() == 0, "Retry restores opponents")
	game.cannon.rounds.elapsed = 150
	game._physics_process(.1)
	check(ops.board.modal and ops.bests[0] == 3 and ops.board._medal == 0, "Timeout preserves gold")
	key(KEY_ESCAPE)
	check(ops.id == -1 and game.state == game.READY, "Leave results for free flight")
	key(KEY_F3)
	key(KEY_DOWN)
	key(KEY_ENTER)
	check(ops.id == 1 and game.cannon.mode == game.cannon.Weapon.MAVERICK and field.total() == 4,
		"Ground attack gets four land targets")
	await shot("ground")
	key(KEY_R)
	check(ops.id == 1 and game.cannon.rounds.elapsed == 0, "R retries the selected mission")
	for seconds in [85, 60, 110]:
		game.cannon.rounds.elapsed = seconds
		for i in field.total():
			for j in field.targets[i].armor:
				field.strike(i, seconds)
		check(aftermath() < 6, "Ground targets only burn")
		check(ops.board.modal and ops.board._medal == (2 if seconds == 60 else 1),
			"Ground medal follows finish time")
		key(KEY_ENTER)
	check(ops.bests[1] == 2, "A bronze run cannot replace silver")
	game.start(game.RANGE, game.FLYING)
	check(ops.id == -1 and field.total() == 22 and not game.cannon.armed, "Standard range restored")
	key(KEY_F3)
	key(KEY_DOWN)
	key(KEY_ENTER)
	check(ops.id == 2 and not field.visible, "Escort starts without range targets")
	await shot("escort")
	for i in 60:
		game.plane.position = ops.course.marker()
		game.cannon.rounds.elapsed = i
		game._physics_process(1.0)
	check(ops.board.modal and ops.bests[2] == 3, "Complete escort")
	key(KEY_LEFT)
	key(KEY_ENTER)
	key(KEY_DOWN)
	key(KEY_ENTER)
	check(ops.id == 3 and not ops.board.modal, "Select canyon from results")
	await shot("ravine")
	game.plane.position = ops.course.marker() + Vector3.UP * 65
	game._physics_process(.1)
	check(ops.board.modal and ops.bests[3] == 0, "Overflight fails")
	key(KEY_ENTER)
	for i in 8:
		game.plane.position = ops.course.marker()
		game._physics_process(.01)
	check(ops.board.modal and ops.bests[3] == 3, "All gates scored")
	ops.bests.fill(0)
	ops.load_medals()
	check(ops.bests == [3,2,3,3,0,0], "Best medals survive reload")
	key(KEY_ESCAPE)
	game._process(.01)
	await shot("home")
	click(game.hud.missions_rect.get_center())
	check(ops.board.modal, "Home Missions button opens the board")
	key(KEY_ENTER)
	key(KEY_G)
	game.plane.position.y = -1
	game._physics_process(.01)
	game._process(1.5)
	check(ops.board.modal and ops.board._medal == 0 and ops.bests[3] == 3,
		"Crash debrief after impact preserves best")
	for file in DirAccess.get_files_at(ops.folder):
		DirAccess.remove_absolute(ops.folder.path_join(file))
	DirAccess.remove_absolute(ops.folder)
	print("Missions: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
