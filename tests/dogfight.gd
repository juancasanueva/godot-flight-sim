extends "res://tests/controls.gd"
## The mission: from the board to a result, and the old missions beside it.
const Bandit := preload("res://flight/dogfight/bandit.gd")
const DT := 1.0 / 60
const CLOUDS := 1350.0 # The bottom of the low deck in sky/clouds.gdshaderinc.

var ops


func fly(seconds: float) -> void:
	for i in roundi(seconds * 60):
		game._physics_process(DT)


func kill(target) -> void:
	var id: int = game.cannon.training.targets.find(target)
	for i in target.armor:
		game.cannon.training.strike(id, game.cannon.rounds.elapsed)


func crash() -> void:
	game.plane.position.y = -1
	fly(.05)
	game.impact.age = 2
	game._process(0)


# Everybody of the present wave.
func clear_wave(duel) -> void:
	for bandit in duel.bandits:
		kill(bandit)
	fly(.1)


func calm(duel) -> void:
	duel._launched = INF
	duel.hull.health = 100
	for bandit in duel.bandits:
		bandit.missiles = 0


func _next_wave(duel) -> void:
	var field = game.cannon.training
	var gun = game.cannon
	var first: Array = duel.bandits.duplicate()
	var cleared: float = gun.rounds.elapsed
	check(not ops.board.modal and game.state == game.FLYING, "The fight goes on after the fourth kill")
	check(ops.bests[ops.board.DUEL] == 1, "The first wave earns the medal at once")
	check("Wave 1 cleared" in game.cinema.hint, "It says so: %s" % game.cinema.hint)
	check(gun.stock[gun.Weapon.LONG] == 4 and gun.stock[gun.Weapon.SHORT] == 4 and duel.flares == duel.STOCK
		and duel.chaff == duel.STOCK, "Rearmed: %s, %d flares, %d chaff" % [gun.stock, duel.flares, duel.chaff])
	check(gun.rounds.ammo == gun.rounds.PROFILES[gun.rounds.model][2] * gun.rounds.BELTS_PER_SORTIE, "And the cannon: %d" % gun.rounds.ammo)
	check(duel.hull.health == 63, "The damage stays: %s" % duel.hull.health)
	calm(duel)
	fly(duel.LULL - 1)
	check(field.total() == 4 and duel.wave == 1, "A moment to breathe")
	fly(1)
	check(field.total() == 8 and duel.wave == 2 and duel.bandits.size() == 4, "Then four more: %d" % field.total())
	check(duel.bandits.all(func(b): return b.destroyed == INF and b not in first and b.level.title == "Rookies"), "New ones of the same skill")
	check(duel.bandits.filter(func(b): return b.mode != Bandit.HOLD).size() == 2, "In two pairs again")
	for bandit in duel.bandits:
		var at: Vector3 = bandit.frame.origin
		check(at.distance_to(game.plane.position) > 9500, "Out of missile range: %s" % at.distance_to(game.plane.position))
		check(at.y < CLOUDS and at.y > duel.arena.height_at(at) + Bandit.FLOOR, "Between the ground and the clouds: %s" % at)
		check(bandit.nose().dot(at.direction_to(game.plane.position)) > .9, "On its way to the player")
		check(bandit.mesh == first[0].mesh and bandit.hull == first[0].hull, "Without loading its model again")
	check(ops.progress() == 4, "The score goes on: %d" % ops.progress())
	# The replay goes back to a sky without them.
	game._process(0)
	check(duel.bandits.all(func(b): return b.visible), "In sight")
	key(KEY_L)
	game.cinema.seek(game.cinema.duration() - 3)
	game._process(0)
	check(duel.bandits.all(func(b): return not b.visible), "Not before they came")
	game.cinema.seek(game.cinema.duration() - (gun.rounds.elapsed - cleared) - .5)
	game._process(0)
	check(first.any(func(b): return b.visible), "The replay still shows the last wave")
	key(KEY_L)
	calm(duel)
	fly(20)
	var nearest: float = duel.bandits.map(func(b): return b.frame.origin.distance_to(game.plane.position)).min()
	check(nearest < 5500, "They come to the player: %s" % nearest)


