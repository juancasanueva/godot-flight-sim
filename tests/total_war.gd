extends "res://tests/controls.gd"

const Field := preload("res://flight/gunnery/range.gd")

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var ops = game.missions
	var board = ops.board
	var field = game.cannon.training
	ops.folder = "user://test-war-%d" % Time.get_ticks_usec()
	ops.bests.fill(0)
	key(KEY_F3)
	key(KEY_UP)
	key(KEY_UP)
	if not board.TITLES.has("TOTAL WAR"):
		push_error("TOTAL WAR must be selectable on the mission board")
		quit(1)
		return
	await shot("briefing")
	key(KEY_ENTER)
	var planner = board.planner
	check(planner.visible and board.modal and ops.id == -1, "Plan before launch")
	var route := PackedVector2Array([Vector2(12600,11700),Vector2(6800,10900),Vector2(-3400,7000)])
	for p in route:
		click(planner.project(p))
	await shot("planning")
	check(planner.draft == route, "Map clicks in world coordinates")
	key(KEY_ESCAPE)
	check(not planner.visible and board.modal, "Back to briefing")
	key(KEY_ENTER)
	check(planner.draft.is_empty(), "Discard cancelled changes")
	for p in route:
		click(planner.project(p))
	key(KEY_ENTER)
	check(ops.id == 4 and not board.modal and game.route == game.RANGE, "Launch invasion")
	check(game.cannon.mode == game.cannon.Weapon.LONG and field.total() == 48, "Armed against 48 contacts")
	var counts := {Field.DRONE:0,Field.TANK:0,Field.SHIP:0}
	for target in field.targets:
		counts[target.kind] += 1
	check(counts == planner.totals, "Live forces match the planner")
	key(KEY_COMMA)
	key(KEY_PERIOD)
	check(game.formation.wingmen.jets.is_empty() and not game.cinema.tracking, "No wingmen in solo defense")
	game._physics_process(.01)
	await shot("defense")
	check(game.cannon.sight.tally == "" and board.get("remaining") == "AIR 16     LAND 24     SEA 08",
		"Live threat counts instead of the range tally")
	check(game.cannon.sight.targets._selection.label == "Su-35", "Fighter identified on sight")
	key(KEY_SPACE)
	for i in 200:
		game._physics_process(1.0/60)
	game._process(.01)
	check(board.get("remaining") == "AIR 15     LAND 24     SEA 08", "Destroyed fighters leave the tally")
	check(board._marker.x == route[0].x and board._marker.z == route[0].y, "First waypoint")
	key(KEY_F3)
	key(KEY_ENTER)
	var before: Vector3 = game.plane.position
	game._physics_process(.1)
	check(game.plane.position == before and planner.draft == route, "Planning freezes active flight")
	key(KEY_C)
	key(KEY_ESCAPE)
	key(KEY_ESCAPE)
	check(not board.modal and ops.route == route, "Resume without altering flight plan")
	for distance in [451,450]:
		game.plane.position = Vector3(route[0].x + distance, 4000, route[0].y)
		ops.advance(.01)
		ops.present()
		check(ops.leg == int(distance == 450) and board._marker.y >= 4000, "Horizontal capture radius")
	for i in range(1,route.size()):
		game.plane.position = Vector3(route[i].x, 1300, route[i].y)
		game._physics_process(.01)
		game._process(.01)
		check(ops.leg == i + 1, "Waypoint advances in order")
	check(board.waypoint.is_empty() and (board._marker == ops.invasion.marker()
		or game.cannon.sight.targets.locked >= 0), "Hostile guidance after final waypoint")
	key(KEY_R)
	check(ops.route == route and ops.leg == 0 and field.total() == 48, "Retry restores route and threats")
	game.cannon.rounds.elapsed = 720
	game._physics_process(.01)
	check(board.modal and board._medal == 0, "Invasion timeout fails")
	key(KEY_ENTER)
	check(planner.visible and planner.draft == route, "Replan from results")
	key(KEY_C)
	key(KEY_ENTER)
	check(ops.route.is_empty() and not board.modal, "No route required")
	# Resolve shots from nearby launch positions without flying the entire route.
	var gun = game.cannon
	for target in field.targets:
		if target.kind != Field.DRONE and gun.mode != gun.Weapon.MAVERICK:
			key(KEY_Z)
		var pose: Transform3D = target.pose(gun.rounds.elapsed)
		pose.origin += Vector3(0,500,1300)
		check(gun.missiles.launch(target,gun.rounds.elapsed,pose,gun.missile), "Missile accepted")
		gun.rounds.elapsed += 2.5
		gun.missiles.advance(gun.rounds,field)
		ops.advance(.01)
	check(ops.progress() == 48 and ops.bests[4] == 3, "All hostiles down wins medal")
	check(not board.modal and ops._guidance() == Vector3.INF, "Time to watch the last one go down, with nothing left to point at")
	gun.rounds.elapsed += 30
	ops.advance(.01)
	check(board.modal and board._medal == 3, "Then the debrief")
	check(FileAccess.get_file_as_string(ops.folder.path_join("total-war-3.medal")) == "total-war",
		"Victory medal persisted")
	await shot("victory")
	key(KEY_ESCAPE)
	game.start(game.RANGE, game.FLYING)
	check(ops.id == -1 and field.total() == 22, "Normal range restored")
	key(KEY_Z)
	game._process(.01)
	check(game.cannon.sight.tally == "RANGE   00 / 22", "Normal range tally restored")
	key(KEY_COMMA)
	check(not game.formation.wingmen.jets.is_empty(), "Wingmen available outside mission")
	for file in DirAccess.get_files_at(ops.folder):
		DirAccess.remove_absolute(ops.folder.path_join(file))
	DirAccess.remove_absolute(ops.folder)
	print("TOTAL WAR: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
