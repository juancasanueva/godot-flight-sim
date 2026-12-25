extends SceneTree

var failed := false

func _initialize() -> void:
	call_deferred("test")

func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)

func click(at: Vector2) -> void:
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = at
		event.pressed = down
		root.push_input(event, true)

func key(code: Key) -> void:
	for down in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.pressed = down
		root.push_input(event, true)

func wait_for_scene(path: String) -> bool:
	for frame in 10:
		await process_frame
		if current_scene and current_scene.scene_file_path == path:
			return true
	return false

# Tiles of a city are built on other threads, so a count of frames says nothing about them.
func wait_until(done: Callable, seconds := 20.0) -> void:
	var limit := Time.get_ticks_msec() + int(seconds * 1000)
	while not done.call() and Time.get_ticks_msec() < limit:
		await process_frame

func test() -> void:
	var start: String = ProjectSettings.get_setting("application/run/main_scene")
	if start == "res://flight.tscn":
		push_error("Expected city selection before the flight scene")
		quit(1)
		return
	change_scene_to_file(start)
	await scene_changed
	var picker = current_scene
	var cities = picker.get_node("Cities/List")
	check(cities.get_child_count() == 5, "All five cities are playable")
	await process_frame
	var view: Rect2 = picker.cities.get_global_rect()
	check(cities.get_children().filter(func(card): return view.encloses(card.get_global_rect())).size() == 3,
			"Three cards show, the rest scroll")
	var sf: Button = cities.get_child(0)
	check(sf.text == "San Francisco" and sf.button_pressed, "SF is listed and selected")
	# A locked field, as while a city loads, has a style of its own.
	var locked: StyleBoxFlat = picker.search.get_theme_stylebox("read_only") as StyleBoxFlat
	var open: StyleBoxFlat = picker.search.get_theme_stylebox("normal")
	check(locked and locked.bg_color == open.bg_color and locked.border_color == open.border_color
			and locked.content_margin_left == open.content_margin_left, "The search field keeps its look while a city loads")
	for index in [JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_UP, 22, 21]: # The last two, a POV hat apart from the buttons.
		var hat := InputEventJoypadButton.new()
		hat.button_index = index as JoyButton
		hat.pressed = true
		root.push_input(hat, true)
		check(sf.button_pressed == (index in [JOY_BUTTON_DPAD_UP, 21]), "A hat steps through the cities: %d" % index)
	var globe = picker.get_node("Globe")
	var pin: Vector2 = globe.project(0)
	check(Rect2(Vector2.ZERO, globe.size).has_point(pin), "Selected marker is visible")
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = globe.get_rect().get_center()
	root.push_input(press, true)
	var drag := InputEventMouseMotion.new()
	drag.button_mask = MOUSE_BUTTON_MASK_LEFT
	drag.position = press.position + Vector2(180, 0)
	drag.relative = Vector2(180, 0)
	root.push_input(drag, true)
	press.pressed = false
	press.position = drag.position
	root.push_input(press, true)
	check(globe.project(0).x > pin.x + 50, "Drag rotates the globe and marker together")
	click(globe.global_position + globe.project(0))
	await create_timer(0.7).timeout
	check(pin.distance_to(globe.project(0)) < 2, "Clicking the marker returns to SF")
	var wheel := InputEventMouseButton.new()
	wheel.position = globe.get_rect().get_center()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	wheel.pressed = true
	root.push_input(wheel, true)
	wheel.pressed = false
	root.push_input(wheel, true)
	check(globe.zoom > 1, "Scrolling over the globe zooms in")
	globe._turn(Vector2(1, 0))
	check(not globe.project(0).is_finite(), "The marker is hidden on the far side")
	click(sf.get_global_rect().get_center())
	await create_timer(0.7).timeout
	check(sf.button_pressed and globe.project(0).is_finite(), "The city list brings SF back into view")
	click(picker.get_node("Continue").get_global_rect().get_center())
	for pause_first in [false, true]:
		if not await wait_for_scene("res://flight.tscn"):
			check(false, "Continue opens the flight")
			break
		check(current_scene.state == current_scene.READY, "Each visit starts at READY")
		var back: Vector2 = current_scene.hud.city_rect.get_center()
		if pause_first:
			key(KEY_SPACE)
			click(back)
			check(current_scene.state == current_scene.FLYING, "Flight clicks do not leave the city")
			key(KEY_ESCAPE)
			check(current_scene.state == current_scene.PAUSED, "Escape still pauses")
		click(back)
		if not await wait_for_scene(start):
			check(false, "Change city returns to the globe from start and pause")
			break
		check(Input.mouse_mode == Input.MOUSE_MODE_VISIBLE, "Picker has a visible pointer")
		if not pause_first:
			key(KEY_ENTER)
	quit(int(failed))
