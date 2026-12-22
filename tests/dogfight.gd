extends "res://tests/controls.gd"
## The mission: from the board to a result, and the old missions beside it.
const Bandit := preload("res://flight/dogfight/bandit.gd")
const DT := 1.0 / 60

var ops


func fly(seconds: float) -> void:
	for i in roundi(seconds * 60):
		game._physics_process(DT)


func kill(target) -> void:
	var id: int = game.cannon.training.targets.find(target)
	for i in target.armor:
		game.cannon.training.strike(id, game.cannon.rounds.elapsed)


# A pilot who only flies straight is shot down, and the replay shows how.
func _fired_upon(duel) -> void:
	game.start(game.route, game.FLYING, ops.id)
	var worst := 1.0
	for i in 100 * 60:
		game._physics_process(DT)
		worst = minf(worst, duel.hull.power())
		if game.state != game.FLYING:
			break
	check(game.state == game.CRASH and duel.hull.health == 0, "Aces shoot down an idle jet: %s left" % duel.hull.health)
	check(game.cannon.rounds.elapsed > 12, "Not at once: %s s" % game.cannon.rounds.elapsed)
	check(game.plane.position.y > 50 or duel.hull.lost < INF, "By damage")
	check(worst < 1, "Damage takes thrust away")
	check(duel.threats.shots.size() > 0, "With missiles")
	game.cinema.seek(0)
	key(KEY_L)
	var end: float = game.cannon.rounds.elapsed
	for back in [.5, 6, 12]:
		game.cinema.seek(game.cinema.duration() - back)
		game._process(0)
		var state: Vector2 = duel._state(end - back)
		check(duel._wake.multimesh.visible_instance_count > 0 or state == Vector2.ZERO, "Smoke at -%s s" % back)
	key(KEY_L)
	game.impact.age = 2
	game._process(0)
	check(ops.finished and ops.board._medal == 0 and ops.board._reason == "Aircraft lost", "Lost: %s" % ops.board._reason)
	ops.launch(ops.board.DUEL)
	check(duel.hull.health == 100 and duel.threats.shots.is_empty(), "Retry in a new jet")


func test() -> void:
	screen.size = Vector2i(1280, 720)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	ops = game.missions
	var board = ops.board
	if not board.TITLES.has("Dogfight"):
		check(false, "No dogfight on the board")
		quit(1)
		return
	ops.folder = "user://test-medals-%d" % Time.get_ticks_usec()
	ops.bests.fill(0)
	key(KEY_F3)
	key(KEY_UP)
	check(board._id == board.DUEL, "Last on the board")
	for skill in [1, 2, 0, 2]:
		key(KEY_LEFT if skill == 2 and board.skill == 0 else KEY_RIGHT)
		check(board.skill == skill and board._id == board.DUEL, "Left and right pick the enemy pilots")
	key(KEY_LEFT)
	key(KEY_LEFT)
	key(KEY_ENTER)
	var duel = ops.duel
	var field = game.cannon.training
	check(ops.id == board.DUEL and game.state == game.FLYING, "Launches")
	check(field.visible and field.total() == 4 and game.cannon.mode == game.cannon.Weapon.LONG, "Four bandits, armed")
	check(field.targets.all(func(b): return b is Bandit and b.level.title == "Rookies"), "Of the chosen skill")
	check(field.targets.filter(func(b): return b.mode != Bandit.HOLD).size() == 2, "The second pair waits")
	game._process(0)
	check(game.cannon.sight.tally == "", "No range tally")
	fly(20)
	check(game.state == game.FLYING, "Survives the approach")
	var nearest: float = field.targets.map(func(b): return b.frame.origin.distance_to(game.plane.position)).min()
	check(nearest < 4500, "They come to the player: %s" % nearest)
	var wreck = field.targets[0]
	kill(wreck)
	fly(.1)
	check(wreck.impact < INF and ops.progress() == 1, "Down and counted")
	kill(field.targets[1])
	fly(.1)
	check(field.targets.all(func(b): return b.destroyed < INF or b.mode != Bandit.HOLD), "Then the second pair joins")
	# Replay reads the recorded fight.
	var now: float = game.cannon.rounds.elapsed
	var before: Transform3D = field.targets[2].pose(now - 5)
	key(KEY_L)
	game.cinema.seek(game.cinema.duration() - 5)
	game._process(0)
	check(field.targets[2].position.distance_to(before.origin) < 12, "Replay shows the bandits where they were")
	key(KEY_L)
	for bandit in field.targets.slice(2):
		kill(bandit)
	fly(.1)
	check(board.modal and ops.bests[board.DUEL] == 1, "Rookies earn bronze")
	key(KEY_RIGHT) # Results: Free flight.
	key(KEY_LEFT)
	key(KEY_ENTER)
	check(not board.modal and ops.progress() == 0 and field.total() == 4, "Retry")
	board.skill = 2
	game.start(game.route, game.FLYING, ops.id)
	for bandit in field.targets:
		check(bandit.level.title == "Aces", "A new choice applies on retry")
		kill(bandit)
	fly(.1)
	check(board.modal and ops.bests[board.DUEL] == 3, "Aces earn gold")
	ops.bests.fill(0)
	ops.load_medals()
	check(ops.bests[board.DUEL] == 3 and ops.bests.size() == board.TITLES.size(), "The medal survives a reload")
	_fired_upon(duel)
	key(KEY_ESCAPE)
	game.start(game.RANGE, game.FLYING)
	check(field.total() == 22 and not field.targets.any(func(t): return t is Bandit), "The range is back")
	game.start(0, game.FLYING)
	check(not field.visible, "Free flight is peaceful")
	for file in DirAccess.get_files_at(ops.folder):
		DirAccess.remove_absolute(ops.folder.path_join(file))
	DirAccess.remove_absolute(ops.folder)
	print("Dogfight: ", "FAILED" if failed else "OK")
	quit(int(failed))
