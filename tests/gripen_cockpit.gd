extends "res://tests/cockpit_systems.gd"
## The Gripen cockpit: three tall displays with blank keys around them, the head-up display, the
## keypad, the systems page, the caption panel, lights, levers and mirrors.
const Page := preload("res://flight/cockpit/gripen_page.gd")
const Systems := preload("res://flight/cockpit/gripen_systems.gd")
const Faces := preload("res://flight/cockpit/gripen_faces.gd")
const Station := preload("res://flight/cockpit/gripen.gd")
const Chart := preload("res://flight/cockpit/gripen_pages/chart.gd")
const FlightPage := preload("res://flight/cockpit/gripen_pages/flight.gd")
const Radar := preload("res://flight/cockpit/gripen_pages/radar.gd")


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_6)
	key(KEY_ENTER)
	key(KEY_I)
	game.effects.trim.airframe = "Gripen" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The Gripen needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["LeftDisplay", "RightDisplay", "CentreDisplay", "Keypad", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check(dash.displays.screens.map(func(one) -> int: return one.page) == [Page.FLIGHT, Page.SECTOR, Page.CHART], "Flight, radar and map at power up")
	check_closed(dash)
	check_glass(dash)
	check_keys(dash)
	check_legends(dash)
	check_range(dash)
	check_scales()
	check_engine(dash)
	check_fuel(dash)
	check_messages(dash)
	check_atlas()
	check_lights(dash)
	check_levers(dash)
	check_start(pit)
	check_mirrors(pit)
	print("Gripen cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func check_glass(dash: Node3D) -> void:
	var faces: Faces = dash.faces
	var nose := faces._on_glass(Vector3.FORWARD)
	check(Rect2(-Faces.ARCH.size * .5, Faces.ARCH.size).grow(-60).has_point(nose), "The nose stands on the glass: %s" % nose)
	check(faces._on_glass(Vector3(.05, 0, -1)).x > nose.x and faces._on_glass(Vector3(0, .05, -1)).y < nose.y, "Right is right and up is up")
	# A point of the glass and the world behind it lie on one line from the eye.
	var glass: Node3D = dash.get_node("CombinerHUD")
	for way: Vector3 in [Vector3.FORWARD, Vector3(.08, .06, -1).normalized(), Vector3(-.1, -.08, -1).normalized()]:
		var at := faces._on_glass(way) / Faces.SCALE
		var spot: Vector3 = glass.transform * Vector3(at.x, -at.y, 0)
		check((spot - dash.picture.eye).angle_to(way) < .002, "Symbols cover what they mark: %s" % way)


# Point of the glass of a display on the screen, in its sides; keys lie outside of 0 to 1.
func on_display(dash: Node3D, side: int, at: Vector2) -> Vector2:
	var glass: Node3D = dash.get_node(dash.monitors[side])
	return game.camera.unproject_position(glass.global_transform * Vector3((at.x - .5) * Station.GLASS.x, (.5 - at.y) * Station.GLASS.y, 0))


func press(dash: Node3D, side: int, at: Vector2) -> void:
	check(game.panel.touch(game.camera, on_display(dash, side, at)), "%s takes the key at %s" % [dash.monitors[side], at])


# Middle of a key: the left column, the right one or the row below, as in Page.legends(). The last key of a column is the tall one.
func place_of(part: int, index: int) -> Vector2:
	if part == 2:
		return Vector2(.5 + (index - 2.5) * Page.STEP / Page.GLASS.x, .5 + 113 / Page.GLASS.y)
	return Vector2(.5 + (-87.8 if part == 0 else 87.8) / Page.GLASS.x, .5 + (Page.LAST if index == 7 else Page.FIRST + index * Page.PITCH) / Page.GLASS.y)


func check_keys(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for part in dash.monitors:
		for corner in [Vector2(-.5, .5), Vector2(.5, .5), Vector2(.5, -.5), Vector2(-.5, -.5)]:
			var spot: Vector3 = dash.get_node(part).global_transform * Vector3(corner.x * Station.GLASS.x, corner.y * Station.GLASS.y, 0)
			check(game.camera.is_position_in_frustum(spot), "J brings all of it into view: %s %s" % [part, corner])
	for side in screens.size():
		var one: Page = screens[side]
		for part in 2:
			var row: Array = Page.LEFT if part == 0 else Page.BESIDE
			for i in row.size():
				if row[i] < 0:
					continue
				press(dash, side, place_of(part, i))
				check(one.page == row[i], "Display %d, key %d %d opens %s" % [side, part, i, Page.NAMES[row[i]]])
	for page in Page.NAMES.size():
		check(page in Page.LEFT or page in Page.BESIDE, "A key for " + Page.NAMES[page])
	# Keys without a word do nothing, and the glass turns the page.
	var one: Page = screens[0]
	one.page = Page.FUEL
	for item in [[0, 5], [0, 6], [0, 7], [1, 5], [1, 6], [1, 7], [2, 0], [2, 2], [2, 5]]:
		press(dash, 0, place_of(item[0], item[1]))
		check(one.page == Page.FUEL, "The dark key %s keeps the page" % [item])
	for spot in [Vector2(.5, .5), Vector2(.5, .06), Vector2(.5, .94)]:
		one.page = Page.FUEL
		press(dash, 0, spot)
		check(one.page == Page.FUEL + 1, "The glass turns the page at %s" % spot)
	# A display behind the pilot takes no clicks.
	var glass: Node3D = dash.get_node(dash.monitors[0])
	var ahead: Transform3D = game.camera.global_transform
	var spot := on_display(dash, 0, Vector2(.5, .5))
	game.camera.global_transform = Transform3D(ahead.basis.rotated(ahead.basis.y.normalized(), PI), ahead.origin)
	check(dash._place(game.camera, 0, game.camera.unproject_position(glass.global_position)) == Vector2.INF, "No clicks behind the pilot")
	game.camera.global_transform = ahead
	check(dash._place(game.camera, 0, spot).distance_to(Vector2(.5, .5)) < .01, "And the middle of the glass ahead")
	for page in Page.NAMES.size():
		one.page = page
		game.move_camera(0)
		check(one._video.visible == (page == Page.VIDEO) and one._chart.visible == (page == Page.CHART or page == Page.SECTOR and dash.picture.nav.radar), "Layers of " + Page.NAMES[page])
		if one._chart.visible:
			check(one._ground.get_shader_parameter("radar") == float(page == Page.SECTOR) and one._ground.get_shader_parameter("bay") != null, "The ground of " + Page.NAMES[page])
		if page == Page.VIDEO:
			var film: Rect2 = one._video.get_transform() * Rect2(Vector2.ZERO, one._video.size)
			check(film.is_equal_approx(Page.FILM) and is_equal_approx(film.size.x, film.size.y), "The camera keeps its shape between the words: %s" % film)
	# A missile has borrowed the right display.
	for item in [[place_of(1, 0), Page.FLIGHT, "A key opens its page during the flight of a missile"],
			[place_of(0, 4), Page.VIDEO, "TV keeps the camera after the hit"],
			[Vector2(.5, .5), Page.FUEL, "A click on the glass sends the missile view away"]]:
		screens[1].page = Page.VIDEO
		dash.displays._borrowed = Page.FUEL
		press(dash, 1, item[0])
		check(screens[1].page == item[1] and dash.displays._borrowed == -1, item[2])
	screens[1].page = Page.VIDEO
	dash.displays._borrowed = Page.FUEL
	press(dash, 1, place_of(0, 5))
	check(screens[1].page == Page.VIDEO and dash.displays._borrowed == Page.FUEL, "A dark key leaves it alone")
	dash.displays._borrowed = -1
	key(KEY_J)
	screens[0].page = Page.FUEL
	screens[1].page = Page.FUEL
	key(KEY_MINUS)
	check(screens[0].page == Page.FUEL + 1, "- turns the left display")
	key(KEY_EQUAL)
	check(screens[1].page == Page.FUEL + 1, "= turns the right display")


# The words beside the keys say what the keys do.
func check_legends(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	for side in screens.size():
		var one: Page = screens[side]
		for page in Page.NAMES.size():
			one.page = page
			var words := one.legends()
			var framed := 0
			for part in 3:
				for i in words[part].size():
					var asked := one.answer(place_of(part, i))
					check((asked == Page.BLANK) == (words[part][i][0] == ""), "Display %d, page %s: key %d %d is dark when it does nothing" % [side, Page.NAMES[page], part, i])
					framed += int(words[part][i][1])
			check(framed == 1, "One frame marks the page " + Page.NAMES[page])
	screens[0].page = Page.FLIGHT
	screens[1].page = Page.SECTOR
	screens[2].page = Page.CHART


func check_range(dash: Node3D) -> void:
	var bank = game.panel.switches
	for i in 40:
		game.move_camera(.05)
	var centre: Page = dash.displays.screens[2]
	for page in [Page.CHART, Page.FUEL]:
		centre.page = page
		var before: int = bank.km
		press(dash, 2, place_of(0, 7))
		check(bank.km != before and centre.page == page, "RNG of the display in the middle works on " + Page.NAMES[page])
	centre.page = Page.CHART
	var left: Page = dash.displays.screens[0]
	left.page = Page.SECTOR
	var held: int = bank.km
	press(dash, 0, place_of(0, 7))
	check(bank.km != held and left.page == Page.SECTOR, "The other displays have it on map and radar")
	left.page = Page.FLIGHT
	held = bank.km
	press(dash, 0, place_of(0, 7))
	check(bank.km == held, "And not without one")
	bank.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(bank.km != held, "The start-up names the same key")
	check(bank.parts.size() == 8 and bank.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")


# The hands of the round scales go one way and stop at their ends.
func check_scales() -> void:
	for points in [FlightPage.RPM_SCALE, FlightPage.HEAT_SCALE]:
		var last := -INF
		for value in range(0, 1200, 5):
			var here: float = FlightPage.read(points, value)
			check(here >= last and here >= 0 and here <= 270, "A scale reads %s at %d" % [here, value])
			last = here


func check_engine(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var pushed := []
	for throttle in [0.0, .6, 1.0]:
		for i in 200:
			jet._engine(throttle, 1, .2, 1)
		pushed.append([jet.rpm, jet.ftit, jet.flow, jet.oil])
	for i in 4:
		check(pushed[0][i] < pushed[1][i] and pushed[1][i] < pushed[2][i], "Figure %d follows the throttle: %s" % [i, pushed])
	check(pushed[2][0] < FlightPage.RPM_LIMIT and pushed[2][1] < FlightPage.HEAT_LIMIT, "Full power stays below the red marks: %s" % [pushed[2]])
	check(absf(jet.hydraulic[0] - Systems.PRESSURE) < 5 and absf(jet.hydraulic[1] - Systems.PRESSURE) < 5, "Both hydraulic systems hold their pressure")
	# How long the fuel lasts.
	var held := [jet.fuel, jet.flow]
	jet.fuel = 1500
	jet.flow = 1200
	check(Chart._endurance(jet) == "1.15", "Fuel for an hour and a quarter: " + Chart._endurance(jet))
	jet.flow = 0
	check(Chart._endurance(jet) == "-.--", "Nothing to say with the engine off")
	jet.fuel = held[0]
	jet.flow = held[1]


func check_fuel(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var held := jet.fuel
	check(is_equal_approx(Systems.CELLS.values().reduce(func(sum, share) -> float: return sum + share), 1.0), "The tanks hold all the fuel")
	for share in [1.0, .7, .3, .05, 0.0]:
		jet.fuel = Systems.INTERNAL * share
		var cells := jet.cells()
		var sum := 0.0
		for tank in cells:
			sum += cells[tank]
			check(cells[tank] >= 0 and cells[tank] <= Systems.INTERNAL * Systems.CELLS[tank] + .01, "%s holds what fits" % tank)
		check(absf(sum - jet.fuel) < .1, "The picture shows %.2f of the fuel" % share)
		check(jet.percent() == roundi(share * 100), "In percent: %d" % jet.percent())
	jet.fuel = Systems.INTERNAL * .7
	check(jet.cells()["WING"] == 0 and is_equal_approx(jet.cells()["FEED"], Systems.INTERNAL * Systems.CELLS["FEED"]), "The wings run dry first and the feed tank last")
	jet.fuel = held


func check_messages(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	jet.faults.clear()
	check(jet.messages().is_empty(), "Nothing to say")
	jet.faults = {"SKIN": 9.0, "GEN": 3.0, "ECS": 5.0, "FIRE": 1.0}
	check(jet.messages().map(func(row) -> String: return row[0]) == ["FIRE", "ECS", "GEN", "AIRFRAME"],
		"Warnings first, then cautions, the newest first, then advisories: %s" % [jet.messages()])
	jet.faults.clear()
	jet.condition = .28
	jet.burning = true
	var states := jet._states()
	check(states["FIRE"] and states["ENGINE"] and states["DFCS"] and not states["FLT CTRL"], "A wounded jet")
	jet.condition = 1.0
	jet.burning = false
	var before := jet.wheels
	jet.warn(true, false)
	jet.wheels = 0
	check(jet._states()["ALT LOW"], "Low with the wheels up")
	jet.wheels = 1
	check(not jet._states()["ALT LOW"], "Not on the runway")
	jet.wheels = before
	jet.warn(false, false)
	var shown := Faces.PLACES.map(func(place) -> String: return place[1])
	for title in Systems.WORDS:
		check(jet._states().has(title), "Something can cause " + title)
		check(title in shown, "A caption on the panel for " + title)


# The parts of the shared texture keep apart.
func check_atlas() -> void:
	var parts := [Faces.ARCH, Faces.SYSTEMS, Faces.KEYPAD, Faces.CAPTIONS, Faces.RADIO]
	for i in parts.size():
		check(Rect2(Vector2.ZERO, Faces.SHEET).encloses(parts[i]), "Part %d fits on the sheet" % i)
		for j in i:
			check(not parts[i].intersects(parts[j]), "Parts %d and %d keep apart" % [i, j])


func check_lights(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	for title in ["AIR BRK", "GEAR UNSAFE"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	jet.faults.clear()
	dash.picture.now = 0.0
	dash._lights(true, 1)
	check(dash.caution != null and dash.caution.emission_energy_multiplier < .1, "The warning lamps are dark")
	jet.faults["FIRE"] = 0.0
	dash._lights(true, 1)
	check(dash.caution.emission_energy_multiplier > 2, "They burn with a warning")
	jet.faults.clear()
	var before := [game.plane.throttle, game.plane.speed]
	for item in [[0.0, 160.0, true], [.8, 160.0, false], [0.0, 60.0, false]]:
		game.plane.throttle = item[0]
		game.plane.speed = item[1]
		dash.fly(game, .02, 1, 1)
		check(jet.brake == item[2] and dash._lit("AIR BRK") == item[2], "Air brakes at throttle %.1f and %d m/s: %s" % item)
	game.plane.throttle = before[0]
	game.plane.speed = before[1]


func check_levers(dash: Node3D) -> void:
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var up: Transform3D = dash.moving["Handle GEAR"].transform
	check(dash.wheels == 0 and not dash._lit("GEAR UNSAFE"), "Clean, and the light in the handle is out")
	game.effects.gear_down = true
	for i in 12:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels > 0 and dash.wheels < 1 and dash._lit("GEAR UNSAFE"), "It burns while the wheels move")
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and not dash._lit("GEAR UNSAFE"), "Out again when they are down")
	var handle: MeshInstance3D = dash.moving["Handle GEAR"]
	check(not handle.transform.is_equal_approx(up), "The gear handle moves")
	var box := handle.mesh.get_aabb()
	var tip := Vector3(box.get_center().x, box.get_center().y, box.end.z)
	check((handle.transform * tip).y < (up * tip).y, "Down is down")
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	# One throttle, and the stick stays clear of the display behind it.
	var rest: Transform3D = dash.moving["Throttle"].transform
	var held: float = game.plane.throttle
	game.plane.throttle = 1.0 if held < .5 else 0.0
	for i in 60:
		dash.fly(game, .05, 1, 1)
	check(not dash.moving["Throttle"].transform.is_equal_approx(rest), "The throttle moves")
	game.plane.throttle = held
	check(dash.moving.has("Stick") and not dash.moving.has("Throttle L"), "A stick, and one throttle for one engine")


func check_start(pit: Node3D) -> void:
	key(KEY_I)
	key(KEY_I)
	if not game.instruments:
		key(KEY_I)
	shift(KEY_6)
	var bank = pit.switches
	for step in 4:
		check(bank.cold and bank.pending() == step, "Start-up step %d" % (step + 1))
		for i in 120:
			game.move_camera(.05)
		if step < 3:
			check(bank.center(step).distance_to(Vector2(screen.size) * .5) < 300 or pit.reading, "The pilot looks at step %d: %s" % [step + 1, bank.center(step)])
		key(KEY_1 + step)
		if step == 1:
			game.move_camera(.05)
			check(pit.dashboard.faces.testing, "The caption panel tests its lamps when it wakes up")
		for i in 90:
			game.move_camera(.05)
	check(not bank.cold and pit.panel.powered and not pit.dashboard.faces.testing, "Ready to go")


func check_mirrors(pit: Node3D) -> void:
	for title in ["Left", "Right"]:
		var holder: Node3D = pit.optics.get_node(title)
		var glass: MeshInstance3D = holder.get_node("Glass")
		check(glass.is_visible_in_tree() and glass.mesh is ArrayMesh and glass.mesh.get_faces().size() > 6, "Mirror cut by the model: " + title)
		check(is_zero_approx(glass.material_override.get_shader_parameter("cut")), "Its frame is in the model")
		for part: Node3D in holder.get_children():
			check(part == glass or not part.visible, "No housing besides that of the bow")
	check(not pit.optics.get_node("Crown").is_visible_in_tree(), "No mirror at the top of the bow")
	var glass: MeshInstance3D = pit.optics.get_node("Left/Glass")
	pit.select_aircraft("Plain") # No model of its own: the common cockpit.
	check((glass.mesh as QuadMesh).size.is_equal_approx(pit.optics.GLASS)
		and glass.material_override.get_shader_parameter("cut") == 1.0, "The shared mirrors come back whole")
