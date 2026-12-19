extends "res://tests/controls.gd"


func test() -> void:
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	var installed: Array[String] = room.choices
	for width in [800, 929, 930, 1015, 1016, 1280, 1600]:
		screen.size = Vector2i(width, 720)
		await process_frame
		# Exercise every possible last-row length even without local models.
		room.choices = installed.slice(0, 0)
		for model in room.Aircraft.PATHS:
			room.choices.append(model)
			if room.choices.size() > 1:
				check_aircraft_selector(room)
	room.choices = installed
	for i in range(1, installed.size()):
		var upper: Rect2 = room._slot(i - 1)
		var lower: Rect2 = room._slot(i)
		if upper.position.y == lower.position.y:
			continue
		click(upper.end - Vector2.ONE)
		check(room.effects.trim.airframe == installed[i - 1], "Click last tab of a row")
		click(Vector2(lower.get_center().x, upper.end.y))
		check(room.effects.trim.airframe == installed[i - 1], "Ignore clicks between rows")
		key(KEY_RIGHT)
		check(room.effects.trim.airframe == installed[i], "Right moves onto next row")
		key(KEY_LEFT)
		check(room.effects.trim.airframe == installed[i - 1], "Left moves back to previous row")
		click(lower.position)
		check(room.effects.trim.airframe == installed[i], "Click first tab of next row")
	if installed.size() > 1:
		click(room._slot(0).get_center())
		key(KEY_LEFT)
		check(room.effects.trim.airframe == installed.back(), "Wrap to last aircraft")
		key(KEY_RIGHT)
		check(room.effects.trim.airframe == installed.front(), "Wrap to first aircraft")
	print("Aircraft selector: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
