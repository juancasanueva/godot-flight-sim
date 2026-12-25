extends "res://tests/joystick.gd"
## The Joystick tab of the settings.

func click(point: Vector2) -> void:
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = down
		event.position = point
		game._unhandled_input(event)

func spot(rect: Rect2) -> Vector2:
	return game.settings.screen(rect).get_center()

func row(index: int) -> int:
	return game.settings.page.find_button(index)

func open_page() -> void:
	key(KEY_F2)
	click(spot(game.settings.tab_rect(2)))

func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	game.pad = TestPad.new()
	var menu = game.settings
	menu.path = "user://test-page-%s.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	var pad = game.pad
	var Functions = pad.Functions
	menu.device_changed(STICK, true)
	check(game.cinema.hint.contains("CH Fighterstick connected"), "Plugging in a stick says where to set it up: %s" % game.cinema.hint)
	open_page()
	var page = menu.page
	check(menu.visible and page.visible and not menu.keyboard, "Third tab of the settings")
	await shot("joystick_none")

	# Detection: the stick in use shows by name, and its buttons press nothing in the menu.
	tap(3)
	check(menu.visible and page.device == STICK, "The pause button does not close the page")
	check(page.layout.title == "CH Fighterstick", "The page names the stick: %s" % page.layout.title)
	check(page.focus == row(3), "A pressed button is chosen on the page")
	button(0, true)
	check(page.pressed[0] and page.focus == row(0), "It shows the button that is down")
	button(0, false)
	for index in game.pad.Layouts.FIGHTERSTICK.buttons:
		check(row(index) >= 0, "Every button has a place on the page: %d" % [index + 1])
	for i in page.rows.size():
		var box: Rect2 = page.rows[i].rect
		check(Rect2(40, 180, 1520, 560).encloses(box), "Inside the page: %s" % box)
		for j in i:
			check(not box.intersects(page.rows[j].rect), "Rows do not overlap: %d %d" % [i, j])
	turn(2, -.5)
	check(page.axes[2] == -.5, "The wheel shows its position")
	await shot("joystick")

	# Choose with a key.
	click(spot(page.rows[row(1)].rect))
	check(page.choosing, "Click a button to change it")
	await shot("joystick_choose")
	key(KEY_M)
	check(pad.profile_of(STICK).buttons[1] == KEY_M and not page.choosing, "Then press a key")
	# Or with the stick, Enter and the list.
	tap(16)
	check(page.focus == row(16), "A button that no card has gets a place as well")
	key(KEY_ENTER)
	check(page.choosing, "Enter opens the list")
	click(spot(page.choice_rect(Functions.CHAFF)))
	check(pad.profile_of(STICK).buttons[16] == Functions.CHAFF, "Pick a function by name")
	key(KEY_ENTER)
	key(KEY_ESCAPE)
	check(not page.choosing and menu.visible and pad.profile_of(STICK).buttons[16] == Functions.CHAFF, "Esc leaves it alone")
	key(KEY_ENTER)
	click(spot(page.choice_rect(Functions.NONE)))
	check(pad.profile_of(STICK).buttons[16] == Functions.NONE, "Or nothing at all")
	var places: Array = page._offers()
	for i in places.size():
		for j in i:
			check(not places[i].rect.intersects(places[j].rect), "Choices do not overlap: %s, %s" % [places[i].title, places[j].title])
	for group in Functions.GROUPS:
		for function in group[1]:
			check(page.PICKER.encloses(page.choice_rect(function)), "Everything is on the list: %s" % group[1][function])
	# A keyboard with changed keys means what it does, not what is printed on it.
	menu.assign(menu.ACTIONS.keys().find(KEY_T), KEY_G)
	tap(2)
	key(KEY_ENTER)
	key(KEY_G)
	check(pad.profile_of(STICK).buttons[2] == KEY_T, "Follow the pilot's own keyboard")
	key(KEY_ENTER)
	key(KEY_F9)
	check(page.choosing and menu.message != "", "A key that does nothing asks for another")
	key(KEY_ESCAPE)

	# Axes.
	var wheel: int = page.find_axis(2)
	click(spot(page.reverse_rect(wheel)))
	check(pad.profile_of(STICK).axes[2] == [pad.Layouts.Axis.LEVER, true], "Reverse the wheel")
	click(spot(page.next_rect(wheel)))
	check(pad.profile_of(STICK).axes[2][0] == pad.Layouts.Axis.MORE, "Another job for an axis")
	key(KEY_LEFT)
	check(pad.profile_of(STICK).axes[2][0] == pad.Layouts.Axis.LEVER, "Back with the arrow keys")

	# Cancel, apply, reset.
	key(KEY_ESCAPE)
	check(not menu.visible and pad.chosen.is_empty(), "Cancel restores the stick")
	open_page()
	tap(1)
	key(KEY_ENTER)
	key(KEY_P)
	click(menu.apply_rect().get_center())
	check(not menu.visible and FileAccess.get_file_as_string(menu.path).contains("FIGHTERSTICK"), "Apply saves it")
	pad.chosen.clear()
	menu.restore()
	check(pad.profile_of(STICK).buttons[1] == KEY_P, "For the next time")
	game.start(0, game.FLYING)
	tap(1)
	check(game.cinema.photo, "And the button does it")
	tap(1)
	# What happened while the page was closed.
	open_page()
	button(0, true)
	key(KEY_ESCAPE)
	button(0, false)
	turn(2, 1)
	open_page()
	check(not page.pressed.get(0, false) and page.axes[2] == 1, "The page opens with the stick as it is now")
	click(spot(menu.RESET))
	check(pad.chosen.is_empty() and menu.values == menu.DEFAULTS, "Reset gives the stick its first layout back")

	# Other controllers.
	tap(JOY_BUTTON_A, PAD)
	check(page.device == PAD and page.layout.title == "Gamepad", "Pick up the gamepad and the page shows it")
	for i in page.rows.size():
		check(Rect2(40, 180, 1520, 560).encloses(page.rows[i].rect), "The gamepad fits the page")
	await shot("joystick_gamepad")
	tap(4, UNKNOWN)
	check(page.layout.title == "Joystick" and row(4) >= 0, "And a stick nobody knows")
	await shot("joystick_unknown")
	pad.connection(UNKNOWN, false)
	menu.device_changed(UNKNOWN, false)
	check(page.device != UNKNOWN and menu.visible, "Unplugging it leaves the page open")
	key(KEY_TAB)
	check(not page.visible and not menu.keyboard, "Tab goes on to the first panel")
	key(KEY_ESCAPE)
	DirAccess.remove_absolute(menu.path)
	quit(int(failed))
