extends "res://tests/controls.gd"
## Leaving the jet: the handle, the seat, the parachute, the empty aircraft and the result.
const DT := 1.0 / 60


func fly(seconds: float) -> void:
	for i in roundi(seconds * 60):
		game._physics_process(DT)


func hold(code: Key, down: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func eject() -> void:
	hold(KEY_BACKSPACE, true)
	fly(1.1)
	hold(KEY_BACKSPACE, false)


func _descent(Escape: GDScript) -> void:
	var escape = Escape.new()
	root.add_child(escape)
	var level := func(_p: Vector3) -> float: return 40.0
	var clear := func(_p: Vector3) -> bool: return false
	var wind := Vector3(4, 0, 0)
	var start := Vector3(0, 900, 0)
	escape.launch(Transform3D(Basis.IDENTITY, start), Vector3(0, 0, -200), 10.0, level, clear, wind)
	check(escape.start == 10.0 and escape.landed < INF, "A flight with an end")
	var top := -INF
	for i in 60:
		top = maxf(top, escape.pose(10 + i * .05).origin.y)
	check(top > 918 and top < 990, "The rocket clears the tail: %s m" % (top - 900))
	check(escape.opening(10.5) == 0 and escape.opening(10 + 6) == 1, "The canopy opens on the way")
	var a: Vector3 = escape.pose(30).origin
	var b: Vector3 = escape.pose(31).origin
	check(a.y - b.y > 4.5 and a.y - b.y < 8, "Then a gentle descent: %s m/s" % (a.y - b.y))
	check(absf(b.x - a.x - 4) < .6, "Drifting with the wind")
	check(escape.pose(30).basis.y.dot(Vector3.UP) > .9, "Upright under the canopy")
	check(is_equal_approx(escape.pose(escape.landed + 20).origin.y, escape.pose(escape.landed).origin.y), "Rests where it lands")
	check(absf(escape.pose(escape.landed).origin.y - 40 - Escape.LEGS) < .3, "On the ground")
	for i in 40:
		var t := 10 + i * .1
		check(escape.pose(t).origin.distance_to(escape.pose(t + .1).origin) < 30, "Without jumps")
	escape.seek(9.9)
	check(not escape.visible, "Nobody before the handle is pulled")
	escape.seek(10.6)
	check(escape.visible and escape.seat.visible and not escape.parachute.visible, "In the seat")
	var shown: Transform3D = escape.pilot.global_transform
	escape.seek(20)
	check(escape.parachute.visible and escape.hanging.visible and not escape.seated.visible, "Under the parachute")
	check(not escape.seat.visible or escape.seat.position.distance_to(escape.pilot.position) > 20, "The seat falls away")
	escape.seek(10.6)
	check(escape.pilot.global_transform.is_equal_approx(shown), "Any moment looks the same twice")
	var low = Escape.new()
	root.add_child(low)
	low.launch(Transform3D(Basis.IDENTITY, Vector3(0, 42, 0)), Vector3.ZERO, 0.0, level, clear, Vector3.ZERO)
	check(low.opening(low.landed) == 1, "From a parked jet there is still time to open")
	escape.free()
	low.free()


func _free_flight() -> void:
	game.start(0, game.FLYING)
	var out = game.ejection
	fly(.5)
	hold(KEY_BACKSPACE, true)
	fly(.6)
	hold(KEY_BACKSPACE, false)
	fly(.5)
	hold(KEY_BACKSPACE, true)
	fly(.6)
	check(game.state == game.FLYING and not out.active, "Only a full second pulls the handle")
	hold(KEY_BACKSPACE, false)
	fly(.1)
	var trim = game.effects.trim
	eject()
	check(out.active and game.state == game.CRASH, "Out of the jet")
	fly(.3)
	game._process(DT)
	check(game.jet.visible and not trim.pilot.visible, "The jet flies on with an empty seat")
	check(not game.impact.visible, "Nothing has exploded")
	var frame: Vector3 = game.jet.position
	var sortie: float = game.cannon.rounds.elapsed
	fly(3)
	game._process(DT)
	check(game.jet.position.distance_to(frame) > 150 and game.cannon.rounds.elapsed > sortie + 2.9, "Time goes on")
	var pilot: Transform3D = out.escapes[0].pose(game.cannon.rounds.elapsed)
	check(game.camera.position.distance_to(pilot.origin) < 40, "The camera stays with the pilot")
	check(out.escapes[0].opening(game.cannon.rounds.elapsed) > 0, "Under a parachute")
	for i in 90:
		if out.wreck < INF:
			break
		fly(1)
	check(out.wreck < INF and game.impact.visible, "The empty jet hits the ground")
	game._process(DT)
	check(not game.jet.visible, "And is gone")
	check(game.hud.visible and out.title(game.sortie_time()) != "", "Then the retry overlay: %s" % out.title(game.sortie_time()))
	# The replay contains the whole escape.
	var end: float = game.cannon.rounds.elapsed
	key(KEY_L)
	game.cinema.seek(game.cinema.duration() - 1)
	game._process(0)
	check(game.cinema.replay and out.escapes[0].visible, "Replay shows the pilot")
	check(game.jet.visible == (end - 1 < out.wreck), "And the jet only while it exists")
	key(KEY_L)
	key(KEY_R)
	game._process(0)
	check(game.state == game.FLYING and not out.active and game.jet.visible and trim.pilot.visible, "Retry in a complete jet")
	check(out.escapes.all(func(e): return not e.visible), "With nobody outside")
	fly(1)
	eject()
	fly(1)
	key(KEY_L)
	game.cinema.seek(0)
	game._process(0)
	check(trim.pilot.visible and not out.escapes[0].visible, "Before the handle the pilot is in the jet")
	key(KEY_L)
	game._process(0)
	check(not trim.pilot.visible and out.escapes[0].visible, "Back to the parachute")
	key(KEY_P)
	game._process(0)
	check(game.jet.visible and game.camera.position.distance_to(out.escapes[0].pose(game.cannon.rounds.elapsed).origin) < 40,
		"Photo mode looks at the pilot")
	key(KEY_P)


func _on_the_runway() -> void:
	game.start(5, game.FLYING)
	fly(.2)
	eject()
	fly(4)
	var out = game.ejection
	check(out.active and out.wreck == INF, "A parked jet stays in one piece")
	check(out.escapes[0].opening(game.cannon.rounds.elapsed) == 1, "Zero-zero seat")
	fly(12)
	check(out.title(game.sortie_time()) == "Landed safely", "Down: %s" % out.title(game.sortie_time()))


func _dogfight() -> void:
	var ops = game.missions
	ops.folder = "user://test-medals-%d" % Time.get_ticks_usec()
	ops.bests.fill(0)
	ops.duel.seed = 8
	ops.launch(ops.board.DUEL)
	var duel = ops.duel
	fly(1)
	var bandit = duel.bandits[0]
	var aboard = bandit.get_node_or_null("Pilot") # Only with the local model.
	game._process(0)
	check(not aboard or aboard.visible, "The enemy has a pilot")
	for i in bandit.armor:
		game.cannon.training.strike(0, game.cannon.rounds.elapsed)
	fly(4)
	var escape = duel.escapes[0]
	check(escape.start > bandit.destroyed and escape.start < bandit.destroyed + 2, "The enemy pilot gets out")
	game._process(0)
	check(escape.visible and not duel.escapes[1].visible, "Only that one")
	check(not aboard or not aboard.visible and duel.bandits[1].get_node("Pilot").visible, "And leaves an empty seat")
	check(escape.pose(escape.start).origin.distance_to(bandit.pose(escape.start).origin) < 5, "From the cockpit")
	duel.hull.hit(100, game.cannon.rounds.elapsed)
	fly(1)
	eject()
	check(game.ejection.active, "A lost jet can be left")
	fly(2)
	game._process(DT)
	check(not ops.board.modal, "The debrief waits for the parachute")
	fly(6)
	game._process(DT)
	check(ops.board.modal and ops.board._reason == "Ejected safely" and ops.board._medal == 0, "Debrief: %s" % ops.board._reason)
	check(game.ejection.wreck < INF, "The burning jet has blown up")
	ops.launch(ops.board.DUEL)
	game._process(0)
	check(duel.escapes.all(func(e): return not e.visible) and not game.ejection.active, "Retry clears the sky")
	DirAccess.remove_absolute(ops.folder)


func test() -> void:
	screen.size = Vector2i(1280, 720)
	root.add_child(screen)
	if not ResourceLoader.exists("res://flight/ejection/escape.gd"):
		check(false, "No way out of the jet")
		quit(1)
		return
	_descent(load("res://flight/ejection/escape.gd"))
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	check(game.controls.FLIGHT.any(func(row): return row[0].contains("Backspace")), "F1 lists the handle")
	_free_flight()
	_on_the_runway()
	_dogfight()
	print("Ejection: ", "FAILED" if failed else "OK")
	quit(int(failed))
