extends "res://tests/gunnery.gd"
## The CH Fighterstick as Godot reports it: 19 buttons, and the POV hat at 21-24 once mapped.

const STICK := 3
const PAD := 1
const UNKNOWN := 5
const POV := [21, 22, 23, 24] # Up, down, left, right.

class TestPad extends "res://flight/pilot/controller.gd":
	var names := {STICK: "PRODUCTS CH FIGHTERSTICK USB", PAD: "Xbox Wireless Controller", UNKNOWN: "Generic Flight Stick"}
	func joy_name(id: int) -> String:
		return names.get(id, "")
	func is_gamepad(id: int) -> bool:
		return id != UNKNOWN

func button(index: int, down: bool, device := STICK) -> void:
	var event := InputEventJoypadButton.new()
	event.device = device
	event.button_index = index as JoyButton
	event.pressed = down
	screen.push_input(event, true)

func tap(index: int, device := STICK) -> void:
	button(index, true, device)
	button(index, false, device)

func turn(axis: int, value: float, device := STICK) -> void:
	var event := InputEventJoypadMotion.new()
	event.device = device
	event.axis = axis as JoyAxis
	event.axis_value = value
	screen.push_input(event, true)

func fly(seconds: float) -> void:
	for i in roundi(seconds * 60):
		game._physics_process(1.0 / 60)

func check_weapons() -> void:
	var gun = game.cannon.rounds
	tap(0)
	check(game.state == game.FLYING, "The trigger never pauses")
	tap(1)
	check(game.cannon.mode == game.cannon.Weapon.GUN and game.state == game.FLYING, "Button 2 arms the gun and restarts nothing")
	button(0, true)
	ticks(8)
	button(0, false)
	var shots: int = gun.count
	ticks(5)
	check(shots > 1 and gun.count == shots, "Hold the trigger for a burst")
	tap(3)
	check(game.state == game.PAUSED, "Button 4 pauses")
	tap(3)
	check(game.state == game.FLYING, "And resumes")
	button(0, true)
	ticks(3)
	game.pad.connection(STICK, false)
	shots = gun.count
	ticks(5)
	check(gun.count == shots, "Unplugging stops the fire")
	button(0, false)

	game.start(game.RANGE, game.FLYING)
	tap(1)
	tap(1)
	ticks(3)
	var before: int = game.cannon.sight.targets.locked
	tap(2)
	ticks(3)
	check(before >= 0 and game.cannon.sight.targets.locked != before, "Button 3 takes the next target: %d" % before)

func check_hats() -> void:
	game.start(0, game.FLYING)
	var looks := {POV[0]: Vector2.UP, POV[1]: Vector2.DOWN, POV[2]: Vector2.RIGHT, POV[3]: Vector2.LEFT}
	for index in looks:
		game.orbit = Vector2.ZERO
		button(index, true)
		game.move_camera(.1)
		button(index, false)
		check(game.orbit.dot(looks[index]) > .1, "The POV hat looks around: %d" % index)
	game.orbit = Vector2.ZERO
	for index in [11, 12, 13, 14]:
		button(index, true)
		game.move_camera(.1)
		button(index, false)
		check(game.orbit == Vector2.ZERO, "Buttons 12-15 are not the POV hat: %d" % index)
	check(game.cinema.tracking, "Right hat left is the flyby")
	game.start(0, game.FLYING)
	button(13, true)
	check(game.pad.stick().z > .9, "Side hat right turns the nose right")
	button(13, false)
	button(15, true)
	check(game.pad.stick().z < -.9, "Side hat left, left")
	button(15, false)
	check(game.pad.stick() == Vector3.ZERO, "Released")
	game.panel.select_aircraft("Falcon")
	game.instruments = true
	game.move_camera(0)
	tap(4)
	game.move_camera(1)
	game.move_camera(1)
	check(game.panel.reading, "Left hat up leans in to the instruments")
	tap(4)
	var radio: bool = game.radio.enabled
	var night: bool = game.panel.optics.goggles.visible
	tap(6)
	check(game.panel.optics.goggles.visible != night and game.radio.enabled == radio, "Left hat down is Shift + N: night vision, not the radio")
	tap(6)
	check(game.panel.optics.goggles.visible == night, "And again to leave it")

