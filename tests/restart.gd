extends "res://tests/lighting.gd"
## R throws the flight away, so in the middle of one the first press only asks.
var ops


# Presses R and tells whether the flight began again.
func again() -> bool:
	game.clock = 7.5
	key(KEY_R)
	return game.clock == 0


func forget() -> void:
	ops.question.at -= ops.question.PATIENCE


func test() -> void:
	root.add_child(screen)
	game = load("res://flight/destinations/paris.tscn").instantiate() # A city without a campaign.
	screen.add_child(game)
	game.set_process(false)
	game.set_physics_process(false)
	ops = game.missions
	if not ops.get("question"):
		check(false, "R does not ask")
		quit(1)
		return
	check(ops.campaign == null, "No campaign here")

	check(game.state == game.READY and again() and game.state == game.FLYING, "Nothing to lose before the start")
	check(not again() and game.state == game.FLYING, "In flight it asks")
	check(game.cinema.hint == "Press R again to restart the flight" and game.cinema.hint_time > 2, "And says so: %s" % game.cinema.hint)
	check(again(), "The second press does it")
	check(not again(), "The next flight asks anew")
	forget()
	check(not again(), "A question that has gone counts for nothing")
	key(KEY_R)

	for held in 3: # A key that stays down.
		var event := InputEventKey.new()
		event.keycode = KEY_R
		event.pressed = true
		event.echo = held > 0
		game.clock = 7.5
		game._unhandled_input(event)
	check(game.clock == 7.5, "Holding it is one press")
	forget()

	key(KEY_ESCAPE)
	check(game.state == game.PAUSED and not again() and game.state == game.PAUSED, "Also in a pause")
	check(again() and game.state == game.FLYING, "And from there")

	game.state = game.CRASH
	check(again(), "Not after a crash")
	game.state = game.LIMIT
	check(again(), "Nor outside the map")

	ops.launch(ops.Board.DUEL)
	key(KEY_4)
	check(ops.id < 0, "The other keys do as before")
	ops.launch(ops.Board.DUEL)
	check(not again() and ops.id == ops.Board.DUEL, "A mission asks")
	check(game.cinema.hint == "Press R again to restart the mission", "For a mission: %s" % game.cinema.hint)
	check(again() and ops.id == ops.Board.DUEL, "And begins again")

	# Another flight in between: the question was about the old one.
	check(not again(), "Asked")
	game.start(1, game.FLYING)
	check(not again(), "Not about this flight")
	forget()

	# The button of the stick for it.
	for press in 3: # The first one only plugs the stick in.
		for down in [true, false]:
			var button := InputEventJoypadButton.new()
			button.button_index = JOY_BUTTON_B
			button.pressed = down and press > 0
			game.clock = 7.5 if down else game.clock
			game._unhandled_input(button)
		game.pad.profile.buttons[JOY_BUTTON_B] = KEY_R
		check((game.clock == 0) == (press == 2), "Press %d of the button" % press)

	# With another key for it the question names that one.
	var settings = game.settings
	var keys: Array = settings.keys.duplicate()
	settings.assign(settings.ACTIONS.keys().find(KEY_R), KEY_K)
	key(KEY_K)
	check(settings.hints(game.cinema.hint) == "Press K again to restart the flight", "The key as it is bound: %s" % settings.hints(game.cinema.hint))
	settings.keys = keys
	forget()

	# In the cockpit, and without instruments, the HUD is away.
	key(KEY_I)
	game._process(1.0 / 60)
	ops.notice._process(0)
	check(game.panel.visible and not game.hud.visible and not ops.notice.visible, "In the cockpit")
	key(KEY_R)
	ops.notice._process(0)
	check(ops.notice.visible and "Press R again" in ops.notice.text, "The question can be read there: %s" % ops.notice.text)
	forget()
	game.cinema.notice("Time lapse on")
	ops.notice._process(0)
	check(not ops.notice.visible, "But nothing else")
	key(KEY_H)
	key(KEY_R)
	ops.notice._process(0)
	check(ops.notice.visible, "Also without instruments")
	key(KEY_H)
	key(KEY_I)
	game._process(1.0 / 60)
	ops.notice._process(0)
	check(game.hud.visible and not ops.notice.visible, "Outside the HUD says it, once")
	print("Restart: ", "FAILED" if failed else "OK")
	quit(int(failed))
