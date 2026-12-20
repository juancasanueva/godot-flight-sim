extends "res://tests/nyc_scene_switch.gd"

const Paris := preload("res://scenery/paris/geo.gd")

func test() -> void:
	var start: String = ProjectSettings.get_setting("application/run/main_scene")
	change_scene_to_file(start)
	await scene_changed
	key(KEY_DOWN)
	key(KEY_DOWN)
	if current_scene.selected != 2 or current_scene.CITIES[2].name != "Paris":
		push_error("Paris missing from city selection")
		quit(1)
		return
	key(KEY_ENTER)
	if not await wait_for_scene("res://flight/destinations/paris.tscn"):
		push_error("Paris did not load")
		quit(1)
		return
	var game = current_scene
	var city = game.bay
	check(game.paris and not game.nyc and game.state == game.READY, "Paris ready")
	check(not city.stream and game.start_name(0) == "Eiffel Tower", "Offline Eiffel flyby")
	check(not game.bridge.visible and not game.carrier.visible, "No SF landmarks")
	check(game.life.wildfires.is_empty(), "No ambient wildfires in Paris")
	check(game.life.helicopters.size() == 3 and game.harbor.routes.size() == 10, "River activity")
	check(game.landmarks.get_child_count() > 0, "City landmarks")
	var cathedral := game.landmarks.find_child("NotreDame", true, false) as Node3D
	var hits := 0
	for x in range(-95, -65):
		for z in range(-20, 21):
			if city.contact(cathedral.to_global(Vector3(x, 12, z))):
				hits += 1
	check(hits == 0, "Notre-Dame west forecourt clear")
	var tip := Paris.world(2.321130, 48.865477, 0)
	tip.y = city.height_at(tip.x, tip.z) + 31
	check(not city.contact(tip) and not game.landmarks.contact(tip), "Clear above obelisk")
	for lane in game.harbor.routes:
		var period: float = 2 * (lane.straight + PI * lane.radius) / lane.speed
		for sample in 256:
			var p: Vector3 = lane.sample(period * sample / 256).origin
			check(city.height_at(p.x,p.z) == 0.0, "Boat on land at %s" % p)
	key(KEY_SPACE)
	await physics_frame
	key(KEY_M)
	var map = game.chart
	check(map.visible and map.starts.size() == game.CUSTOM, "Paris chart")
	for i in game.CUSTOM:
		check(map.MAP.has_point(map.pin(i)) and map.hit(map.pin(i)) == i, "Map pin %d" % i)
		for j in i:
			check(map.pin(i).distance_to(map.pin(j)) > 32, "Separate pins %d and %d" % [i,j])
	key(KEY_TAB)
	check(map.regional and map.airport_routes.size() == 6, "All airports")
	for i in 6:
		var code: String = ["LFPG","LFPO","LFPB"][i / 2]
		map.selected = map.hit(map.row(i).get_center())
		map.launch()
		check(game.runway.code == code and game.runway.arrival == bool(i % 2), "Playable " + code)
		check(Paris.BOUNDS.has_point(Vector2(game.plane.position.x,game.plane.position.z)), "Offline runway")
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
	game.start(0,game.FLYING)
	game.weather.set_hour(23.0)
	game.sync_lights()
	check(game.harbor.fleet.get_child(0).material_override.get_shader_parameter("night") == 1.0, "Night lights")
	key(KEY_I)
	await process_frame
	check(game.instruments and game.panel.visible, "Cockpit available")
	key(KEY_I)
	key(KEY_ESCAPE)
	await process_frame
	click(game.hud.city_rect.get_center())
	check(await wait_for_scene(start) and not is_instance_valid(city), "Paris cleanup")
	print("Paris flight: ", "FAILED" if failed else "OK")
	quit(int(failed))