func check_lever() -> void:
	game.start(0, game.FLYING)
	var power: float = game.plane.throttle
	fly(.5)
	check(is_equal_approx(game.plane.throttle, power) and game.pad.stick().z == 0, "The wheel waits until it moves")
	turn(2, -1)
	check(game.pad.stick() == Vector3.ZERO, "The wheel is not the rudder")
	fly(3)
	check(game.plane.throttle == 1, "Wheel forward: full power, %.2f" % game.plane.throttle)
	turn(2, 0)
	fly(3)
	check(absf(game.plane.throttle - .5) < .02, "Half way: half power, %.2f" % game.plane.throttle)
	check(game.pad.power() == 0, "Between its stops it holds no key")
	turn(2, 1)
	fly(3)
	check(game.plane.throttle == 0, "Back: idle")
	check(game.pad.power() == -1, "The stop keeps braking, as S does")
	game.start(0, game.FLYING)
	power = game.plane.throttle
	fly(.5)
	check(is_equal_approx(game.plane.throttle, power), "A new flight keeps its power until the wheel moves again")
	turn(2, .9)
	fly(.5)
	check(game.plane.throttle < power, "Then it takes over")
	power = game.plane.throttle
	game.pad.release_lever()
	fly(.5)
	check(is_equal_approx(game.plane.throttle, power), "Keys take it back")
	# The stick reports 256 steps, so a slow turn is many events of less than one percent.
	turn(2, 0)
	game.pad.release_lever()
	for i in range(1, 129):
		turn(2, -i / 128.0)
	fly(3)
	check(game.plane.throttle == 1, "A slow turn counts as well: %.2f" % game.plane.throttle)
	game.start(0, game.FLYING)
	power = game.plane.throttle
	for i in 20:
		turn(2, -1.0 + (i % 2) / 128.0)
	fly(.5)
	check(is_equal_approx(game.plane.throttle, power), "A wheel that trembles does not")

## Its position keeps its meaning when the pilot changes what the wheel does.
func check_changed_lever() -> void:
	game.start(0, game.FLYING)
	turn(2, 0)
	turn(2, -1)
	fly(3)
	var mine: Dictionary = game.pad.profile_of(STICK)
	mine.axes[2] = [game.pad.Layouts.Axis.LEVER, true]
	game.pad.remember(STICK, mine)
	fly(3)
	check(game.plane.throttle == 0, "Reversed at full power: idle, %.2f" % game.plane.throttle)
	mine.axes[2] = [game.pad.Layouts.Axis.LEVER, false]
	game.pad.remember(STICK, mine)
	mine.axes[2] = [game.pad.Layouts.Axis.NONE, false]
	game.pad.remember(STICK, mine)
	game.plane.throttle = .3
	fly(1)
	turn(2, 0)
	fly(1)
	check(is_equal_approx(game.plane.throttle, .3), "Without a job it leaves the engine alone: %.2f" % game.plane.throttle)
	game.pad.forget(STICK)

## The wire holds the jet until the pilot asks for more, wherever the wheel stands.
func check_wire() -> void:
	var deck = game.deck
	for place in [-1.0, 0.0, .7, 1.0]:
		game.start(0, game.FLYING)
		turn(2, place * .5)
		turn(2, place)
		deck.reset()
		deck.arresting = true
		game.plane.speed = 0
		game.plane.throttle = 0
		fly(1)
		check(deck.landed, "In the wire with the wheel at %.1f" % place)
		for i in range(1, 129):
			turn(2, lerpf(place, 1, i / 128.0))
			fly(.02)
		check(deck.landed, "It stays there while the wheel goes back to idle from %.1f" % place)
		for i in range(1, 129):
			turn(2, lerpf(1, -1, i / 128.0))
		fly(.1)
		check(not deck.landed and deck.restrained, "Full power goes back to the catapult")

