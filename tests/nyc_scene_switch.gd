extends "res://tests/destinations.gd"

func test() -> void:
	change_scene_to_file("res://flight/destinations/picker.tscn")
	await scene_changed
	current_scene.globe.picked.emit(1)
	check(current_scene.selected == 1, "Globe selects New York")
	current_scene.launch.pressed.emit()
	await scene_changed
	var game = current_scene
	var city = game.bay
	check(game.nyc and not city.stream, "Default offline destination")
	game.chart.open()
	for i in game.CUSTOM:
		game.start(i)
		check(game.chart.hit(game.chart.pin(i)) == i, "Pin %d" % i)
		check(game.chart.hit(game.chart.row(i).get_center()) == i, "Route row %d" % i)
		check(game.plane.position.distance_to(game.chart.starts[i]) < 0.1, "Chart start %d" % i)
	game.chart._switch_page()
	for i in 10:
		var route = game.chart.hit(game.chart.row(i).get_center())
		check(route == game.chart.airport_routes[i], "Airport row %d" % i)
		game.chart.selected = route
		game.chart.launch()
		var site: int = i / 2
		var code: String = ["KJFK", "KLGA", "KEWR", "KNOP", "KTEB"][site]
		check(game.runway.code == code and game.runway.arrival == bool(i % 2), code)
		if i % 2 == 0:
			check_traffic(game.airport, site)
		check_runway(game, bool(i % 2))
		game.chart.open()
	game.chart.hide()
	game.start(1)
	await wait_until(func() -> bool: return not city._resident.is_empty())
	check(not city._resident.is_empty(), "Offline cells loaded")
	for layer in 3:
		check(city._survey.values().any(func(cell): return not cell[layer].is_empty()),
			"Offline buildings, roads and vegetation: layer %d" % layer)
	check(game.landmarks._traffic.instance_count > 0, "Bridge traffic")
	var ship = game.harbor.routes[0]
	var time = game.coast.elapsed
	game.weather.set_hour(0)
	game.sync_lights()
	await process_frame
	check(game.coast.elapsed > time, "Street animation")
	check(ship.sample(1).origin != ship.sample(0).origin, "Moving ships")
	check(game.landmarks._lights.visible, "Bridge lights at night")
	check_edges(city)
	# Depart mid-load, not just after the worker queue drains.
	game.start(7)
	city._process(0.01)
	click(game.hud.city_rect.get_center())
	await scene_changed
	check(not is_instance_valid(city), "NYC cleanup")
	current_scene.launch.pressed.emit()
	await scene_changed
	game = current_scene
	check(not game.nyc and game.book.home == "SFO" and game.start_name(0) == "Golden Gate", "SF restoration")
	game.start(5)
	check(game.runway.rolling and game.runway.code == "SFO", "SFO departure")
	print("NYC scene switch: ", "FAILED" if failed else "OK")
	quit(int(failed))

func check_runway(game, arrival: bool) -> void:
	var runway = game.runway
	for j in 2900:
		var p = game.plane.position
		if game._contact(p) or p.y < game.bay.height_at(p.x, p.z) + 1.99:
			check(false, "%s obstacle at %s" % [runway.code, p])
			return
		if arrival:
			runway.step(game.plane, 1.0 / 60, Vector3.ZERO, -1)
			if runway.landed:
				break
		else:
			runway.step(game.plane, 1.0 / 60, Vector3.UP, 1)
			if not runway.rolling:
				break
	check(not runway.hard_contact and (runway.landed if arrival else not runway.rolling),
		"Unobstructed landing or takeoff at " + runway.code)

func check_traffic(airport, site: int) -> void:
	airport.set_hour(10)
	var flights = airport._details[site]._flights
	var positions := PackedVector3Array()
	for jet in flights:
		positions.append(jet.global_position)
	airport.set_hour(10.006)
	for i in flights.size():
		if flights[i].visible and positions[i].distance_to(flights[i].global_position) > 10:
			return
	check(false, "No moving traffic at airport %d" % site)

func check_edges(city) -> void:
	city.set_world_mode(1)
	for p in [Vector3(-22261, 0, 0), Vector3(29681, 0, 0), Vector3(0, 0, -22261), Vector3(0, 0, 22261)]:
		check(not city.stream.covered(p) and city.stream.covered(p * 0.999), "Boundary at %s" % p)
		city.stream.update(p, p, 1)
		for zoom in [12, 14]:
			check(city.stream._requests.has(city.stream.key_at(p, zoom)), "Outside data at zoom %d" % zoom)
	city.set_world_mode(0)
	check(not city.stream, "Return offline")
