extends "res://tests/destinations.gd"

const Cape := preload("res://scenery/cape/geo.gd")


func test() -> void:
	change_scene_to_file("res://flight/destinations/picker.tscn")
	await scene_changed
	key(KEY_UP)
	await create_timer(.8).timeout
	var picker = current_scene
	check(picker.selected == 4 and picker.globe.project(4).is_finite(), "Wrap to Cape Town")
	click(picker.globe.global_position + picker.globe.project(4))
	click(picker.launch.get_global_rect().get_center())
	await scene_changed
	var game = current_scene
	check(game.cape and not game.bay.stream, "Cape Town starts offline")
	game.chart.open()
	var chart = game.chart
	var point := Cape.project(18.63, -33.895)
	for target in [point, Vector2(Cape.BOUNDS.end.x + 500, point.y)]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = true
		event.position = chart.offset() + chart.project(target) * chart.scale_factor()
		chart.handle(event)
		check(chart.selected == game.CUSTOM, "Custom start remains selected")
		check(Vector2(chart.custom.x, chart.custom.z).distance_to(point) < .1, "Reject chart margin")
	chart.launch()
	var aim := Cape.project(18.403, -33.9574)
	var nose: Vector3 = -game.plane.attitude().z
	check(Vector2(nose.x, nose.z).dot(point.direction_to(aim)) > .999, "Fly toward Table Mountain")
	check(game.plane.position.y > game.bay.height_at(point.x, point.y) + 640, "Terrain clearance")
	var low := INF
	for step in range(1320):
		game.airport.set_hour(10 + (230 + step * .25) / 3600.0)
		var jet = game.airport.coastal
		check(jet.visible, "Day service")
		var pos: Vector3 = jet.position
		low = minf(low, pos.y - game.bay.height_at(pos.x, pos.z))
	check(low > 100, "Daytime commuter crosses the ridge")
	print("Commuter minimum clearance: ", low)
	game.start(1)
	var art = game.landmarks
	art.seek(0)
	var a: Vector3 = art._cabins[0].global_position
	var b: Vector3 = art._cabins[1].global_position
	art.seek(150)
	check(absf(a.y - b.y) > 400, "Cableway spans mountain")
	check(art._cabins[0].global_position.distance_to(b) < 15, "Cabin descends")
	check(art._cabins[1].global_position.distance_to(a) < 15, "Cabin ascends")
	game.start(4)
	await wait_until(func() -> bool: return not game.bay._resident.is_empty())
	check(art._traffic.instance_count > 0 and not game.bay._resident.is_empty(), "Foreshore traffic and districts")
	game.weather.set_hour(23)
	game.weather.set_weather(2)
	game.sync_lights()
	check(art._lights.visible and game.weather.ocean.get_shader_parameter("storm") == 1, "Storm and lighting")
	check(not game.airport.coastal.visible, "No night commuter")
	game.bay.set_world_mode(1)
	var stream = game.bay.stream
	for corner in [Vector3(1,0,1), Vector3(-1,0,1), Vector3(-1,0,-1), Vector3(1,0,-1)]:
		var inside: Vector3 = corner * 24350
		var outside: Vector3 = corner * 24352
		check(stream.covered(inside) and not stream.covered(outside), "Offline corner")
		stream.update(outside, outside, 1)
		for z in [12,14]:
			check(stream._requests.has(stream.key_at(outside, z)), "Cache at corner")
	game.bay.set_world_mode(0)
	check(not game.bay.stream, "Disable streaming")
	click(game.hud.city_rect.get_center())
	await scene_changed
	check(not is_instance_valid(game) and current_scene.selected == 0, "Change city")
	print("Cape navigation: ", "FAILED" if failed else "OK")
	quit(int(failed))
