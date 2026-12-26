extends "res://tests/cockpit_systems.gd"
## The F-35 cockpit: one display that takes touches, with windows that open, join and change places, the
## symbols of the helmet ahead and aside, the standby display, lights, levers and the start-up.
const Displays := preload("res://flight/cockpit/lightning_displays.gd")
const Page := preload("res://flight/cockpit/lightning_page.gd")
const Strip := preload("res://flight/cockpit/lightning_strip.gd")
const Systems := preload("res://flight/cockpit/lightning_systems.gd")
const Faces := preload("res://flight/cockpit/lightning_faces.gd")
const Station := preload("res://flight/cockpit/lightning.gd")
const Tactical := preload("res://flight/cockpit/lightning_pages/tactical.gd")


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
	game.effects.trim.airframe = "Lightning" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The F-35 needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	check(not dash.has_node("CombinerHUD"), "No head-up display: the helmet shows its symbols")
	for part in ["Left", "Right", "Crown"]:
		check(not pit.optics.get_node(part).is_visible_in_tree(), "No mirror: " + part)
	for corner in [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN]:
		check(Rect2(Vector2.ZERO, screen.size).has_point(on_glass(dash, corner * Vector2(Displays.GLASS))), "The whole display is in view")
	check_crown(dash)
	check_closed(dash)
	check_planes(dash)
	check_helmet(dash)
	check_windows(dash)
	check_touches(dash)
	check_joined(dash)
	check_strip(dash)
	check_menu(dash)
	check_range(dash)
	check_layers(dash)
	check_missile(dash)
	check_fuel(dash)
	check_engine(dash)
	check_messages(dash)
	check_atlas()
	check_lights(dash)
	check_levers(dash)
	check_start(pit)
	print("F-35 cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# The round arch closes above the pilot's line of sight.
func check_crown(dash: Node3D) -> void:
	var bow: MeshInstance3D = dash.get_node("Canopy")
	check(bow.get_aabb().end.y > .2, "The arch stands above the eye")
	var shell := drawn_from(dash, Vector3.ZERO)
	var above := 0
	for i in 40:
		var way: Vector3 = game.panel.global_basis.inverse() * game.camera.project_ray_normal(Vector2(screen.size.x * .5, i * 4))
		above += int(not shell.intersect_ray(Vector3.ZERO, way.normalized()).is_empty())
	check(above > 4, "Its crown is in view when the pilot looks ahead: %d" % above)


# Two sheets in one plane flicker, because either may win from one frame to the next.
func check_planes(dash: Node3D) -> void:
	const LEAST := .0001 # Square metres of a triangle that counts,
	const SHARED := .0004 # and of what two may have in common: the corners of a cushion fold a little.
	var planes := {}
	var count := 0
	for part in ["Panel", "Consoles", "Seat", "Canopy"]:
		var body: MeshInstance3D = dash.get_node(part)
		var faces := body.mesh.get_faces()
		for i in range(0, faces.size(), 3):
			var a := body.transform * faces[i]
			var b := body.transform * faces[i + 1]
			var c := body.transform * faces[i + 2]
			var normal := (c - a).cross(b - a)
			# Only what the pilot can see from the front.
			if normal.length() < LEAST * 2 or normal.dot(a) > 0:
				continue
			normal = normal.normalized()
			var spot := Vector4i(roundi(normal.x * 50), roundi(normal.y * 50), roundi(normal.z * 50), floori(normal.dot(a) / .001))
			if not planes.has(spot):
				planes[spot] = []
			planes[spot].append([a, b, c, normal, part])
			count += 1
	check(count > 1000, "The model has large faces to compare: %d" % count)
	for spot: Vector4i in planes:
		var others: Array = planes[spot] + planes.get(spot + Vector4i(0, 0, 0, 1), [])
		for i in planes[spot].size():
			for j in range(i + 1, others.size()):
				var one: Array = others[i]
				var two: Array = others[j]
				var normal: Vector3 = one[3]
				if normal.dot(two[3]) < .9999 or [0, 1, 2].any(func(k: int) -> bool: return absf(normal.dot(two[k] - one[0])) > .00003):
					continue
				var over: Vector3 = (one[1] - one[0]).normalized()
				var up := normal.cross(over)
				var flat := func(face: Array) -> PackedVector2Array:
					return PackedVector2Array([0, 1, 2].map(func(k: int) -> Vector2: return Vector2(over.dot(face[k] - one[0]), up.dot(face[k] - one[0])) * 1000))
				for piece in Geometry2D.intersect_polygons(flat.call(one), flat.call(two)):
					var area := 0.0
					for k in piece.size():
						area += piece[k].cross(piece[(k + 1) % piece.size()]) * .5
					check(absf(area) < SHARED * 1e6, "%s and %s share a plane at %.3v, %d square mm" % [one[4], two[4], one[0], absf(area)])


# --- The helmet -------------------------------------------------------------------------------

func check_helmet(dash: Node3D) -> void:
	var faces: Faces = dash.faces
	var glass: Node3D = dash.get_node("Helmet")
	for eye: Vector3 in [Vector3.ZERO, Vector3(.02, -.01, .01)]:
		for way: Vector3 in [Vector3.FORWARD, Vector3(.08, .06, -1).normalized(), Vector3(-.1, -.08, -1).normalized()]:
			var at := Faces.through(way, eye) / Faces.SCALE
			var spot: Vector3 = glass.transform * Vector3(at.x, -at.y, 0)
			check((spot - eye).angle_to(way) < .002, "Symbols cover what they mark: %s" % way)
	check(Faces.through(Vector3.BACK) == Vector2.INF, "Nothing marks what is behind")
	# Aside, a shorter set of symbols follows the head, and leaves when the pilot reads the panel.
	var aside: Node3D = dash.visor
	for item in [[Vector2.ZERO, false, "ahead"], [Vector2(1.2, 0), true, "to the left"], [Vector2(-1.2, 0), true, "to the right"], [Vector2(0, -.9), true, "up"],
			[Vector2(.3, .7), false, "at the consoles"]]:
		game.orbit = item[0]
		for i in 20:
			game.move_camera(.05)
		check(aside.visible == item[1], "Symbols that follow the helmet when it looks %s: %s" % [item[2], aside.visible])
		if item[1]:
			var middle: Vector2 = game.camera.unproject_position(aside.global_position)
			check(middle.distance_to(Vector2(screen.size) * .5) < 2, "They stand in the middle of the view")
	check(absf(wrapf(faces.course - faces.see.heading, -PI, PI)) < .4, "The nose is where the heading says: %s %s" % [faces.course, faces.see.heading])
	game.orbit = Vector2(PI / 2, 0)
	game.move_camera(0)
	var turned := wrapf(faces.see.heading - faces.course, -PI, PI)
	check(absf(turned - PI / 2) < .05, "Left of the nose the bearing is 90 degrees less: %.2f" % turned)
	game.orbit = Vector2.ZERO
	for i in 20:
		game.move_camera(.05)


# --- The display ----------------------------------------------------------------------------------

# Point of the display on the screen, from its pixels.
func on_glass(dash: Node3D, at: Vector2) -> Vector2:
	var share := at / Vector2(Displays.GLASS) - Vector2.ONE * .5
	return game.camera.unproject_position(dash.get_node("LargeDisplay").global_transform * Vector3(share.x * Station.LARGE.x, -share.y * Station.LARGE.y, 0))


func press(dash: Node3D, at: Vector2) -> void:
	check(game.panel.touch(game.camera, on_glass(dash, at)), "The glass takes a touch at %s" % at)


func pages(dash: Node3D) -> Array:
	return dash.displays.screens.map(func(one: Page) -> int: return one.page)


func check_windows(dash: Node3D) -> void:
	var stage: Displays = dash.displays
	check(pages(dash) == Displays.FIRST, "Pages at power up: %s" % [pages(dash)])
	check(stage.screens.size() == 12 and stage.open == [true, true, true, false], "Three large windows leave room for their small ones")
	# The strip and the windows cover the glass and keep apart.
	var whole := Rect2(Vector2.ZERO, Displays.GLASS)
	var covered := float(Displays.GLASS.x) * Strip.TALL
	var shown: Array[Rect2] = []
	for one: Page in stage.screens:
		if one.visible:
			var box := Rect2(one.position, one.room)
			check(whole.encloses(box) and box.position.y >= Strip.TALL, "A window lies on the glass: %s" % box)
			check(shown.all(func(other: Rect2) -> bool: return not other.intersects(box)), "And clear of the others")
			shown.append(box)
			covered += box.get_area()
	check(is_equal_approx(covered, whole.get_area() - Displays.PORTAL.x * Displays.TABS), "Together with the names of the closed ones they fill it")
	for i in Page.NAMES.size() - 1:
		check(i == Page.CHECKS or i == Page.DAS or i in Displays.FIRST, "Page in one of the windows: " + Page.NAMES[i])


func check_touches(dash: Node3D) -> void:
	var stage: Displays = dash.displays
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for corner in [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN]:
		check(Rect2(Vector2.ZERO, screen.size).has_point(on_glass(dash, corner * Vector2(Displays.GLASS))), "J brings all of it into view")
	# What a point of the screen means agrees with the place on the glass, within three millimetres: so
	# far from the origin of the world numbers are no finer.
	for at: Vector2 in [Vector2(20, 20), Vector2(1120, 448), Vector2(2200, 880), Vector2(300, 700)]:
		check(dash._pixel(game.camera, on_glass(dash, at)).distance_to(at) < 12, "A touch lands where the finger is: %s, not %s" % [at, dash._pixel(game.camera, on_glass(dash, at))])
	# A window that is not chosen is picked first, then turns its page.
	check(stage.chosen == 0, "The first window is chosen at power up")
	var middle := stage.area(2).get_center()
	press(dash, middle)
	check(stage.chosen == 2 and stage.screens[2].page == Page.POWER, "The first touch chooses a window")
	press(dash, middle)
	check(stage.screens[2].page == Page.POWER + 1, "The next one turns its page")
	stage.screens[2].page = Page.POWER
	# A small window changes places with the large one above it.
	press(dash, stage.area(stage.below(0, 1)).get_center())
	check(stage.screens[0].page == Page.TFLIR and stage.screens[stage.below(0, 1)].page == Page.TACTICAL and stage.chosen == 0, "The small picture grows")
	press(dash, stage.area(stage.below(0, 1)).get_center())
	check(pages(dash) == Displays.FIRST, "And shrinks again")
	# The triangle closes the small windows; their names stay and still work.
	var tall := stage.area(1).size.y
	press(dash, stage.fold_key(1).get_center())
	check(not stage.open[1] and stage.area(1).size.y > tall and not stage.screens[stage.below(1, 0)].visible, "A triangle closes the small windows")
	press(dash, stage.tab(1, 1).get_center())
	check(stage.screens[1].page == Page.STORES and stage.screens[stage.below(1, 1)].page == Page.SURFACES, "The name of a closed window opens its page")
	press(dash, stage.tab(1, 1).get_center())
	press(dash, stage.fold_key(1).get_center())
	check(stage.open[1] and stage.area(1).size.y == tall and pages(dash) == Displays.FIRST, "And opens them again")
	# Behind the pilot there is no glass.
	var ahead: Transform3D = game.camera.global_transform
	var spot := on_glass(dash, middle)
	game.camera.global_transform = Transform3D(ahead.basis.rotated(ahead.basis.y.normalized(), PI), ahead.origin)
	check(dash.touch(game.camera, spot).x < 0, "No touches behind the pilot")
	game.camera.global_transform = ahead
	check(dash.touch(game.camera, on_glass(dash, Vector2(-30, 400))).x < 0 and dash.touch(game.camera, on_glass(dash, Vector2(1120, 930))).x < 0, "Nor beside the glass")


func check_joined(dash: Node3D) -> void:
	var stage: Displays = dash.displays
	stage.chosen = 1
	press(dash, stage.join_key(0).get_center())
	check(stage.wide[0] and is_equal_approx(stage.area(0).size.x, Displays.PORTAL.x * 2) and not stage.screens[1].visible, "Two windows become one")
	check(stage.chosen == 0, "What covers the chosen window is chosen")
	check(stage.find(Vector2(1000, 400)).x == 0, "The wide window takes the touches of both")
	check(not stage.screens[stage.below(1, 0)].visible and stage.area(stage.below(0, 1)).size.x == Displays.PORTAL.x, "Its small ones grow with it")
	key(KEY_EQUAL)
	check(stage.screens[0].page == Page.TACTICAL + 1 and stage.screens[1].page == Page.SURFACES, "= turns the window that covers the second one")
	stage.screens[0].page = Page.TACTICAL
	stage.chosen = 0
	press(dash, stage.join_key(0).get_center())
	check(not stage.wide[0] and stage.screens[1].visible and pages(dash) == Displays.FIRST, "And two again")
	key(KEY_MINUS)
	check(stage.screens[0].page == Page.TACTICAL + 1, "- turns the first window")
	key(KEY_EQUAL)
	check(stage.screens[1].page == Page.SURFACES + 1, "= turns the second one")
	stage.screens[0].page = Page.TACTICAL
	stage.screens[1].page = Page.SURFACES


func check_strip(dash: Node3D) -> void:
	var stage: Displays = dash.displays
	stage.chosen = 1
	var last := 0.0
	for title: String in Displays.TAPS:
		var box := Strip.box(title)
		check(box.position.x >= last and box.end.x <= Displays.GLASS.x, "Boxes of the strip keep apart: " + title)
		last = box.end.x
		if title == "SWAP":
			continue
		press(dash, box.get_center())
		check(stage.screens[1].page == Displays.SHORTCUTS[title], "%s opens its page in the chosen window" % title)
	stage.screens[1].page = Page.SURFACES
	press(dash, Strip.box("SWAP").get_center())
	check(pages(dash).slice(0, 4) == [Page.POWER, Page.TANKS, Page.TACTICAL, Page.SURFACES] and stage.open == [true, false, true, true] and stage.chosen == 3, "Both halves change places")
	press(dash, Strip.box("SWAP").get_center())
	check(pages(dash) == Displays.FIRST and stage.open == [true, true, true, false] and stage.chosen == 1, "And back")
	stage.chosen = 0
	check(stage.find(Vector2(1300, 40)).x < 0, "The rest of the strip only shows")


func check_menu(dash: Node3D) -> void:
	var stage: Displays = dash.displays
	var one: Page = stage.screens[0]
	for i in Page.MENU:
		one.page = Page.MENU
		var cell := one._cell()
		press(dash, one.position + Vector2(20, 74) + Vector2(i % Page.COLUMNS + .5, i / Page.COLUMNS + .5) * cell)
		check(one.page == i, "The menu opens " + Page.NAMES[i])
	one.page = Page.MENU
	press(dash, one.position + Vector2(one.room.x * .5, 30))
	check(one.page == Page.MENU, "Beside its boxes nothing happens")
	one.page = Page.TACTICAL


func check_range(dash: Node3D) -> void:
	var stage: Displays = dash.displays
	var bank = game.panel.switches
	for page: int in Page.RANGED:
		stage.screens[0].page = page
		var before: int = bank.km
		press(dash, stage.screens[0].position + Page.RANGE_BOX.get_center())
		check(bank.km != before and stage.screens[0].page == page, "The arrows change the range on " + Page.NAMES[page])
	stage.screens[0].page = Page.TACTICAL
	key(KEY_J)
	for i in 40:
		game.move_camera(.05)
	var held: int = bank.km
	bank.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(bank.km != held, "The start-up names the same arrows")
	check(bank.parts.size() == 8 and bank.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")


# Every page draws, in each size of window, and the layers under it are its own.
func check_layers(dash: Node3D) -> void:
	var stage: Displays = dash.displays
	for i in [0, stage.below(0, 0)]:
		var one: Page = stage.screens[i]
		var first: int = one.page
		for page in Page.NAMES.size():
			one.page = page
			game.move_camera(0)
			check(one._chart.visible == (page == Page.CHART), "The chart lies under TSD-2 only: " + Page.NAMES[page])
			if page not in [Page.TFLIR, Page.DAS]:
				check(not one._video.visible, "No camera under " + Page.NAMES[page])
		one.page = first
	# One camera serves both infrared pages; one on a target comes first.
	stage.screens[0].page = Page.DAS
	stage.screens[1].page = Page.SURFACES
	stage.screens[stage.below(0, 1)].page = Page.STORES
	game.move_camera(0)
	check(stage.screens[0]._video.visible and stage.pod.mode == stage.Pod.AHEAD, "The DAS looks ahead")
	stage.screens[1].page = Page.TFLIR
	game.move_camera(0)
	check(stage.pod.mode != stage.Pod.AHEAD and not stage.screens[0]._video.visible, "The camera on a target comes first")
	for i in Displays.FIRST.size():
		stage.screens[i].page = Displays.FIRST[i]
	game.move_camera(0)


func check_missile(dash: Node3D) -> void:
	var stage: Displays = dash.displays
	stage._borrowed = Page.SURFACES
	stage.screens[1].page = Page.TFLIR
	stage.turn(1, 1)
	check(stage.screens[1].page == Page.SURFACES and stage._borrowed == -1, "A touch sends the missile view away")
	stage._borrowed = Page.SURFACES
	stage.screens[1].page = Page.TFLIR
	stage.turn(stage.below(1, 0), Displays.SWAP)
	check(stage._borrowed == -1 and stage.screens[1].page == Page.VISOR and stage.screens[stage.below(1, 0)].page == Page.SURFACES, "A page that moves during the flight leaves no camera behind")
	stage.turn(stage.below(1, 0), Displays.SWAP)
	stage.chosen = 0
	check(pages(dash) == Displays.FIRST, "All as before")


# --- The jet ----------------------------------------------------------------------------------------

func check_fuel(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var held := jet.fuel
	check(is_equal_approx(Systems.CELLS.values().reduce(func(sum, share) -> float: return sum + share), 1.0), "The tanks hold all the fuel")
	check(Systems.EMPTIED.size() == Systems.CELLS.size(), "Each tank runs dry in its turn")
	for share in [1.0, .7, .3, .05, 0.0]:
		jet.fuel = Systems.INTERNAL * share
		var cells := jet.cells()
		var sum := 0.0
		for tank in cells:
			sum += cells[tank] * Systems.INTERNAL * Systems.CELLS[tank]
			check(cells[tank] >= 0 and cells[tank] <= 1, "%s holds what fits" % tank)
		check(absf(sum - jet.fuel) < .1, "The picture shows %.2f of the fuel" % share)
	jet.fuel = Systems.INTERNAL * .7
	check(jet.cells()["LW"] == 0 and jet.cells()["RW"] == 0 and is_equal_approx(jet.cells()["F3R"], 1), "The wings run dry first and the feed tanks last")
	check(Systems.thousands(jet.weight()) == "42.1", "Weight in thousands of pounds: " + Systems.thousands(jet.weight()))
	jet.fuel = held


func check_engine(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var pushed := []
	for throttle in [0.0, .6, 1.0]:
		for i in 200:
			jet._engine(throttle, 1, .2, 1)
		pushed.append([jet.rpm, jet.fan, jet.thrust, jet.ftit, jet.flow, jet.oil])
	for i in 6:
		check(pushed[0][i] < pushed[1][i] and pushed[1][i] <= pushed[2][i], "Figure %d follows the throttle: %s" % [i, pushed])
	check(absf(pushed[2][2] - Systems.WET) < 1, "Full afterburner: %.0f percent" % pushed[2][2])
	check(jet.hydraulic.all(func(psi) -> bool: return absf(psi - Systems.PRESSURE) < 50), "Both hydraulic systems hold their pressure")
	for item in [[Vector2(1, 0), "FLPN", 1], [Vector2(0, 1), "STAB", -1]]:
		jet.stick = item[0]
		var moved: Array = jet.surfaces()[item[1]]
		jet.stick = Vector2.ZERO
		check(signf(moved[0] - jet.surfaces()[item[1]][0]) == item[2], "%s answers the stick: %s" % [item[1], moved])


func check_messages(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	jet.faults.clear()
	check(jet.messages().is_empty() and not jet.caution(0), "Nothing to say")
	jet.faults = {"SKIN": 9.0, "GEN": 3.0, "PTMS": 5.0, "FIRE": 1.0}
	check(jet.messages().map(func(row) -> String: return row[0]) == ["ENGINE FIRE", "PTMS HOT", "GENER LOW", "LO DEGRADED"],
		"Warnings first, then cautions, the newest first, then advisories: %s" % [jet.messages()])
	jet.faults = {"BRAKE": 1.0}
	check(not jet.caution(1), "The parking brake is no fault")
	jet.faults.clear()
	jet.condition = .28
	jet.burning = true
	var states := jet._states()
	check(states["FIRE"] and states["ENGINE"] and states["FCS FAIL"] and not states["FCS DEGD"], "A wounded jet")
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


# The parts of the shared texture keep apart.
func check_atlas() -> void:
	var parts := [Faces.AHEAD, Faces.ASIDE, Faces.STANDBY, Faces.BRAKES]
	for i in parts.size():
		check(Rect2(Vector2.ZERO, Faces.SHEET).encloses(parts[i]), "Part %d fits on the sheet" % i)
		for j in i:
			check(not parts[i].intersects(parts[j]), "Parts %d and %d keep apart" % [i, j])


func check_lights(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	jet.faults.clear()
	dash.picture.now = 0.0
	dash._lights(true, 1)
	check(dash.caution != null and dash.caution.emission_energy_multiplier < .1, "The caution light is dark")
	jet.faults["FIRE"] = 0.0
	dash._lights(true, 1)
	check(dash.caution.emission_energy_multiplier > 2, "It burns with a warning")
	jet.faults.clear()


func check_levers(dash: Node3D) -> void:
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var up: Transform3D = dash.moving["Handle GEAR"].transform
	check(dash.wheels == 0 and dash.picture.systems.flaps == 0, "Clean")
	game.effects.gear_down = true
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and is_equal_approx(dash.picture.systems.flaps, Systems.FLAPS), "The flaps come with the wheels")
	var handle: MeshInstance3D = dash.moving["Handle GEAR"]
	var box := handle.mesh.get_aabb()
	var tip := Vector3(box.get_center().x, box.get_center().y, box.end.z)
	check((handle.transform * tip).y < (up * tip).y - .005, "Down is down")
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	# The throttle slides along its slot without turning.
	var held: float = game.plane.throttle
	var places := []
	for throttle in [0.0, 1.0]:
		game.plane.throttle = throttle
		for i in 100:
			dash.fly(game, .05, 1, 1)
		places.append(dash.moving["Throttle"].transform)
	game.plane.throttle = held
	var way: Vector3 = places[1].origin - places[0].origin
	check(way.z < -.09 and way.length() < .13 and places[0].basis.is_equal_approx(places[1].basis), "Full power is forward: %s" % way)
	check(dash.moving.has("Stick") and not dash.moving.has("Throttle L"), "A stick, and one throttle for one engine")
	# Switches: the arming one is up when armed.
	for armed in [false, true]:
		dash.picture.nav.armed = armed
		for i in 40:
			dash.operate(game.panel.switches.states(), 1, -1, .05)
		places[int(armed)] = dash.moving["Switch ARM"].transform
	dash.picture.nav.armed = false
	var lever: AABB = dash.moving["Switch ARM"].mesh.get_aabb()
	var end := lever.get_center() + Vector3(0, 0, lever.size.z * .5) if lever.size.z > lever.size.y else lever.get_center() + Vector3(0, lever.size.y * .5, 0)
	check((places[1] * end).y > (places[0] * end).y, "MASTER ARM is up when armed")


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
		check(not pit.dashboard.visor.visible, "No symbols over the switches")
		var lever: Node3D = bank.parts[step]
		var before := lever.transform
		key(KEY_1 + step)
		for i in 30:
			game.move_camera(.05)
		if step == 2:
			check(pit.dashboard.displays.screens[1].page == Page.POWER, "The engine page watches the start")
		check(not lever.transform.is_equal_approx(before), "Switch %d moves" % (step + 1))
		for i in 60:
			game.move_camera(.05)
	check(not bank.cold and pit.panel.powered and pages(pit.dashboard) == Displays.FIRST, "Ready to go, the pages as they were")
	pit.select_aircraft("Mirage")
	check(pit.optics.get_node("Left").is_visible_in_tree() and not pit.panel.digital, "The next jet has its mirrors")
