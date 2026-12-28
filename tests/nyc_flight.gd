extends "res://tests/destinations.gd"

const Geo := preload("res://scenery/nyc/geo.gd")
const NYC := "res://flight/destinations/new_york.tscn"

func test() -> void:
	var start: String = ProjectSettings.get_setting("application/run/main_scene")
	change_scene_to_file(start)
	await scene_changed
	key(KEY_DOWN)
	if current_scene.selected != 1:
		push_error("New York missing from city selection")
		quit(1)
		return
	check(current_scene.CITIES[1].name == "New York", "New York on globe")
	key(KEY_ENTER)
	if not await wait_for_scene(NYC):
		push_error("New York did not load")
		quit(1)
		return
	var game = current_scene
	check(game.nyc and game.state == game.READY, "Ready to fly")
	check(game.weather.fair_air_density == game.weather.BASE_DENSITY, "Bay haze stays local to San Francisco")
	check(game.start_name(0) == "Statue of Liberty", "Liberty flyby")
	check(not game.bridge.visible and not game.carrier.visible, "No Golden Gate or carrier")
	check(game.life.helicopters.size() == 3 and game.harbor.routes.size() == 16, "Harbor activity")
	check(game.landmarks.get_child_count() > 0, "City landmarks")
	for lane in game.harbor.routes:
		var period: float = 2 * (lane.straight + PI * lane.radius) / lane.speed
		for sample in 128:
			var p: Vector3 = lane.sample(period * sample / 128).origin
			check(game.bay.height_at(p.x,p.z) == 0.0, "Ship routes stay in water")
	game.bay.set_world_mode(0)
	check(game.bay.stream == null, "Offline world")
	key(KEY_SPACE)
	await physics_frame
	key(KEY_M)
	var map = game.chart
	check(map.visible and map.starts.size() == game.CUSTOM, "Local starts")
	for i in map.starts.size():
		check(map.MAP.has_point(map.pin(i)), "Map pin %d lies within chart" % i)
		for j in i:
			check(map.pin(i).distance_to(map.pin(j)) > 32, "Separate pins %d and %d" % [i,j])
	key(KEY_TAB)
	check(map.regional and map.airport_routes.size() == 10, "Five airports, two starts each")
	for i in 5:
		var code: String = ["KJFK","KLGA","KEWR","KNOP","KTEB"][i]
		for j in 2:
			var id: int = map.airport_routes[i*2+j]
			check(game.start_name(id).begins_with(code), "Airport card")
			game.start(id,game.FLYING)
			check(game.runway.code == code and game.runway.arrival == bool(j), "Playable " + code)
			check(Geo.BOUNDS.has_point(Vector2(game.plane.position.x,game.plane.position.z)), "Offline runway")
	key(KEY_M)
	for i in game.CUSTOM:
		game.start(i, game.FLYING)
		game._physics_process(.016)
		check(game.state == game.FLYING and not game.cannon.training.visible, "No collisions or SF range on %d" % i)
		if i in [10,11]:
			check(game.book.points().size() == 6, "Local sightseeing tour")
	game.start(0, game.FLYING)
	game.weather.set_hour(23.0)
	game.sync_lights()
	check(game.harbor.freight.get_shader_parameter("night") == 1.0, "Night lighting")
	key(KEY_I)
	await process_frame
	check(game.instruments and game.panel.visible, "Cockpit available")
	key(KEY_I)
	key(KEY_ESCAPE)
	await process_frame
	click(game.hud.city_rect.get_center())
	check(await wait_for_scene(start), "New York returns to globe")
	print("NYC flight: ", "FAILED" if failed else "OK")
	quit(int(failed))