## Power cancels the landing assist, wherever it comes from; the idle stop starts it, as S does.
func check_assist() -> void:
	for route in [6, game.RECOVERY]:
		var field = game.deck if route == game.RECOVERY else game.runway
		game.start(route, game.FLYING)
		turn(2, 0)
		turn(2, 1)
		fly(.2)
		check(field.assist, "Idle starts the assist on route %d" % route)
		turn(2, .8)
		fly(.5)
		check(not field.assist, "Power cancels it on route %d" % route)
		turn(2, 1)
		fly(.2)
		turn(2, 0)
		turn(2, 1)
		fly(.2)
		check(field.assist, "And idle starts it again on route %d" % route)

func check_others() -> void:
	game.start(0, game.FLYING)
	tap(JOY_BUTTON_A, PAD)
	check(game.state == game.PAUSED, "A still pauses on a gamepad")
	tap(JOY_BUTTON_A, PAD)
	button(JOY_BUTTON_DPAD_LEFT, true, PAD)
	game.orbit = Vector2.ZERO
	game.move_camera(.1)
	check(game.orbit == Vector2.ZERO and game.pad.stick() == Vector3.ZERO, "Its D-pad neither looks nor steers")
	button(JOY_BUTTON_DPAD_LEFT, false, PAD)
	button(JOY_BUTTON_RIGHT_SHOULDER, true, PAD)
	check(game.pad.power() == 1, "Its shoulder adds power")
	button(JOY_BUTTON_RIGHT_SHOULDER, false, PAD)
	turn(2, 1, PAD)
	check(game.pad.stick().z == 1, "Its right stick is the rudder")
	turn(2, 0, PAD)
	check(not game.pad.sticks_pressed(), "Hands off")
	button(JOY_BUTTON_LEFT_STICK, true, PAD)
	button(JOY_BUTTON_RIGHT_STICK, true, PAD)
	check(game.pad.sticks_pressed(), "Both sticks clicked in: the ejection handle")
	var mine: Dictionary = game.pad.profile_of(PAD)
	mine.buttons[JOY_BUTTON_LEFT_STICK] = KEY_SPACE
	mine.buttons[JOY_BUTTON_RIGHT_STICK] = KEY_W
	game.pad.remember(PAD, mine)
	check(not game.pad.sticks_pressed(), "Unless they do something else now")
	game.pad.forget(PAD)
	button(JOY_BUTTON_LEFT_STICK, false, PAD)
	button(JOY_BUTTON_RIGHT_STICK, false, PAD)
	tap(1, UNKNOWN)
	check(game.state == game.FLYING and game.cannon.mode != game.cannon.Weapon.SAFE, "A stick nobody knows gets the layout of a stick")
	turn(2, 1, UNKNOWN)
	check(game.pad.stick().z == 1, "With its twist as rudder")
	turn(2, 0, UNKNOWN)

## Whatever the pilot chose, for this stick only.
func check_choices() -> void:
	var Functions = game.pad.Functions
	var mine: Dictionary = game.pad.profile_of(STICK)
	mine.buttons[0] = KEY_Z
	mine.buttons[1] = KEY_SPACE
	mine.buttons[16] = KEY_MASK_SHIFT | KEY_X
	mine.buttons[17] = KEY_BACKSPACE
	mine.buttons[18] = KEY_DOWN
	game.pad.remember(STICK, mine)
	game.start(game.RANGE, game.FLYING)
	tap(0)
	check(game.cannon.mode == game.cannon.Weapon.GUN, "The trigger now changes weapons")
	button(1, true)
	ticks(8)
	button(1, false)
	check(game.cannon.rounds.count > 1, "And button 2 fires")
	button(18, true)
	check(game.pad.stick().y == 1, "A button can pull up")
	button(18, false)
	button(17, true)
	check(game.pad.holding(KEY_BACKSPACE) == 1, "Or hold the ejection handle")
	button(17, false)
	var press := InputEventKey.new()
	press.keycode = KEY_X
	check(Functions.from_key(press) == KEY_X, "A key stands for what it does")
	press.shift_pressed = true
	check(Functions.from_key(press) == Functions.CHAFF, "With Shift as well")
	press.keycode = KEY_F9
	check(Functions.from_key(press) == Functions.NONE, "Unless it does nothing")
	check(game.pad.profile_of(PAD).buttons[JOY_BUTTON_A] == Functions.SELECT, "The gamepad keeps its own layout")
	check(game.pad.profile_of(PAD) != mine, "One layout per device")
	game.pad.forget(STICK)
	check(game.pad.profile_of(STICK).buttons[0] == KEY_SPACE, "Back to the defaults")

