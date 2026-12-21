extends SceneTree
## Exercise the same mounted flight across visibility, map and service changes.
## Run with an empty XDG_DATA_HOME to exercise the default offline mode.
const PICKER := "res://flight/destinations/picker.tscn"
var failed := false

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true

func press(key: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = key
	event.pressed = true
	root.push_input(event)
	event.pressed = false
	root.push_input(event)

func run() -> void:
	for choice in [2, 3, 1, 2, 0, 3, 2]:
		change_scene_to_file(PICKER)
		await scene_changed
		await process_frame
		for i in choice:
			press(KEY_DOWN)
		check(current_scene.selected == choice, "Destination keyboard selection")
		press(KEY_ENTER)
		await scene_changed
		var game = current_scene
		check(game.paris == (choice == 2) and game.nyc == (choice == 1), "Stale city")
		check(game.rio == (choice == 3), "Stale Rio destination")
		check(not game.bay.stream, "Initial offline flight")
		await process_frame
		if choice == 2:
			await exercise(game)
		else:
			check(game.start_name(0) != "Eiffel Tower", "Stale route")
			check(not game.weather.ocean.get_shader_parameter("river_fleet"), "Stale river")
			check(game.bridge.visible == (choice == 0), "Stale landmarks")
		game.bay.set_world_mode(1)
		check(game.bay.stream.source.french_ortho == (choice == 2), "Wrong imagery provider")
		check(game.bay.stream.source.sentinel_2016 == (choice == 3), "EOX only in Rio")
		game.start(1, game.FLYING)
		await process_frame
		game.bay.set_world_mode(2)
		check(game.bay.stream.source.online, "Online mode")
		game.bay.set_world_mode(0)
		check(not game.bay.stream, "Offline mode")
		print("Visit: ", game.start_name(0))
	quit(int(failed))

func exercise(game) -> void:
	check(game.flight_bounds.size == Vector2.ONE * 51496, "Bundled span")
	for model in ["Eiffel", "Triomphe", "Louvre", "NotreDame", "Flyover", "NeufSouth"]:
		check(game.landmarks.find_child(model, true, false).is_visible_in_tree(), model)
	game.weather.set_hour(12)
	game.start(0, game.FLYING)
	var start: Vector3 = game.plane.position
	var launch = game.harbor.fleet.get_child(0)
	var dock: Vector3 = launch.position
	for i in 500:
		if game.bay.find_child("Trees", true, false) and i >= 30:
			break
		await process_frame
	check(game.plane.position.distance_to(start) > 1, "Flight motion")
	check(launch.position.distance_to(dock) > 0.1, "Seine motion")
	for label in ["Trees", "Traffic", "Streetlights"]:
		check(game.bay.find_child(label, true, false) != null, label)
	var lights = game.landmarks.get_node("BridgeLights")
	check(not lights.visible, "Daylight")
	game.start(9, game.FLYING)
	check(game.weather.rain.visible and game.runway.arrival, "Rain at dusk")
	game.weather.set_weather(2)
	game.weather.set_hour(23.5)
	await process_frame
	check(lights.visible and game.weather.ocean.get_shader_parameter("storm") == 1.0, "Storm lighting")
	game.weather.set_hour(12)
	game.weather.set_weather(0)
	game.start(0)
	press(KEY_M)
	var chart = game.chart
	check(chart.visible, "Open chart")
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	var pixel: Vector2 = chart.project(Vector2(-19000, 19000))
	click.position = chart.offset() + pixel * chart.scale_factor()
	chart.handle(click)
	press(KEY_ENTER)
	check(game.route == game.CUSTOM and game.plane.position.distance_to(Vector3(-19000, game.plane.position.y, 19000)) < 1, "Custom start")
	for i in 3:
		game.start(game.REGIONAL + 2 * i, game.FLYING)
		await process_frame
		await process_frame
		var code: String = ["LFPG", "LFPO", "LFPB"][i]
		var traffic = game.airport.satellites[i].get_node("Details/Traffic")
		var pos: Vector3 = traffic.position
		for step in 4:
			await process_frame
		check(game.runway.code == code and traffic.is_visible_in_tree() and pos != traffic.position, "Moving aircraft: " + code)
