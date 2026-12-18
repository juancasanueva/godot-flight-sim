extends "res://tests/lighting.gd"

var panel

func sample(km := 10, radar := true, powered := true, clearance := 300.0) -> void:
	panel.sync_systems(game, powered, radar, km)
	panel.update_flight(game.plane, clearance, false)

func test() -> void:
	screen.size = Vector2i(1600, 900)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_process(false)
	game.set_physics_process(false)
	panel = game.panel.panel
	if not panel.has_method("sync_systems"):
		push_error("Missing cockpit radar, chart and annunciators")
		quit(1)
		return
	var nav = panel.avionics
	game.start(10, game.FLYING)
	game.plane.spawn(Vector3(0, 320, 0), 90)
	var jet = game.life.flights.get_child(0)
	jet.position = Vector3(6000, 500, 0)
	game.life.flights.get_child(1).hide()
	game.airport.coastal.hide()
	for helicopter in game.life.helicopters:
		helicopter.hide()
	var rotor = game.life.helicopters[0]
	rotor.show()
	rotor.position = Vector3(500, 200, -2500)
	game.formation.wingmen.join(game)
	sample()
	check(nav.traffic[0].is_equal_approx(Vector2.UP * nav.RADIUS * .6), "East is ahead")
	check(nav.escorts.size() == 2 and nav.targets.is_empty(), "Formation outside training")
	var sweep: float = nav.sweep
	var coast: Vector2 = nav.surface.position
	game.clock += .5
	game.plane.yaw = 0
	sample()
	check(nav.traffic[0].is_equal_approx(Vector2.RIGHT * nav.RADIUS * .6), "East is right")
	check(nav.sweep != sweep and nav.surface.position == coast, "Sweep moves; chart stays north-up")
	game.plane.position.x += 500
	game.book.gate = 1
	sample()
	check(nav.surface.position.x < coast.x and nav.route[0] == Vector2(2820, -520),
		"Map pans under aircraft and advances to next gate")
	sample(5)
	check(nav.traffic == PackedVector2Array([Vector2.UP * nav.RADIUS * .5]),
		"Only the nearby helicopter remains at five km")
	sample(5, false)
	check(nav.visible and nav.traffic.is_empty() and nav.escorts.is_empty(), "Radar standby keeps map")
	sample(5, true, false)
	check(not nav.visible and nav.traffic.is_empty(), "Power loss blanks both displays")

	game.start(game.RANGE, game.FLYING)
	game.cannon.cycle_weapon()
	game._process(0)
	game.plane.pitch = -.4
	sample(40, true, true, 55)
	var field = game.cannon.training
	check(nav.targets.size() == field.total() and nav.selected == 0, "Training lock follows sight")
	check(nav.armed and panel.low and panel.sink_warning, "Live arm, low altitude and sink alarms")
	field.targets[0].destroyed = 0.0
	game.plane.pitch = 0
	sample(40)
	check(not nav.targets.has(0) and nav.selected == -1, "Lost contact cannot stay selected")
	check(not panel.sink_warning and not panel.low, "Warnings clear in level flight")
	game.start(game.RECOVERY, game.FLYING)
	sample()
	check(nav.targets.is_empty() and not nav.armed and nav.route.size() == 1, "Carrier guidance")
	game.start(6, game.FLYING)
	sample()
	check(nav.guidance == "SFO %03d°" % panel.heading, "Runway bearing matches approach heading")
	await process_frame
	print("Cockpit avionics: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
