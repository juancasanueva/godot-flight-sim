extends "res://tests/cockpit_systems.gd"
## The Eurofighter cockpit: three displays with words on their window keys, the head-up display, the
## data window, the warning panel, lights, levers, mirrors and the pages that change with the flight.
const Page := preload("res://flight/cockpit/typhoon_page.gd")
const Systems := preload("res://flight/cockpit/typhoon_systems.gd")
const Faces := preload("res://flight/cockpit/typhoon_faces.gd")
const Station := preload("res://flight/cockpit/typhoon.gd")
const Keys := preload("res://flight/cockpit/typhoon_keys.gd")
const Waypoints := preload("res://flight/cockpit/typhoon_pages/waypoints.gd")
const Attack := preload("res://flight/cockpit/typhoon_pages/attack.gd")
const Stroke := preload("res://flight/cockpit/typhoon_pages/signs.gd").Stroke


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
	game.effects.trim.airframe = "Typhoon" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The Typhoon needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["LeftDisplay", "RightDisplay", "CentreDisplay", "DataWindow", "StandbyDisplay", "CombinerHUD", "Figures", "Keys 0 1"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check_closed(dash)
	check_glass(dash)
	check_phases(dash)
	check_keys(dash)
	check_legends(dash)
	check_range(dash)
	check_engines(dash)
	check_fuel(dash)
	check_messages(dash)
	check_route(dash)
	check_atlas()
	check_lights(dash)
	check_levers(dash)
	check_start(pit)
	check_mirrors(pit)
	print("Typhoon cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func check_glass(dash: Node3D) -> void:
	var faces: Faces = dash.faces
	check(faces_pilot(dash.get_node("Panel").mesh.generate_triangle_mesh(), Vector3.ZERO, Vector3(0, -.03, -1)), "The glass of the sight faces the pilot")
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


func pages(dash: Node3D) -> Array:
	return dash.displays.screens.map(func(one) -> int: return one.page)


# The pages follow the flight, but never against the pilot.
func check_phases(dash: Node3D) -> void:
	var panel = dash.faces.panel
	var before := [panel.clearance_ft, panel.speed_kt]
	var screens: Array = dash.displays.screens
	var stand := func(feet: int, knots: int) -> void:
		panel.clearance_ft = feet
		panel.speed_kt = knots
		dash._change_pages()
	for i in screens.size():
		screens[i].page = Station.PHASES[0][i]
	dash._phase = 0
	stand.call(10, 0)
	check(pages(dash) == [Page.CUE, Page.POWER, Page.CHART], "Checks, engines and map on the ground")
	stand.call(10, 160)
	check(pages(dash) == Station.PHASES[0], "They stay during the run")
	stand.call(80, 180)
	check(pages(dash) == [Page.ATTACK, Page.STORES, Page.CHART], "Attack, stores and map in the air")
	stand.call(20, 140)
	check(pages(dash) == Station.PHASES[1], "They stay until the jet has slowed down")
	screens[0].page = Page.FUEL
	stand.call(8, 60)
	check(pages(dash) == [Page.FUEL, Page.POWER, Page.CHART], "The page that the pilot chose stays: %s" % [pages(dash)])
	# The deck of the carrier lies high above the water.
	var wheels: float = dash.wheels
	dash.wheels = 1.0
	screens[0].page = Page.CUE
	stand.call(72, 0)
	check(pages(dash) == Station.PHASES[0], "They stay on the deck: %s" % [pages(dash)])
	stand.call(400, 180)
	stand.call(72, 0)
	check(pages(dash) == Station.PHASES[0], "And come back after a landing there: %s" % [pages(dash)])
	stand.call(400, 180)
	dash.wheels = 0.0
	stand.call(9000, 40)
	check(pages(dash) == Station.PHASES[1], "A slow jet high up is still in the air")
	# A restart while the right display shows the view of a missile.
	dash.wheels = 1.0
	screens[1].page = Page.VIDEO
	dash.displays._borrowed = Page.STORES
	stand.call(8, 0)
	screens[1].page = dash.displays._borrowed
	dash.displays._borrowed = -1
	stand.call(8, 0)
	check(pages(dash) == Station.PHASES[0], "The display that a missile had borrowed changes too: %s" % [pages(dash)])
	dash.wheels = wheels
	stand.call(before[0], before[1])
	screens[0].page = Station.PHASES[dash._phase][0]


# Point of the glass of a display on the screen, in its sides; keys lie outside of 0 to 1.
func on_display(dash: Node3D, side: int, at: Vector2) -> Vector2:
	var glass: Node3D = dash.get_node(dash.monitors[side])
	return game.camera.unproject_position(glass.global_transform * Vector3((at.x - .5) * dash.edge, (.5 - at.y) * dash.edge, 0))


func press(dash: Node3D, side: int, at: Vector2) -> void:
	check(game.panel.touch(game.camera, on_display(dash, side, at)), "%s takes the key at %s" % [dash.monitors[side], at])


# Middle of a key: the left column, the right one or the row below, as in Page.legends().
func place_of(part: int, index: int) -> Vector2:
	if part == 2:
		return Vector2(.5 + (index - 2) * Page.STEP / Page.GLASS, 1.11)
	return Vector2(-.105 if part == 0 else 1.105, .5 + (Page.DROP + (index - 2.5) * Page.PITCH) / Page.GLASS)


func check_keys(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for part in dash.monitors:
		check(game.camera.is_position_in_frustum(dash.get_node(part).global_position), "J brings into view: " + part)
	for side in screens.size():
		var one: Page = screens[side]
		for part in [1, 2]:
			var row: Array = Page.BESIDE if part == 1 else Page.BELOW
			for i in row.size():
				press(dash, side, place_of(part, i))
				check(one.page == row[i], "Display %d, key %d opens %s" % [side, i, Page.NAMES[row[i]]])
	# Every page has its key: the map and the picture of the situation share one.
	for page in Page.NAMES.size():
		check(page in Page.BESIDE or page in Page.BELOW or page == Page.TACTICS, "A key for " + Page.NAMES[page])
	var one: Page = screens[0]
	one.page = Page.CHART
	press(dash, 0, place_of(0, 1))
	check(one.page == Page.TACTICS, "The second key at the left turns the map into the picture of the situation")
	press(dash, 0, place_of(0, 1))
	check(one.page == Page.CHART, "And back")
	# A display behind the pilot takes no clicks.
	var glass: Node3D = dash.get_node(dash.monitors[0])
	var ahead: Transform3D = game.camera.global_transform
	var spot := on_display(dash, 0, Vector2(.5, .5))
	game.camera.global_transform = Transform3D(ahead.basis.rotated(ahead.basis.y.normalized(), PI), ahead.origin)
	check(dash._place(game.camera, 0, game.camera.unproject_position(glass.global_position)) == Vector2.INF, "No clicks behind the pilot")
	game.camera.global_transform = ahead
	check(dash._place(game.camera, 0, spot).distance_to(Vector2(.5, .5)) < .01, "And the middle of the glass ahead")
	# Keys without a word do nothing, and the glass turns the page.
	one.page = Page.FUEL
	for i in 6:
		press(dash, 0, place_of(0, i))
		check(one.page == Page.FUEL, "A dark key keeps the page")
	press(dash, 0, Vector2(.5, .5))
	check(one.page == Page.FUEL + 1, "The glass turns the page")
	for page in Page.NAMES.size():
		one.page = page
		game.move_camera(0)
		check(one._video.visible == (page == Page.VIDEO) and one._chart.visible == (page == Page.CHART), "Layers of " + Page.NAMES[page])
		if page == Page.VIDEO:
			check(one._video.get_rect().is_equal_approx(Rect2(0, 0, 512, 512)), "The camera fills the glass: %s" % one._video.get_rect())
	# A missile has borrowed the right display.
	for item in [[place_of(1, 0), Page.ATTACK, "A key opens its page during the flight of a missile"],
			[place_of(1, 3), Page.VIDEO, "FLIR keeps the camera after the hit"],
			[Vector2(.5, .5), Page.FUEL, "A click on the glass sends the missile view away"]]:
		screens[1].page = Page.VIDEO
		dash.displays._borrowed = Page.FUEL
		press(dash, 1, item[0])
		check(screens[1].page == item[1] and dash.displays._borrowed == -1, item[2])
	screens[1].page = Page.VIDEO
	dash.displays._borrowed = Page.FUEL
	press(dash, 1, place_of(0, 4))
	check(screens[1].page == Page.VIDEO and dash.displays._borrowed == Page.FUEL, "A dark key leaves it alone")
	dash.displays._borrowed = -1
	key(KEY_J)
	screens[0].page = Page.FUEL
	screens[1].page = Page.FUEL
	key(KEY_MINUS)
	check(screens[0].page == Page.FUEL + 1, "- turns the left display")
	key(KEY_EQUAL)
	check(screens[1].page == Page.FUEL + 1, "= turns the right display")
	screens[2].page = Page.CHART


# The words on the keys say what the keys do.
func check_legends(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	for side in screens.size():
		var one: Page = screens[side]
		for page in Page.NAMES.size():
			one.page = page
			var words := one.legends()
			for part in 3:
				for i in words[part].size():
					var asked := one.answer(place_of(part, i))
					check((asked == Page.BLANK) == words[part][i].is_empty(), "Display %d, page %s: key %d %d is dark when it does nothing" % [side, Page.NAMES[page], part, i])
			var shown := 0
			for part in [1, 2]:
				for i in words[part].size():
					shown += int(words[part][i][1] == 0)
			check(shown == 1, "One key marks the page " + Page.NAMES[page])
	screens[0].page = Page.FUEL
	screens[1].page = Page.POWER
	screens[2].page = Page.CHART
	# The sheet of the words is drawn when they change, and rests otherwise.
	var words: Keys = dash._legends
	var sheet := words.get_viewport() as SubViewport
	words.refresh()
	sheet.render_target_update_mode = SubViewport.UPDATE_DISABLED
	words.refresh()
	check(sheet.render_target_update_mode == SubViewport.UPDATE_DISABLED, "The same words are not drawn again")
	screens[0].page = Page.HYDRO
	words.refresh()
	check(sheet.render_target_update_mode == SubViewport.UPDATE_ONCE, "New words are")
	for side in 3:
		for part in 3:
			var here := Keys.place(side, part)
			check(Rect2(Vector2.ZERO, Keys.SHEET).encloses(here), "Words %d %d fit on the sheet" % [side, part])
			for other in side * 3 + part:
				check(not here.intersects(Keys.place(other / 3, other % 3)), "Words %d %d keep apart from %d" % [side, part, other])


func check_range(dash: Node3D) -> void:
	var bank = game.panel.switches
	for i in 40:
		game.move_camera(.05)
	var centre: Page = dash.displays.screens[2]
	for page in [Page.CHART, Page.FUEL]:
		centre.page = page
		var before: int = bank.km
		press(dash, 2, place_of(0, 0))
		check(bank.km != before and centre.page == page, "RNG of the display in the middle works on " + Page.NAMES[page])
		game.move_camera(.05)
		check(centre.legends()[0][0][0][1] == str(bank.km), "And says how far")
	centre.page = Page.CHART
	var left: Page = dash.displays.screens[0]
	left.page = Page.ATTACK
	var held: int = bank.km
	press(dash, 0, place_of(0, 0))
	check(bank.km != held and left.page == Page.ATTACK, "The other displays have it on their maps")
	left.page = Page.FUEL
	held = bank.km
	press(dash, 0, place_of(0, 0))
	check(bank.km == held, "And not without one")
	bank.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(bank.km != held, "The start-up names the same key")
	check(bank.parts.size() == 8 and bank.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")


func check_engines(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var pushed := []
	for throttle in [0.0, .6, 1.0]:
		for i in 200:
			jet._engine(throttle, 1, .2, 1)
		pushed.append([jet.fan[0], jet.egt[0], jet.supply[0]])
	for i in 3:
		check(pushed[0][i] < pushed[1][i] and pushed[1][i] < pushed[2][i], "Figure %d follows the throttle: %s" % [i, pushed])
	check(pushed[2][0] < 105 and pushed[2][1] < 1100, "Full power stays on the dials: %s" % [pushed[2]])
	check(absf(jet.bar(0) - 280) < 12, "The hydraulics of the Typhoon work at 280 bar: %d" % jet.bar(0))


func check_fuel(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var held := jet.fuel
	check(is_equal_approx(Systems.CELLS.values().reduce(func(sum, share) -> float: return sum + share), 1.0), "The tanks hold all the fuel")
	for share in [1.0, .7, .3, .05, 0.0]:
		jet.fuel = jet.INTERNAL * share
		var cells := jet.cells()
		var sum := 0.0
		for tank in cells:
			sum += cells[tank]
			check(cells[tank] >= 0 and cells[tank] <= jet.INTERNAL * Systems.CELLS[tank] + .01, "%s holds what fits" % tank)
		check(absf(sum - jet.fuel) < .1, "The picture shows %.2f of the fuel" % share)
		check(is_equal_approx(jet.groups().x + jet.groups().y, jet.fuel), "The two groups make the total")
	jet.fuel = jet.INTERNAL * .8
	check(jet.cells()["WING L"] == 0 and is_equal_approx(jet.cells()["FWD"], jet.INTERNAL * Systems.CELLS["FWD"]), "The wings run dry first and the feed tank last")
	jet.fuel = held


func check_messages(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	jet.faults.clear()
	check(jet.messages().is_empty(), "Nothing to say")
	jet.faults = {"SKIN": 9.0, "R GEN": 3.0, "BINGO": 5.0, "FIRE R": 1.0}
	check(jet.messages().map(func(row) -> String: return row[0]) == ["R FIRE", "BINGO", "R GEN", "AIRFRAME"],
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
	check(Systems.WORDS.size() <= 18, "Every caption has its place on the panel")


func check_route(dash: Node3D) -> void:
	var see = dash.picture
	var held: PackedVector2Array = see.nav.route
	var here := Vector2(see.position.x, see.position.z)
	see.nav.route = PackedVector2Array([here + Vector2(3000, 0), here + Vector2(3000, 4000)])
	var table := Waypoints.rows(see)
	check(table.size() == 2 and table[0][3] == "3.0KM" and table[1][3] == "4.0KM", "Each leg from the point before it: %s" % [table])
	see.nav.route = PackedVector2Array()
	table = Waypoints.rows(see)
	check(not table.is_empty() and table.all(func(row) -> bool: return row[1] == "REF" and row.size() == Waypoints.COLUMNS.size()), "Without a route, the places around the jet: %s" % [table.slice(0, 2)])
	# The longest messages end before the star at the right edge, and the scale of the radar on the glass.
	var faces: Faces = dash.faces
	var steered: String = see.nav.guidance
	var height: int = faces.panel.altitude_ft
	see.nav.guidance = "SFO APPROACH"
	var room := 514 - Stroke.width("*", 22) - 40
	for away in [400, 9900, 13800, 199000]:
		see.nav.route = PackedVector2Array([here + Vector2(-away, 40)])
		for line in faces.dispatches():
			check(Stroke.width(line, 27) < room, "The window has room for " + line)
	see.nav.route = PackedVector2Array()
	faces.panel.altitude_ft = 42000
	for line in faces.dispatches():
		check(Stroke.width(line, 27) < room, "The window has room for " + line)
	for km in [5, 10, 20, 40]:
		for words in Attack.scale_marks(km):
			check(Attack.EDGE - Stroke.width(words, Attack.SMALL) > 3, "%s of %d km lies on the glass" % [words, km])
	faces.panel.altitude_ft = height
	see.nav.guidance = steered
	see.nav.route = held


# The parts of the shared texture keep apart.
func check_atlas() -> void:
	var parts := [Faces.ARCH, Faces.WARNINGS, Faces.BACKUP, Faces.ENTRY, Faces.TACAN, Faces.LOW_HEIGHT, Faces.NET, Faces.SQUAWK, Faces.CORNER,
		Faces.FIGURES, Faces.MESSAGES, Faces.PLATES, Faces.GLARE]
	for i in parts.size():
		check(Rect2(Vector2.ZERO, Faces.SHEET).encloses(parts[i]), "Part %d fits on the sheet" % i)
		for j in i:
			check(not parts[i].intersects(parts[j]), "Parts %d and %d keep apart" % [i, j])


func check_lights(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	for title in ["READY", "GEAR UNSAFE"] + Station.LEGENDS:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	check(dash.caution != null and dash._indexer.size() == 3, "Attention lights and the three of the approach")
	jet.faults.clear()
	dash.picture.now = 0.0
	dash._lights(true, 1)
	check(dash.caution.emission_energy_multiplier < .1, "The attention lights are dark")
	jet.faults["FIRE R"] = 0.0
	dash._lights(true, 1)
	check(dash.caution.emission_energy_multiplier > 2, "They burn with a warning")
	jet.faults.clear()
	var before := [dash.picture.nav.armed, dash.picture.weapon, dash.picture.gear, jet.alpha]
	dash.picture.nav.armed = true
	dash.picture.weapon = "GUN"
	check(dash._lit("READY"), "READY with a weapon armed")
	dash.picture.nav.armed = false
	check(not dash._lit("READY"), "Dark when safe")
	jet.alpha = 12
	for down in [true, false]:
		dash.picture.gear = down
		for i in 90:
			dash.displays.screens[0].awake = 60.0
			dash._lights(true, 1)
		check(dash._indexer.any(func(bulb) -> bool: return bulb.emission_energy_multiplier > 1) == down, "The lights of the approach burn with the gear %s" % ["up", "down"][int(down)])
	dash.picture.nav.armed = before[0]
	dash.picture.weapon = before[1]
	dash.picture.gear = before[2]
	jet.alpha = before[3]
	dash._lights(false, 1)
	check(Station.LEGENDS.all(func(title: String) -> bool: return dash.lamps[title][0].emission_energy_multiplier < .1), "No words without power")
	dash._lights(true, 1)
	check(Station.LEGENDS.all(func(title: String) -> bool: return dash.lamps[title][0].emission_energy_multiplier > 1), "They shine with it")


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
	# The throttles follow the pilot.
	var rest: Transform3D = dash.moving["Throttle L"].transform
	var held: float = game.plane.throttle
	game.plane.throttle = 1.0 if held < .5 else 0.0
	for i in 60:
		dash.fly(game, .05, 1, 1)
	for title in ["Throttle L", "Throttle R", "Stick"]:
		check(dash.moving.has(title), "In the model: " + title)
	check(not dash.moving["Throttle L"].transform.is_equal_approx(rest), "The throttles move")
	game.plane.throttle = held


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
			check(pit.dashboard.faces.testing, "The warning panel tests its captions when it wakes up")
		for i in 90:
			game.move_camera(.05)
	check(not bank.cold and pit.panel.powered and not pit.dashboard.faces.testing, "Ready to go")


func check_mirrors(pit: Node3D) -> void:
	for title in ["Left", "Right", "Crown"]:
		var holder: Node3D = pit.optics.get_node(title)
		var glass: MeshInstance3D = holder if title == "Crown" else holder.get_node("Glass")
		check(glass.is_visible_in_tree() and glass.mesh is ArrayMesh and glass.mesh.get_faces().size() > 6, "Mirror cut by the model: " + title)
		check(is_zero_approx(glass.material_override.get_shader_parameter("cut")), "Its frame is in the model")
		if title != "Crown":
			for part: Node3D in holder.get_children():
				check(part == glass or not part.visible, "No housing besides that of the bow")
	var crown: MeshInstance3D = pit.optics.get_node("Crown")
	var glass: MeshInstance3D = pit.optics.get_node("Left/Glass")
	pit.select_aircraft("Plain") # No model of its own: the common cockpit.
	check(not crown.visible and (glass.mesh as QuadMesh).size.is_equal_approx(pit.optics.GLASS)
		and glass.material_override.get_shader_parameter("cut") == 1.0, "The shared mirrors come back whole")
