extends "res://tests/lighting.gd"

func click(point: Vector2) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = true
	event.position = point
	game._unhandled_input(event)

func check_aircraft_selector(room: Control) -> void:
	var rows := {}
	for i in room.choices.size():
		var slot: Rect2 = room._slot(i)
		check(slot.position.x >= 0 and slot.end.x <= room.size.x and slot.position.y >= 0,
			"Selector stays on screen")
		check(slot.end.y <= 63 or (slot.position.x >= 240 and slot.end.x <= room.size.x - 222),
			"Aircraft tabs clear both header corners")
		check(slot.end.y <= room.loadout.button(room.size).position.y, "Keep Loadout accessible")
		for j in i:
			check(not slot.intersects(room._slot(j)), "Aircraft tabs do not overlap")
		rows[slot.position.y] = rows.get(slot.position.y, 0) + 1
	var count: int = room.choices.size()
	check(rows.size() == mini(3, count), "Three aircraft rows when at least three are installed")
	var first := 0
	var previous := ceili(count / 3.0)
	for length in rows.values():
		check(length <= previous and length >= floori(count / 3.0),
			"Distribute spare aircraft across the upper rows")
		previous = length
		var edges: float = room._slot(first).position.x + room._slot(first + length - 1).end.x
		check(absf(edges - room.size.x) <= 1, "Each row is centered")
		first += length


func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	await shot("ready")
	key(KEY_F1)
	var guide = game.get("controls")
	if not guide or not guide.visible:
		push_error("F1 should open controls on the start screen")
		quit(1)
		return
	await shot("controls")
	check(guide.VIEWS.has(["I / Shift + I", "Cockpit / switch panel (5–8)"]),
		"F1 lists only in-flight switches for Shift+I")
	check(guide.routes.has(["Shift + 6", "SFO cold start • click or use 1–4"]),
		"F1 keeps startup switches separate")
	key(KEY_ESCAPE)
	check(not guide.visible and game.state == game.READY, "dismiss without starting")
	click(game.hud.controls_rect.get_center())
	check(guide.visible, "clickable controls shortcut")
	click(guide.close_rect().get_center())
	check(not guide.visible and game.state == game.READY, "close by mouse")
	key(KEY_SPACE)
	key(KEY_H)
	key(KEY_F1)
	var position: Vector3 = game.plane.position
	key(KEY_2)
	key(KEY_SPACE)
	game._physics_process(0.1)
	check(guide.visible and game.state == game.FLYING and game.route == 0 and game.plane.position == position, "block underlying flight and shortcuts")
	key(KEY_F1)
	game._physics_process(0.1)
	check(not guide.visible and not game.show_hud and game.plane.position != position, "return to flight with HUD hidden")
	key(KEY_H)
	key(KEY_ESCAPE)
	key(KEY_F1)
	key(KEY_ESCAPE)
	check(game.state == game.PAUSED, "keep pause")
	key(KEY_M)
	key(KEY_DOWN)
	key(KEY_F1)
	key(KEY_DOWN)
	key(KEY_ESCAPE)
	check(game.chart.visible and game.chart.selected == 1, "preserve map selection")
	key(KEY_ESCAPE)
	key(KEY_P)
	key(KEY_F1)
	key(KEY_ESCAPE)
	check(game.cinema.photo and not guide.visible, "return to photo mode")
	key(KEY_P)
	key(KEY_SPACE)
	for i in 100:
		game._physics_process(1.0/60)
	key(KEY_L)
	key(KEY_F1)
	var t: float = game.cinema.play_time
	game._process(0.1)
	key(KEY_ESCAPE)
	check(game.cinema.replay and game.cinema.play_time == t, "preserve replay position")
	print("Controls: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
