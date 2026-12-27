extends "res://tests/cockpit_systems.gd"
## The F-22A cockpit: four displays with keys around them, two small ones beside the keypad, the
## head-up display, lights and levers. It has no mirrors and no bow.
const Page := preload("res://flight/cockpit/raptor_page.gd")
const Systems := preload("res://flight/cockpit/raptor_systems.gd")
const Faces := preload("res://flight/cockpit/raptor_faces.gd")
const Station := preload("res://flight/cockpit/raptor.gd")
const Attack := preload("res://flight/cockpit/raptor_pages/attack.gd")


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
	game.effects.trim.airframe = "Raptor" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The F-22 needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["LeftDisplay", "RightDisplay", "MainDisplay", "CrewDisplay", "StandbyDisplay", "CombinerHUD", "Upfront 0", "Upfront 5"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check_view(dash)
	for side in ["Left", "Right", "Crown"]:
		check(not pit.optics.get_node(side).visible, "The F-22 has no mirrors: " + side)
	check_closed(dash)
	check_ledge(dash)
	check(faces_pilot(dash.get_node("Panel").mesh.generate_triangle_mesh(), Vector3.ZERO, Vector3(0, -.03, -1)), "The glass of the sight faces the pilot")
	check_glass(dash)
	check_keys(dash)
	check_range(dash)
	check_engines(dash)
	check_fuel(dash)
	check_surfaces(dash)
	check_messages(dash)
	check_keypad(dash)
	check_lights(dash)
	check_levers(dash)
	check_start(pit)
	pit.select_aircraft("Plain") # No model of its own: the common cockpit.
	check(pit.optics.get_node("Left").visible, "The mirrors come back in another jet")
	print("F-22 cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Sky above the arch of the sight, and still the glass of the three large displays.
func check_view(dash: Node3D) -> void:
	var room: Vector2 = screen.size
	var nose: Vector2 = game.camera.unproject_position(game.panel.global_transform * Vector3(0, 0, -100)) / room
	check(absf(nose.x - .5) < .01 and nose.y > .34 and nose.y < .40, "The nose stands above the middle of the view: %s" % nose)
	for item in [[0, 1.12], [1, 1.12], [Station.MAIN, 1.0]]: # The small ones with their lower keys.
		var foot := on_display(dash, item[0], Vector2(.5, item[1])) / room
		check(foot.y < 1, "In view down to its foot: %s %s" % [dash.monitors[item[0]], foot])


# The wall and the backing of its round holes once left a slit between them.
func check_ledge(dash: Node3D) -> void:
	var eye := Vector3(-.05, .03, .02)
	var shell := drawn_from(dash, eye)
	for i in 21:
		for j in 21:
			var yaw := deg_to_rad(-103 + i * .05)
			var pitch := deg_to_rad(-43.4 + j * .04)
			if shell.intersect_ray(eye, Vector3(sin(yaw) * cos(pitch), sin(pitch), -cos(yaw) * cos(pitch))).is_empty():
				check(false, "The world shows over the right wall")
				return


func check_glass(dash: Node3D) -> void:
	var faces: Faces = dash.faces
	var room := Faces.ARCH.size * .5
	var nose := faces._on_glass(Vector3.FORWARD)
	check(absf(nose.x) < 1 and absf(nose.y) < room.y * .5, "The nose stands on the glass: %s" % nose)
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
	var edge: float = dash._edge(side)
	return game.camera.unproject_position(glass.global_transform * Vector3((at.x - .5) * edge, (.5 - at.y) * edge, 0))


func press(dash: Node3D, side: int, at: Vector2) -> void:
	check(game.panel.touch(game.camera, on_display(dash, side, at)), "%s takes the key at %s" % [dash.monitors[side], at])


func check_keys(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	check(screens.map(func(one) -> int: return one.page) == [Page.POWER, Page.FUEL, Page.SIT, Page.STORES], "Engines, fuel, situation and stores at first")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for part in dash.monitors:
		check(game.camera.is_position_in_frustum(dash.get_node(part).global_position), "J brings into view: " + part)
	for side in [0, 1]:
		var one: Page = screens[side]
		for i in 5:
			var across: float = .5 + (i - 2) * one.gap / 512
			press(dash, side, Vector2(across, 1.09))
			check(one.page == Page.BELOW[i], "Lower key %d opens %s" % [i, Page.NAMES[Page.BELOW[i]]])
			press(dash, side, Vector2(across, -.09))
			check(one.page == Page.ABOVE[i], "Upper key %d opens %s" % [i, Page.NAMES[Page.ABOVE[i]]])
	var main: Page = screens[Station.MAIN]
	for i in range(1, 5):
		press(dash, Station.MAIN, Vector2(.5 + (i - 2) * main.gap / 512, 1.09))
		check(main.page == Page.GRAND[i], "Main display, key %d" % i)
	# The menu names a page beside every key at the sides.
	for item in [[screens[0], 0], [main, Station.MAIN]]:
		for column in 2:
			for row in 5:
				item[0].page = Page.MENU
				press(dash, item[1], Vector2(-.09 + 1.18 * column, .5 + (item[0].drop + (row - 2) * item[0].gap) / 512))
				check(item[0].page == Page.SIDES[column][row], "The menu opens " + Page.NAMES[Page.SIDES[column][row]])
	# Keys without a legend do nothing, and the glass turns the page.
	screens[0].page = Page.FUEL
	press(dash, 0, Vector2(-.09, .5))
	check(screens[0].page == Page.FUEL, "A key without a legend keeps the page")
	press(dash, 0, Vector2(.5, .5))
	check(screens[0].page == Page.FUEL + 1, "The glass turns the page")
	for page in Page.NAMES.size():
		screens[0].page = page
		game.move_camera(0)
		check(screens[0]._video.visible == (page == Page.VIDEO) and screens[0]._chart.visible == (page == Page.CHART), "Layers of " + Page.NAMES[page])
		if page == Page.VIDEO:
			var film: Rect2 = screens[0]._video.get_rect()
			check(film.get_center().is_equal_approx(Vector2.ONE * 256) and is_equal_approx(film.size.x, 512 * Page.FILM), "The picture has the scale of the box drawn over it: %s" % film)
	# A missile has borrowed the right display.
	for item in [[Vector2(.5 - 2 * screens[1].gap / 512, 1.09), Page.SIT, "A key opens its page during the flight of a missile"],
			[Vector2(.5 + screens[1].gap / 512, 1.09), Page.CHART, "So does the one beside VID"],
			[Vector2(.5 + 2 * screens[1].gap / 512, 1.09), Page.VIDEO, "VID keeps the camera after the hit"],
			[Vector2(.5, .5), Page.FUEL, "A click on the glass sends the missile view away"]]:
		screens[1].page = Page.VIDEO
		dash.displays._borrowed = Page.FUEL
		press(dash, 1, item[0])
		check(screens[1].page == item[1] and dash.displays._borrowed == -1, item[2])
	screens[1].page = Page.VIDEO
	dash.displays._borrowed = Page.FUEL
	press(dash, 1, Vector2(-.09, .5))
	check(screens[1].page == Page.VIDEO and dash.displays._borrowed == Page.FUEL, "A key without a legend leaves it alone")
	dash.displays._borrowed = -1
	key(KEY_J)
	screens[0].page = Page.POWER
	screens[1].page = Page.FUEL
	main.page = Page.SIT
	key(KEY_MINUS)
	check(screens[0].page == Page.POWER + 1, "- turns the left display")
	key(KEY_EQUAL)
	check(screens[1].page == Page.FUEL + 1, "= turns the right display")
	screens[0].page = Page.POWER
	screens[1].page = Page.FUEL


func check_range(dash: Node3D) -> void:
	var bank = game.panel.switches
	var main: Page = dash.displays.screens[Station.MAIN]
	for i in 40:
		game.move_camera(.05)
	var before: int = bank.km
	press(dash, Station.MAIN, Vector2(.5 - 2 * main.gap / 512, 1.09))
	check(bank.km != before and main.page == Page.SIT, "RNG changes the range and keeps the page")
	main.page = Page.MENU
	before = bank.km
	press(dash, Station.MAIN, Vector2(.5 - 2 * main.gap / 512, 1.09))
	check(bank.km == before, "No range on a page without one")
	main.page = Page.SIT
	var left: Page = dash.displays.screens[0]
	left.page = Page.CHART
	press(dash, 0, Vector2(1.09, .5 + (left.drop - 2 * left.gap) / 512))
	check(bank.km != before and left.page == Page.CHART, "The upper right key of a small display changes it too")
	left.page = Page.POWER
	before = bank.km
	bank.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(bank.km != before, "So do the arrows of the keypad")
	check(bank.parts.size() == 8 and bank.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")


func check_engines(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var before: float = game.plane.throttle
	var pushed := []
	for throttle in [0.0, .6, 1.0]:
		for i in 200:
			jet._engine(throttle, 1, .2, 1)
		pushed.append(jet.thrust[0])
	check(pushed[0] < 12 and pushed[1] > pushed[0] and pushed[1] < Systems.DRY and pushed[2] > Systems.DRY * 1.3, "Thrust follows the throttle: %s" % [pushed])
	check(absf(jet.psi(0) - 4000) < 200, "The hydraulics of the F-22 work at 4000 PSI: %d" % jet.psi(0))
	game.plane.throttle = before


func check_fuel(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var held := jet.fuel
	check(is_equal_approx(Systems.CELLS.values().reduce(func(sum, share) -> float: return sum + share), 1.0), "The tanks hold all the fuel")
	for share in [1.0, .7, .3, .05, 0.0]:
		jet.fuel = jet.INTERNAL * share
		var cells := jet.cells()
		var sum := 0.0
		for tank in cells:
			sum += cells[tank] * Systems.CELLS[tank]
		check(is_equal_approx(sum, share), "The picture shows %.2f of the fuel: %.2f" % [share, sum])
	jet.fuel = jet.INTERNAL * .8
	check(jet.cells()["F1A"] == 0 and jet.cells()["F2"] == 1, "The nose runs dry first and the feed tank last")
	jet.fuel = held


func check_surfaces(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var before := [jet.stick, jet.flaps, jet.alpha]
	jet.flaps = 0
	jet.alpha = 4
	jet.stick = Vector2(1, 0)
	var rolled := jet.surfaces()
	check(rolled.AIL[0] > 0 and rolled.AIL[1] < 0 and rolled.STAB[0] > rolled.STAB[1], "Roll moves the left and right surfaces apart")
	check(rolled.NOZ == [0.0, 0.0] or is_zero_approx(rolled.NOZ[0]), "The nozzles stay level at a small angle of attack")
	jet.stick = Vector2(0, 1)
	jet.alpha = 30
	var pulled := jet.surfaces()
	check(pulled.NOZ[0] > 10 and pulled.NOZ[0] == pulled.NOZ[1] and pulled.STAB[0] < -10, "They turn up with the stick at a large one")
	check(pulled.LEF[0] > rolled.LEF[0], "The leading edge comes down with the angle of attack")
	jet.stick = before[0]
	jet.flaps = before[1]
	jet.alpha = before[2]


func check_messages(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	jet.faults.clear()
	check(jet.messages().is_empty(), "Nothing to say")
	jet.faults = {"SKIN": 9.0, "R GEN": 3.0, "BINGO": 5.0, "FIRE R": 1.0}
	check(jet.messages().map(func(row) -> String: return row[0]) == ["R ENG FIRE", "BINGO FUEL", "R GEN OFF", "LO DEGRADED"],
		"Warnings first, then cautions, the newest first, then advisories: %s" % [jet.messages()])
	jet.faults.clear()
	jet.condition = .28
	jet.burning = true
	var states := jet._states()
	check(states["FIRE R"] and states["AMAD FIRE"] and states["FCS FAIL"] and not states["FCS DEGD"] and not states["FIRE L"], "A wounded jet")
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
	for title in Systems.WORDS:
		check(jet._states().has(title), "Something can cause " + title)


func check_keypad(dash: Node3D) -> void:
	var faces: Faces = dash.faces
	var see = dash.picture
	var before := [see.nav.armed, see.weapon, see.target, see.gear]
	see.nav.armed = false
	see.gear = false
	check(faces.upfront().size() == 6 and faces.upfront()[1] == "NAV MODE", "Navigation: %s" % [faces.upfront()])
	see.gear = true
	check(faces.upfront()[1] == "LAND MODE" and faces.upfront()[4].begins_with("ILS 1"), "The landing aid with the gear down")
	see.gear = false
	see.nav.armed = true
	see.weapon = "AIM-120"
	var foe = see.Contact.new()
	foe.label = "MIG-29 1"
	foe.distance = 9300.0
	see.target = foe
	var lines := faces.upfront()
	check(lines[2] == "TGT MIG-29" and lines[3].begins_with("RNG 9.3"), "The target with a weapon ready: %s" % [lines])
	see.nav.armed = before[0]
	see.weapon = before[1]
	see.target = before[2]
	see.gear = before[3]
	for i in 6:
		for j in i:
			check(not Faces.line_of(i).intersects(Faces.line_of(j)), "Lines of the keypad keep apart")
		check(Rect2(Vector2.ZERO, Faces.SHEET).encloses(Faces.line_of(i)), "Line %d fits on the sheet" % i)
	check(Attack.AREA.end.x + 46 < 512, "Room for the reach of the missile")


func check_lights(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	for title in ["FIRE L", "FIRE R", "AMAD FIRE", "READY", "GEAR UNSAFE"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	check(dash.caution != null, "Master caution")
	jet.faults.clear()
	dash.picture.now = 0.0
	dash._lights(true, 1)
	var fire: StandardMaterial3D = dash.lamps["FIRE R"][0]
	var dark := fire.emission_energy_multiplier
	jet.faults["FIRE R"] = 0.0
	dash._lights(true, 1)
	check(fire.emission_energy_multiplier > dark * 20, "The fire light burns")
	check(dash.lamps["FIRE L"][0].emission_energy_multiplier < 1, "Only the engine that burns")
	jet.faults.clear()
	var before := [dash.picture.nav.armed, dash.picture.weapon]
	dash.picture.nav.armed = true
	dash.picture.weapon = "GUN"
	check(dash._lit("READY"), "READY with a weapon armed")
	dash.picture.nav.armed = false
	check(not dash._lit("READY"), "Dark when safe")
	dash.picture.nav.armed = before[0]
	dash.picture.weapon = before[1]


func check_levers(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var up: Transform3D = dash.moving["Handle GEAR"].transform
	check(dash.wheels == 0 and jet.flaps == 0 and not dash._lit("GEAR UNSAFE"), "Clean, and the light in the handle is out")
	game.effects.gear_down = true
	for i in 12:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels > 0 and dash.wheels < 1 and dash._lit("GEAR UNSAFE"), "It burns while the wheels move")
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and not dash._lit("GEAR UNSAFE") and jet.flaps == Station.FLAPS, "Out again when they are down, with the flaps")
	var handle: MeshInstance3D = dash.moving["Handle GEAR"]
	check(not handle.transform.is_equal_approx(up), "The gear handle moves")
	var box := handle.mesh.get_aabb()
	var tip := Vector3(box.get_center().x, box.get_center().y, box.end.z)
	check((handle.transform * tip).y < (up * tip).y, "Down is down")
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	# Both throttles and the stick follow the pilot.
	var rest: Transform3D = dash.moving["Throttle L"].transform
	var held: float = game.plane.throttle
	game.plane.throttle = 1.0 if held < .5 else 0.0
	for i in 60:
		dash.fly(game, .05, 1, 1)
	for title in ["Throttle L", "Throttle R"]:
		check(dash.moving.has(title), "In the model: " + title)
	check(not dash.moving["Throttle L"].transform.is_equal_approx(rest), "The throttles move")
	game.plane.throttle = held
	check(dash.moving.has("Stick"), "The stick at the right")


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
			check(pit.dashboard.faces.testing, "The displays test their messages when they wake up")
		for i in 90:
			game.move_camera(.05)
	check(not bank.cold and pit.panel.powered and not pit.dashboard.faces.testing, "Ready to go")