# Many waves: the number goes up, and nothing is left behind by the old ones.
func _endless(duel) -> void:
	var field = game.cannon.training
	var nodes := 0
	for n in range(2, 9):
		check(duel.wave == n, "Wave %d of %d" % [duel.wave, n])
		clear_wave(duel)
		check(ops.progress() == n * 4, "%d down after wave %d" % [ops.progress(), n])
		calm(duel)
		fly(duel.LULL + .1)
		game._process(0)
		check(field.targets.filter(func(b): return b.visible).size() <= 8, "The old wrecks are gone")
		check(duel.escapes.size() == 8 and duel.bandits.all(func(b): return duel._seat(b).start == INF), "A seat for everybody")
		if n == 4:
			nodes = duel.get_child_count()
	check(duel.get_child_count() <= nodes + 2, "No pile of parts: %d, then %d" % [nodes, duel.get_child_count()])
	check(field.targets[0].track.size() == 1, "Nor of old flights")
	# Ten minutes were the limit once.
	game.cannon.rounds.elapsed += 600
	fly(.5)
	check(not ops.board.modal and game.state == game.FLYING, "No time limit")


# From the edge of the map and above the mountains, the next wave has to find its way in.
func _entries(duel) -> void:
	var bounds: Rect2 = duel.arena.bounds
	for place in [bounds.position + Vector2(300, 300), bounds.end - Vector2(300, 300), bounds.get_center()]:
		for yaw in [0.0, 2.0, -2.0]:
			duel.arena.position = Vector3(place.x, 900, place.y)
			game.plane.yaw = yaw
			var frames: Array[Transform3D] = duel._inbound(game)
			check(frames[1].origin.distance_to(frames[2].origin) > 1200, "The pairs keep apart: %s" % frames[1].origin.distance_to(frames[2].origin))
			for frame in frames:
				check(bounds.grow(-1500).has_point(Vector2(frame.origin.x, frame.origin.z)), "Inside the map: %s" % frame.origin)
				check(frame.origin.distance_to(duel.arena.position) > 9500, "Not on top of the player: %s" % frame.origin)
				check(frame.origin.y < CLOUDS, "Below the clouds: %s" % frame.origin)
	# A cliff beside the way in: only one jet of the pair would be over it.
	var middle := bounds.get_center()
	duel.arena.position = Vector3(middle.x, 900, middle.y)
	game.plane.yaw = 0
	duel.arena.ground = func(x: float, _z: float) -> float: return 1080.0 if x > middle.x + 200 and x < middle.x + 900 else 0.0
	for frame: Transform3D in duel._inbound(game):
		check(frame.origin.y < CLOUDS, "Nor above a cliff: %s" % frame.origin)


