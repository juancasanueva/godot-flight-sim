extends "res://tests/controls.gd"


func test() -> void:
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	var installed: Array[String] = room.choices
	for width in [800, 929, 930, 1280, 1600]:
		screen.size = Vector2i(width, 720)
		await process_frame
		# Check both odd and even fleets even without local aircraft files.
		room.choices = installed.slice(0, 0)
		for model in room.Aircraft.PATHS:
			room.choices.append(model)
			if room.choices.size() > 1:
				check_aircraft_selector(room)
	room.choices = installed
	if installed.size() > 1:
		var second := ceili(installed.size() * .5)
		var upper: Rect2 = room._slot(second - 1)
		var lower: Rect2 = room._slot(second)
		click(upper.end - Vector2.ONE)
		check(room.effects.trim.airframe == installed[second - 1], "Click last tab of first row")
		click(Vector2(lower.get_center().x, upper.end.y))
		check(room.effects.trim.airframe == installed[second - 1], "Ignore clicks between rows")
		key(KEY_RIGHT)
		check(room.effects.trim.airframe == installed[second], "Right moves onto second row")
		key(KEY_LEFT)
		check(room.effects.trim.airframe == installed[second - 1], "Left moves back to first row")
		click(lower.position)
		check(room.effects.trim.airframe == installed[second], "Click first tab of second row")
		click(room._slot(0).get_center())
		key(KEY_LEFT)
		check(room.effects.trim.airframe == installed.back(), "Wrap to last aircraft")
		key(KEY_RIGHT)
		check(room.effects.trim.airframe == installed.front(), "Wrap to first aircraft")
	print("Aircraft selector: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
