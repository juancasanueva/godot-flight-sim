extends "res://tests/destinations.gd"


func test() -> void:
	change_scene_to_file("res://flight/destinations/cape.tscn")
	await scene_changed
	var game = current_scene
	game.start(4)
	var detailed := func() -> bool:
		var tiles: Array = game.bay._resident.values()
		return (tiles.any(func(entry): return entry[0].has_node("Trees"))
			and tiles.any(func(entry): return entry[0].mesh.get_surface_count() > 0))
	await wait_until(detailed)
	check(detailed.call() and game.bay._survey.size() == 576, "Downtown detail")
	check(game.harbor.routes.size() > 0, "Shipping lanes")
	for lane in game.harbor.routes:
		var p: Vector3 = lane.sample(20).origin
		check(p.distance_to(lane.sample(40).origin) > 50 and game.bay.height_at(p.x, p.z) == 0, "Ship at sea")
	for site in 4:
		game.start(game.REGIONAL + site * 2)
		game.airport.set_hour(12)
		var jets = game.airport._details[site]._flights
		var airborne := false
		var grounded := false
		for sec in range(0, 600, 5):
			game.airport.set_hour(12 + sec / 3600.0)
			for jet in jets:
				if jet.is_visible_in_tree():
					airborne = airborne or jet.global_position.y > 60
					grounded = grounded or jet.global_position.y < 10
		check(airborne and grounded, "Flights at " + game.runway.code)
		print(game.runway.code, " jets: ", jets.size())
	print("Cape activity: ", "FAILED" if failed else "OK")
	quit(int(failed))