func _records(duel) -> void:
	var board = ops.board
	ops.tops.fill(0)
	ops.bests.fill(0)
	for run in [[0, 2, 2, 0], [0, 1, 2, 0], [0, 5, 5, 1], [1, 3, 3, 0]]: # Pilots, kills, record, medal.
		board.skill = run[0]
		game.start(game.route, game.FLYING, board.DUEL)
		var before: int = ops.tops[run[0]]
		for n in run[1]:
			if n == 4:
				calm(duel)
				fly(duel.LULL + .3)
			kill(duel.bandits[n % 4])
		fly(.1)
		check(ops.tops[run[0]] == run[2], "The record counts at once: %s after %s" % [ops.tops, run])
		crash()
		check(board.modal and board._progress == run[1] and board._medal == run[3], "Shot down %d, medal %d: %s" % [board._progress, board._medal, run])
		check(board.previous == before and board.waves == int(run[1] >= 4), "Against %d, %d waves" % [board.previous, board.waves])
		check(board._reason == "Aircraft lost" and board._saved, "The end: %s" % board._reason)
	ops.tops.fill(9)
	ops.load_medals()
	check(ops.tops == [5, 3, 0, 0, 0, 0], "Every record survives a reload: %s" % [ops.tops])
	# Other pilots chosen on the board in the middle of the fight are for the next one.
	board.skill = 0
	game.start(game.route, game.FLYING, board.DUEL)
	kill(duel.bandits[0])
	fly(.1)
	key(KEY_F3)
	key(KEY_RIGHT)
	key(KEY_RIGHT)
	key(KEY_ESCAPE)
	crash()
	check(board.skill == 2 and board.foes == 0, "The page names the pilots of this fight: %s" % board.foes)
	# A missile that hits after the ejection counts, also when nobody waits for the page.
	ops.tops.fill(0)
	board.skill = 1
	game.start(game.route, game.FLYING, board.DUEL)
	kill(duel.bandits[0])
	fly(.1)
	duel.hull.hit(100, game.cannon.rounds.elapsed)
	game.plane.position.y = -1
	kill(duel.bandits[1])
	fly(.05)
	key(KEY_R)
	check(ops.tops[1] == 2 and ops.previous == 2, "A late kill counts: %s" % [ops.tops])
	# The wave is cleared even if its last bandit takes the player along.
	for i in 3:
		kill(duel.bandits[i])
	duel._ram(duel.bandits[3])
	fly(.1)
	crash()
	check(board._progress == 4 and board.waves == 1 and board._medal == 2, "%d down, %d waves" % [board._progress, board.waves])
	# One failed write does not spoil the next.
	game.start(game.route, game.FLYING, board.DUEL)
	ops.tops.fill(0)
	ops._kept = false
	kill(duel.bandits[0])
	fly(.1)
	check(ops._kept, "Saved after all")
	# Nobody comes for a pilot under a parachute.
	board.skill = 0
	game.start(game.route, game.FLYING, board.DUEL)
	clear_wave(duel)
	duel.hull.hit(100, game.cannon.rounds.elapsed)
	fly(duel.LULL - 2)
	check(duel.wave == 1 and duel.progress() == 4, "No next wave for a lost jet")
	fly(3)
	check(duel.wave == 1, "Nor later")


# The player may ask for weapons that never run out; such a fight has records of its own.
func _unlimited(duel) -> void:
	var board = ops.board
	var gun = game.cannon
	ops.tops.fill(0)
	ops.bests.fill(0)
	board.skill = 0
	game.start(game.route, game.FLYING, board.DUEL)
	kill(duel.bandits[0])
	fly(.1)
	key(KEY_F3)
	key(KEY_Z)
	key(KEY_ESCAPE)
	check(board.unlimited and not duel.unlimited, "Chosen on the briefing, for the next fight")
	duel.dispense(duel.Decoys.CHAFF)
	check(duel.chaff == duel.STOCK - 1, "This one goes on as it began")
	game.start(game.route, game.FLYING, board.DUEL)
	calm(duel)
	check(ops.previous == 0, "Nothing to beat yet: %d" % ops.previous)
	var belt: int = gun.rounds.PROFILES[gun.rounds.model][2] * gun.rounds.BELTS_PER_SORTIE
	for i in 15:
		check(duel.dispense(duel.Decoys.FLARE if i % 2 else duel.Decoys.CHAFF), "Salvo %d" % i)
		fly(duel.RELOAD + .05)
	check(duel.flares == duel.STOCK and duel.chaff == duel.STOCK, "Decoys for ever: %d, %d" % [duel.flares, duel.chaff])
	for i in 12:
		gun.mode = gun.Weapon.SHORT if i % 2 else gun.Weapon.LONG
		gun.sight.show()
		gun.sight.targets.locked = gun.training.targets.find(duel.bandits[i % 4])
		gun.sight.targets.shoot = true
		gun.trigger(true)
		gun.trigger(false)
		check(gun.missiles.shots.size() == i + 1 and gun.stock[gun.mode] == 4, "Missile %d: %s" % [i, gun.stock])
		gun.missiles.shots[-1].resolved = true
	gun.mode = gun.Weapon.GUN
	var fired: int = gun.rounds.count
	gun.trigger(true)
	fly(1)
	gun.trigger(false)
	check(gun.rounds.count > fired + 10 and gun.rounds.ammo == belt, "Shells for ever: %d fired, %d left" % [gun.rounds.count - fired, gun.rounds.ammo])
	game.start(game.route, game.FLYING, board.DUEL)
	clear_wave(duel)
	check(game.cinema.hint == "Wave 1 cleared", "Nothing to load: %s" % game.cinema.hint)
	crash()
	check(ops.tops == [1, 0, 0, 4, 0, 0] and ops.bests[board.DUEL] == 1, "A record of its own: %s" % [ops.tops])
	check(board.endless and board._medal == 1 and board._progress == 4, "The page says so")
	ops.tops.fill(9)
	ops.load_medals()
	check(ops.tops[3] == 4, "It survives a reload: %s" % [ops.tops])
	# Back to counting, also in everything else that is flown.
	board.unlimited = false
	game.start(game.route, game.FLYING, board.DUEL)
	duel.dispense(duel.Decoys.FLARE)
	gun.mode = gun.Weapon.GUN
	gun.trigger(true)
	fly(.5)
	gun.trigger(false)
	check(duel.flares == duel.STOCK - 1 and gun.rounds.ammo < belt and ops.previous == ops.tops[0], "Counted again")
	board.unlimited = true
	game.start(game.route, game.FLYING, board.DUEL)
	game.start(game.RANGE, game.FLYING)
	gun.mode = gun.Weapon.GUN
	gun.trigger(true)
	fly(.5)
	gun.trigger(false)
	check(gun.rounds.ammo < belt, "Only in the Dogfight: %d" % gun.rounds.ammo)
	board.unlimited = false
	game.start(game.CUSTOM, game.FLYING, board.DUEL)


