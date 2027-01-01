extends "res://tests/cockpit_systems.gd"
## The wheel brings the instruments closer, and J goes back to the lens of the cockpit.


func test() -> void:
	screen.size = Vector2i(1600, 900)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	check_outside("on the start screen")
	key(KEY_6)
	key(KEY_ENTER)
	check_outside("behind the jet")
	key(KEY_I)
	for aircraft in ["Falcon", "Fishbed"]:
		game.effects.trim.airframe = aircraft
		game.move_camera(0)
		settle()
		check(game.panel.dashboard.name == aircraft, "In the cockpit of " + aircraft)
		check_wheel()
		check_return()
		check_looking()
		check_steady()
		check_clicks()
		check_switches()
		check_leaving()
	check_steering()
	check_start_up()
	print("Cockpit zoom: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func wheel(steps: int, size := 1.0) -> void:
	for i in absi(steps):
		for pressed in [true, false]:
			var event := InputEventMouseButton.new()
			event.button_index = MOUSE_BUTTON_WHEEL_UP if steps > 0 else MOUSE_BUTTON_WHEEL_DOWN
			event.pressed = pressed
			event.factor = size
			event.position = Vector2(screen.size) * .5
			screen.push_input(event)


func settle() -> void:
	for i in 60:
		game.move_camera(.05)


func drag(way: Vector2) -> Vector2:
	var before: Vector2 = game.orbit
	var button := InputEventMouseButton.new()
	button.button_index = MOUSE_BUTTON_RIGHT
	button.pressed = true
	game._unhandled_input(button)
	var move := InputEventMouseMotion.new()
	move.relative = way
	game._unhandled_input(move)
	button.pressed = false
	game._unhandled_input(button)
	return game.orbit - before


func lens() -> float:
	return game.camera.fov


# Outside the cockpit the wheel has nothing to do.
func check_outside(place: String) -> void:
	settle()
	var before := lens()
	wheel(4)
	settle()
	check(is_equal_approx(lens(), before) and game.panel.zoom == 0, "The wheel does nothing %s: %s" % [place, lens()])


func check_wheel() -> void:
	var usual: float = game.panel.dashboard.wide
	check(lens() == usual, "The default lens stays as it was: %s" % lens())
	wheel(1)
	check(lens() == usual, "The view does not jump")
	game.move_camera(.03)
	var first := lens()
	settle()
	check(lens() < first and first < usual, "It glides closer: %s, %s" % [first, lens()])
	check(lens() < usual * .92 and lens() > usual * .8, "One step is a moderate one: %s" % lens())
	var one := lens()
	wheel(2, .5)
	wheel(-1)
	settle()
	check(is_equal_approx(lens(), one), "Half steps of a fine wheel count as halves: %s" % lens())
	wheel(1, 0)
	settle()
	check(lens() < one, "A wheel that gives no amount still zooms")
	wheel(40)
	settle()
	var near := lens()
	check(near > 12 and near < usual / 3, "The closest view: %s" % near)
	wheel(1)
	settle()
	check(lens() == near, "And no closer")
	wheel(-1)
	settle()
	check(lens() > near, "The first step back counts")
	wheel(-60)
	settle()
	var far := lens()
	check(far > usual * 1.2 and far < 90, "The widest view: %s" % far)
	wheel(1)
	settle()
	check(lens() < far, "The first step in counts")
	key(KEY_J)
	settle()


func check_return() -> void:
	var pit = game.panel
	var usual: float = pit.dashboard.wide
	var leaning: float = pit.dashboard.READING.x
	for steps in [6, -2]:
		drag(Vector2(120, 60))
		wheel(steps)
		settle()
		key(KEY_J)
		settle()
		check(lens() == usual and game.orbit == Vector2.ZERO and pit.closeness == 0,
			"J brings the default view back after %d: %s" % [steps, lens()])
	key(KEY_J)
	settle()
	check(is_equal_approx(lens(), leaning) and pit.closeness == 1, "Without a zoom J still leans in: %s" % lens())
	wheel(3)
	settle()
	check(lens() < leaning * .75, "The wheel also works leaning in: %s" % lens())
	key(KEY_J)
	settle()
	check(lens() == usual and pit.closeness == 0, "And J goes back to the default view: %s" % lens())
	key(KEY_J)
	key(KEY_J)
	settle()
	check(lens() == usual and pit.closeness == 0, "J twice still ends at the front")
	wheel(3)
	wheel(-3)
	settle()
	key(KEY_J)
	settle()
	check(pit.closeness == 1, "With the wheel back where it was, J leans in")
	key(KEY_J)
	settle()


func check_looking() -> void:
	var usual := drag(Vector2(100, 40))
	key(KEY_J)
	key(KEY_J)
	settle()
	check(usual.is_equal_approx(Vector2(-.5, .16)), "Looking around is as quick as it was: %s" % usual)
	wheel(8)
	settle()
	var near := drag(Vector2(100, 40))
	var held: Vector2 = game.orbit
	check(near.length() < usual.length() * .5 and near.normalized().is_equal_approx(usual.normalized()),
		"A closer view turns more slowly: %s" % near)
	settle()
	check(game.orbit == held and lens() < 30, "The view stays where it was left")
	key(KEY_J)
	settle()
	wheel(-2)
	settle()
	check(drag(Vector2(100, 40)).is_equal_approx(usual), "A wider view turns no faster")
	key(KEY_J)
	settle()


# A cockpit seen from close by must not shake more on the screen.
func check_steady() -> void:
	var pit = game.panel
	# Pixels that the panel moves with the eye, which draws the cockpit.
	var pixels := func(eye: Vector3) -> float:
		return eye.length() / .7 * screen.size.y * .5 / tan(deg_to_rad(lens()) * .5)
	var moved := func() -> Vector2:
		game.move_camera(0)
		var before: Vector3 = pit.eye
		pit.jolt(game.camera, Vector3(.004, 0, 0))
		var shaken: float = pixels.call(pit.eye - before)
		pit.lean = Vector3(.01, 0, 0) # Under load.
		game.move_camera(0)
		return Vector2(shaken, pixels.call(pit.eye))
	var usual: Vector2 = moved.call()
	wheel(8)
	settle()
	var near: Vector2 = moved.call()
	check(usual.x > 3 and near.x < usual.x * 1.2, "The zoom does not enlarge the shaking: %s, %s" % [usual.x, near.x])
	check(usual.y > 7 and near.y < usual.y * 1.2, "Nor how far the pilot leans: %s, %s" % [usual.y, near.y])
	key(KEY_J)
	settle()


func check_clicks() -> void:
	var pit = game.panel
	var bank = pit.switches
	var flood := 6
	bank.hover(game.camera, Vector2.INF)
	game.orbit = pit.bearing(bank.parts[flood].position)
	pit.release_gaze()
	settle()
	wheel(8)
	settle()
	var middle: Vector2 = bank.center(flood)
	check(middle.distance_to(Vector2(screen.size) * .5) < 60, "Still looking at the knob: %s" % middle)
	var before: float = bank.illumination
	# Twice as far from its middle as the click area reaches in the usual view, away from its neighbours.
	var edge: float = bank.parts[flood].get_meta("reach", 30.0) * bank._unit() * 2
	var apart := 0.0
	var spot := Vector2.ZERO
	for i in 16:
		var point := middle + Vector2.from_angle(TAU * i / 16) * edge
		var nearest := INF
		for other in range(4, bank.parts.size()):
			if other != flood and not game.camera.is_position_behind(bank._spot(other)):
				nearest = minf(nearest, bank.center(other).distance_to(point))
		if nearest > apart:
			apart = nearest
			spot = point
	check(apart > edge, "There is room beside the knob: %s, %s" % [apart, edge])
	click(spot)
	check(bank.illumination != before, "The whole knob takes clicks")
	while bank.illumination != before:
		click(bank.center(flood))
	key(KEY_J)
	settle()


# With Shift+I the pilot leans in, and the wheel works the same.
func check_switches() -> void:
	var pit = game.panel
	shift(KEY_I)
	settle()
	var leaning := lens()
	wheel(3)
	settle()
	check(pit.switches.active and lens() < leaning * .75, "The wheel works over the switches: %s" % lens())
	key(KEY_ESCAPE)
	settle()
	check(not pit.switches.active and lens() == pit.dashboard.wide, "Back to flying with the default view: %s" % lens())


func check_leaving() -> void:
	var pit = game.panel
	var usual: float = pit.dashboard.wide
	wheel(5)
	settle()
	key(KEY_P)
	settle()
	var photo: float = game.cinema.lens
	wheel(1)
	check(game.cinema.lens > photo, "The wheel still zooms a photo")
	key(KEY_P)
	settle()
	check(lens() == usual, "After a photo the cockpit has its default view: %s" % lens())
	wheel(5)
	settle()
	key(KEY_I)
	settle()
	check(lens() > 40, "The view from behind is not zoomed: %s" % lens())
	key(KEY_I)
	settle()
	check(lens() == usual, "Nor is the cockpit after it: %s" % lens())
	key(KEY_H)
	settle()
	var hidden := lens()
	wheel(3)
	settle()
	check(lens() == hidden, "There is nothing to read with the cockpit hidden")
	key(KEY_H)
	settle()
	check(lens() == usual, "The default view again: %s" % lens())


# The mouse may be steering the jet at the same time.
func check_steering() -> void:
	var usual: int = game.settings.values[game.settings.FLIGHT_CONTROLS]
	game.settings.values[game.settings.FLIGHT_CONTROLS] = game.settings.FlightMode.MOUSE_STICK
	check(game.mouse_aim.accepts(game), "The mouse steers")
	game.mouse_aim.deflection = Vector2(.1, .05)
	wheel(3)
	settle()
	check(lens() < game.panel.dashboard.wide * .75 and game.mouse_aim.accepts(game)
		and game.mouse_aim.deflection == Vector2(.1, .05), "The wheel zooms and the stick stays: %s" % lens())
	key(KEY_J)
	settle()
	check(lens() == game.panel.dashboard.wide and game.mouse_aim.accepts(game), "J leaves the mouse steering")
	game.settings.values[game.settings.FLIGHT_CONTROLS] = usual
	game.mouse_aim.reset()


# The start-up turns the head, with the lens it always had.
func check_start_up() -> void:
	var pit = game.panel
	var bank = pit.switches
	shift(KEY_6)
	settle()
	settle()
	var guided := lens()
	check(bank.pending() == 0 and pit.squint == 1, "Looking at the first switch: %s" % guided)
	wheel(4)
	settle()
	check(lens() < guided * .7, "The wheel works during the start-up: %s" % lens())
	click(bank.center(0))
	settle()
	settle()
	check(bank.pending() == 1 and is_equal_approx(lens(), guided), "The next switch is seen as usual: %s" % lens())