## In the settings file, beside what is already there.
func check_saving() -> void:
	var menu = game.settings
	menu.path = "user://test-sticks-%s.json" % Time.get_ticks_usec()
	check(menu.save(), "Save without a changed stick")
	var before = JSON.parse_string(FileAccess.get_file_as_string(menu.path))
	var mine: Dictionary = game.pad.profile_of(STICK)
	mine.buttons[2] = game.pad.Functions.CHAFF
	mine.buttons[3] = KEY_MASK_SHIFT | KEY_G
	mine.axes[2] = [game.pad.Layouts.Axis.LEVER, true]
	game.pad.remember(STICK, mine)
	check(menu.save(), "Save a changed one")
	var after = JSON.parse_string(FileAccess.get_file_as_string(menu.path))
	check(after.options == before.options and after.keys == before.keys, "The rest of the file stays")
	game.pad.forget(STICK)
	menu.restore()
	check(game.pad.profile_of(STICK) == mine, "Read it back")
	check(game.pad.profile_of(PAD).buttons == game.pad.Layouts.GAMEPAD.buttons, "Others keep their defaults")
	turn(2, 1)
	check(game.pad.power() == 1, "A reversed wheel")
	after.sticks = {"A": 3, "B": {"buttons": {"x": 1, "0": 9999999, "1": 90, "2": "Z"}, "axes": {"0": [99, false], "1": 4, "2": [2, true]}}, "C": {"buttons": []}}
	var file := FileAccess.open(menu.path, FileAccess.WRITE)
	file.store_string(JSON.stringify(after))
	file.close()
	menu.restore()
	check(game.pad.chosen == {"B": {"buttons": {1: KEY_Z}, "axes": {2: [2, true]}}}, "Nonsense in the file is left out: %s" % game.pad.chosen)
	after.erase("sticks")
	file = FileAccess.open(menu.path, FileAccess.WRITE)
	file.store_string(JSON.stringify(after))
	file.close()
	menu.restore()
	check(game.pad.chosen.is_empty(), "A file from before has none")
	DirAccess.remove_absolute(menu.path)

func check_catalog() -> void:
	var Functions = game.pad.Functions
	var Layouts = game.pad.Layouts
	for layout in [Layouts.FIGHTERSTICK, Layouts.COMBATSTICK, Layouts.JOYSTICK, Layouts.GAMEPAD]:
		for index in layout.buttons:
			var does: int = layout.buttons[index]
			check(does == Functions.NONE or Functions.title(does) != "", "%s button %d does something with a name" % [layout.title, index + 1])
	# Godot numbers its outputs misc2 to misc5 from 21; the bits of a hat are up 1, right 2, down 4, left 8.
	var parts: PackedStringArray = Layouts.mapping("0123", "A, stick", Layouts.FIGHTERSTICK).split(",")
	check(parts[0] == "0123" and parts[1] == "A  stick", "The mapping is for this stick")
	for index in 19:
		check(parts[2 + index] == "%s:b%d" % [Layouts.OUTPUTS[index], index], "Button %d keeps its number" % [index + 1])
	var bits := {"up": 1, "right": 2, "down": 4, "left": 8}
	for way in bits:
		check("misc%d:h0.%d" % [Layouts.POV[way] - 19, bits[way]] in parts, "The hat keeps apart: %s" % way)
	check("leftx:a0" in parts and "lefty:a1" in parts and "rightx:a2" in parts, "And the axes stay")
	for index in 16:
		check(Layouts.FIGHTERSTICK.buttons.get(index, 0) != 0, "No dead button on the stick: %d" % [index + 1])

func test() -> void:
	screen.size = Vector2i(1600, 900)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	game.pad = TestPad.new()
	screen.add_child(game)
	game.set_process(false)
	game.set_physics_process(false)
	game.start(game.RANGE, game.FLYING)
	check_weapons()
	check_hats()
	check_lever()
	check_changed_lever()
	check_wire()
	check_assist()
	check_others()
	check_choices()
	check_saving()
	check_catalog()
	quit(int(failed))
