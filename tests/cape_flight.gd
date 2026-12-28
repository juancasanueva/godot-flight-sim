extends "res://tests/nyc_scene_switch.gd"

const Cape := preload("res://scenery/cape/geo.gd")

func test() -> void:
	var start: String = ProjectSettings.get_setting("application/run/main_scene")
	change_scene_to_file(start)
	await scene_changed
	for i in 4:
		key(KEY_DOWN)
	if current_scene.selected != 4 or current_scene.CITIES[4].name != "Cape Town":
		push_error("Cape missing from city selection")
		quit(1)
		return
	key(KEY_ENTER)
	if not await wait_for_scene("res://flight/destinations/cape.tscn"):
		push_error("Cape did not load")
		quit(1)
		return
	var game = current_scene
	var city = game.bay
	check(game.cape and not game.nyc and game.state == game.READY, "Cape ready")
	check(not city.stream and game.start_name(0) == "DHL Stadium", "Offline stadium flyby")
	check(not game.bridge.visible and not game.carrier.visible, "No SF landmarks")
	check(game.life.wildfires.is_empty(), "No ambient wildfires in Cape")
	check(game.life.helicopters.size() == 3 and game.harbor.routes.size() == 10, "Table Bay traffic")
	check(game.landmarks.find_child("DHLStadium", true, false) != null, "City landmarks")
	check(game.book.home == "FACT" and game.book.path == "user://cape-logbook", "Local logbook")
	for lane in game.harbor.routes:
		var period: float = 2 * (lane.straight + PI * lane.radius) / lane.speed
		for sample in 512:
			var p: Vector3 = lane.sample(period * sample / 512).origin
			if city.height_at(p.x,p.z) != 0.0 or game.landmarks.contact(p + Vector3.UP * 4):
				check(false, "Vessel %d obstruction at %s" % [game.harbor.routes.find(lane), Cape.lon_lat(Vector2(p.x,p.z))])
				break
	key(KEY_SPACE)
	await physics_frame
	key(KEY_M)
	var map = game.chart
	check(map.visible and map.starts.size() == game.CUSTOM, "Cape chart")
	for i in game.CUSTOM:
		check(map.MAP.has_point(map.pin(i)) and map.hit(map.pin(i)) == i, "Map pin %d" % i)
		for j in i:
			check(map.pin(i).distance_to(map.pin(j)) > 32, "Separate pins %d and %d" % [i,j])
	key(KEY_TAB)
	check(map.regional and map.airport_routes.size() == 8, "All airports")
	for i in 8:
		var code: String = ["FACT","FAYP","FAWF","FAYF"][i / 2]
		map.selected = map.hit(map.row(i).get_center())
		map.launch()
		check(game.runway.code == code and game.runway.arrival == bool(i % 2), "Playable " + code)
		check(Cape.BOUNDS.has_point(Vector2(game.plane.position.x,game.plane.position.z)), "Offline runway")
		if i % 2 == 0:
			check_traffic(game.airport,i / 2)
		check_runway(game,bool(i % 2))
		map.open()
	map.hide()
	for i in game.CUSTOM:
		game.start(i, game.FLYING)
		game._physics_process(.016)
		check(game.state == game.FLYING and not game.cannon.training.visible, "Safe local start %d" % i)
		if i in [10,11]:
			check(game.book.points().size() == 6, "Local sightseeing tour")
			var previous: Vector3 = game.plane.position
			for gate: Vector3 in game.book.points():
				for step in 65:
					var p := previous.lerp(gate, step / 64.0)
					if p.y <= city.height_at(p.x, p.z) + 35 or game._contact(p):
						check(false, "Tour %d obstructed at %s" % [i, p])
						break
				previous = gate
	game.start(0,game.FLYING)
	game.weather.set_weather(2)
	game.weather.set_hour(23.0)
	game.sync_lights()
	check(game.harbor.fleet.get_child(0).material_override.get_shader_parameter("night") == 1.0, "Night lights")
	check(game.weather.ocean.get_shader_parameter("storm") == 1.0, "Storm at sea")
	check(game.landmarks.get_node("BridgeLights").visible, "Night crossing")
	check(game.settings._region() == "Cape Town", "Local scenery settings")
	key(KEY_I)
	await process_frame
	check(game.instruments and game.panel.visible, "Cockpit available")
	key(KEY_I)
	key(KEY_ESCAPE)
	await process_frame
	click(game.hud.city_rect.get_center())
	check(await wait_for_scene(start) and not is_instance_valid(city), "Cape cleanup")
	print("Cape flight: ", "FAILED" if failed else "OK")
	quit(int(failed))