func shifted(code: int) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	event.shift_pressed = true
	game._unhandled_input(event)


func _countermeasures(duel) -> void:
	key(KEY_X)
	fly(.1)
	check(duel.flares == duel.STOCK - 1 and duel.decoys.salvos.size() == 1, "X releases flares")
	check(not game.cinema.tracking, "Instead of the spotting camera")
	key(KEY_X)
	check(duel.flares == duel.STOCK - 1, "One salvo at a time")
	fly(.5)
	shifted(KEY_X)
	check(duel.chaff == duel.STOCK - 1 and duel.flares == duel.STOCK - 1, "Shift+X releases chaff")
	var button := InputEventJoypadButton.new()
	button.device = 15
	button.button_index = JOY_BUTTON_LEFT_STICK
	button.pressed = true
	fly(.5)
	game._unhandled_input(button)
	check(duel.flares == duel.STOCK - 2, "Left stick click on a gamepad")
	for i in 30:
		fly(.5)
		key(KEY_X)
		duel.hull.health = 100
	check(duel.flares == 0, "The dispenser runs dry")


func _warnings(duel) -> void:
	game.start(game.route, game.FLYING, ops.id)
	game._process(0)
	check(duel.warning() == duel.QUIET, "Quiet at the start")
	var seen := {}
	for i in 60 * 40:
		game._physics_process(DT)
		duel.hull.health = 100
		seen[duel.warning()] = seen.get(duel.warning(), game.cannon.rounds.elapsed)
		if seen.has(duel.LAUNCH):
			break
	check(seen.has(duel.LOCK) and seen.has(duel.LAUNCH) and seen[duel.LOCK] < seen[duel.LAUNCH], "Lock, then launch: %s" % seen)
	game._process(0)
	check(duel.alarms.warning == duel.LAUNCH, "The launch tone sounds")
	key(KEY_P)
	game._process(0)
	check(duel.alarms.warning == duel.QUIET, "Not a photo")
	key(KEY_P)
	key(KEY_ESCAPE)
	game._process(0)
	check(duel.alarms.warning == duel.QUIET, "Silent while paused")
	key(KEY_ESCAPE)


func _loadout(duel) -> void:
	game.start(game.route, game.FLYING, ops.id)
	var gun = game.cannon
	check(gun.stock[gun.Weapon.LONG] == 4 and gun.stock[gun.Weapon.SHORT] == 4, "Four of each missile")
	var bandit = duel.bandits[0]
	game._process(0)
	key(KEY_SPACE)
	check(gun.stock[gun.Weapon.LONG] == 3 and gun.missiles.shots.size() == 1, "A launch uses one")
	var stock: int = bandit.decoys
	fly(2.2)
	check(bandit.decoys < stock, "The target defends itself")
	gun.stock[gun.Weapon.LONG] = 0
	fly(3)
	duel.bandits[1].destroyed = INF
	game._process(0)
	key(KEY_SPACE)
	check(gun.missiles.shots.all(func(s): return s.resolved), "An empty rail fires nothing")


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
	for bandit in duel.bandits:
		check(bandit.track.all(func(frame): return frame.origin.y < CLOUDS), "No bandit flew into the clouds")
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
	key(KEY_UP)
	check(board._id == board.DUEL, "Before TOTAL WAR on the board")
	for skill in [1, 2, 0, 2]:
		key(KEY_LEFT if skill == 2 and board.skill == 0 else KEY_RIGHT)
		check(board.skill == skill and board._id == board.DUEL, "Left and right pick the enemy pilots")
	key(KEY_LEFT)
	key(KEY_LEFT)
	key(KEY_ENTER)
	var duel = ops.duel
	var field = game.cannon.training
	check(ops.id == board.DUEL and game.state == game.FLYING, "Launches")
	check(duel.threats._bodies.size() > 0 or not ResourceLoader.exists(duel.threats.PACK), "Enemy missiles are loaded before the fight")
	check(field.visible and field.total() == 4 and game.cannon.mode == game.cannon.Weapon.LONG, "Four bandits, armed")
	check(field.targets.all(func(b): return b is Bandit and b.level.title == "Rookies"), "Of the chosen skill")
	check(field.targets.filter(func(b): return b.mode != Bandit.HOLD).size() == 2, "The second pair waits")
	check(game.plane.position.y < CLOUDS and field.targets.all(func(b): return b.frame.origin.y < CLOUDS),
		"Everyone starts below the clouds")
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
	duel.hull.health = 100
	duel.hull.hit(37, game.cannon.rounds.elapsed)
	duel.dispense(duel.Decoys.FLARE)
	game.cannon.stock[game.cannon.Weapon.LONG] = 0
	game.cannon.rounds.ammo = 7
	for bandit in field.targets.slice(2):
		kill(bandit)
	fly(.1)
	_next_wave(duel)
	_endless(duel)
	crash()
	check(board.modal and board._medal == 1 and board._progress == 32, "Shot down in the end: %d" % board._progress)
	key(KEY_RIGHT) # Results: Free flight.
	key(KEY_LEFT)
	key(KEY_ENTER)
	check(not board.modal and ops.progress() == 0 and field.total() == 4 and duel.wave == 1, "Retry")
	board.skill = 2
	game.start(game.route, game.FLYING, ops.id)
	check(field.targets.all(func(b): return b.level.title == "Aces"), "A new choice applies on retry")
	clear_wave(duel)
	check(ops.bests[board.DUEL] == 3, "Aces earn gold")
	ops.bests.fill(0)
	ops.load_medals()
	check(ops.bests[board.DUEL] == 3 and ops.bests.size() == board.TITLES.size(), "The medal survives a reload")
	_entries(duel)
	for file in DirAccess.get_files_at(ops.folder):
		DirAccess.remove_absolute(ops.folder.path_join(file))
	_records(duel)
	_unlimited(duel)
	board.skill = 2
	_fired_upon(duel)
	_countermeasures(duel)
	_warnings(duel)
	_loadout(duel)
	key(KEY_ESCAPE)
	game.start(game.RANGE, game.FLYING)
	check(field.total() == 22 and not field.targets.any(func(t): return t is Bandit), "The range is back")
	game.start(0, game.FLYING)
	check(not field.visible, "Free flight is peaceful")
	key(KEY_X)
	check(game.cinema.tracking and duel.decoys.salvos.is_empty(), "X is the spotting camera again")
	key(KEY_X)
	key(KEY_X)
	check(game.cannon.stock.is_empty(), "And nothing is counted")
	for file in DirAccess.get_files_at(ops.folder):
		DirAccess.remove_absolute(ops.folder.path_join(file))
	DirAccess.remove_absolute(ops.folder)
	print("Dogfight: ", "FAILED" if failed else "OK")
	quit(int(failed))
