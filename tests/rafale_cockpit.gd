extends "res://tests/cockpit_systems.gd"
## The Rafale cockpit: two touch displays with the large one between them, the touch panel, four small
## windows, the wide head-up display, lamps, switches, three mirrors in the bow and a closed shell.
const Page := preload("res://flight/cockpit/rafale_page.gd")
const Level := preload("res://flight/cockpit/rafale_level.gd")
const Systems := preload("res://flight/cockpit/rafale_systems.gd")
const Faces := preload("res://flight/cockpit/rafale_faces.gd")
const Displays := preload("res://flight/cockpit/rafale_displays.gd")
const Station := preload("res://flight/cockpit/rafale.gd")
const Situation := preload("res://flight/cockpit/rafale_pages/situation.gd")
const Signs := preload("res://flight/cockpit/rafale_pages/signs.gd")
const Wings := preload("res://flight/cockpit/rafale_pages/stores.gd")
const Stores := preload("res://flight/airframe/rafale_stores.gd")
const Stroke := Signs.Stroke
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const Cannon := preload("res://flight/gunnery/cannon.gd")
const Sortie := preload("res://flight/campaign/sortie/sortie.gd")
const WINDOWS := {"LeftDisplay": "LEFT", "RightDisplay": "RIGHT", "LevelDisplay": "HLD", "TouchPanel": "TOUCH",
	"PilotWindow": "PILOT", "StandbyDisplay": "STANDBY", "EngineWindow": "ENGINE", "RadioWindow": "RADIO"}
## The lamps that burn with a fault of the same name.
const FAULTS := ["FIRE LEFT", "FIRE RIGHT", "FIRE APU", "CAUTION FUEL", "CAUTION OXY", "CAUTION BINGO", "CAUTION FCS", "CAUTION GAIN",
	"CAUTION HYD", "CAUTION GEN L", "CAUTION GEN R"]
const STATES := ["WARN", "TF", "AUTO GUID", "CAUTION HOOK DOWN", "HOOK", "GEAR LEFT", "GEAR NOSE", "GEAR RIGHT", "APU", "FCS TEST"]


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
	game.effects.trim.airframe = "Rafale" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The Rafale needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	check_model(dash)
	check_view(pit)
	rails = 32
	check_closed(dash)
	check_corners(dash)
	check_probe(dash)
	check_planes(dash)
	check_clear(dash)
	check_glass(dash)
	check_atlas(dash)
	check_phases(dash)
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	check_pages(dash)
	check_level(dash)
	check_touch_panel(dash)
	key(KEY_J)
	check_engines(dash)
	check_fuel(dash)
	check_controls(dash)
	check_messages(dash)
	check_flight(dash)
	check_stores(dash)
	check_lamps(dash)
	check_levers(dash)
	check_night(dash)
	check_mirrors(pit)
	check_start(pit)
	print("Rafale cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# --- The model ------------------------------------------------------------------------------------

func check_model(dash: Node3D) -> void:
	for title in ["Stick", "Throttle", "Handle GEAR", "Switch BATT", "Switch POWER", "Switch START", "Switch BRAKE", "Switch RADAR"]:
		check(dash.moving.has(title), "In the model: " + title)
	for title: String in FAULTS + STATES:
		check(dash.lamps.has(title) and not dash.lamps[title].is_empty(), "Lamp in the model: " + title)
	for id: String in WINDOWS:
		check(dash.has_node(id) and dash.get_node(id).is_visible_in_tree(), "Lit window: " + id)
	check(dash.has_node("CombinerHUD"), "Head-up display")
	check(dash.engines == 2 and not dash.moving.has("Throttle L"), "One lever for two engines")


# What the pilot sees without a move of the head.
func check_view(pit: Node3D) -> void:
	var dash: Node3D = pit.dashboard
	for part in ["LeftDisplay", "RightDisplay", "LevelDisplay", "CombinerHUD"]:
		check(game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	var crown: MeshInstance3D = pit.optics.get_node("Crown")
	var room := Rect2(Vector2.ZERO, screen.size)
	var points := crown.mesh.get_faces()
	var seen := 0
	for point in points:
		var at: Vector3 = crown.global_transform * point
		seen += int(game.camera.is_position_in_frustum(at) and room.has_point(game.camera.unproject_position(at)))
	check(points.size() > 6 and seen > points.size() * .97, "The upper mirror is in view: %d of %d corners" % [seen, points.size()])
	for side in ["Left", "Right"]:
		check(game.camera.is_position_in_frustum(pit.optics.get_node(side + "/Glass").global_position), "And the one beside it: " + side)


# Below the sills nothing is open, from behind the seat to the windscreen.
func check_corners(dash: Node3D) -> void:
	const WALL := 480 # Where the rays go through the plane of the sill, mm from the middle.
	const SWAY := .012 # The head is never quite still.
	for eye: Vector3 in [Vector3.ZERO, Vector3(-SWAY, SWAY, 0), Vector3(SWAY, SWAY, 0), Vector3(-.10, .04, -.04), Vector3(.10, .04, -.04)]:
		var shell := drawn_from(dash, eye, 1000)
		var open := []
		for back in range(-700, 401, 20):
			var sill := 292 if back > -480 else 372 # The windscreen reaches lower.
			for down in range(sill, 900, 6):
				for side in [-1, 1]:
					var spot := Vector3(side * WALL, -down, back) * .001
					# A ray exactly along the seam of two faces meets neither, so a twentieth of a millimetre beside it decides.
					if [Vector3.ZERO, Vector3(0, .00003, .00005)].all(func(off: Vector3) -> bool:
							return shell.intersect_ray(eye * 1000, (spot + off - eye).normalized()).is_empty()):
						open.append(spot)
		check(open.is_empty(), "Closed below the sills: open at %d places seen from %s, as at %s" % [open.size(), eye, open[0] if open else null])


# The refuelling probe stands on the fuselage and points straight ahead, not at the pilot.
func check_probe(dash: Node3D) -> void:
	var bow: Mesh = dash.get_node("Canopy").mesh
	var sheets := {}
	for i in bow.get_surface_count():
		var sheet := ArrayMesh.new()
		sheet.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, bow.surface_get_arrays(i))
		sheets[bow.surface_get_material(i).resource_name] = sheet
	if not sheets.has("Primer") or not sheets.has("Molded resin"):
		check(false, "The refuelling probe has a mast and a soft tip")
		return
	var mast: AABB = sheets["Primer"].get_aabb()
	var tip: AABB = sheets["Molded resin"].get_aabb()
	check(tip.end.z < mast.position.z, "The tip of the probe is ahead of all the rest")
	check(tip.get_center().x > .5 and tip.end.x < mast.end.x, "The nozzle runs straight ahead of the elbow, not inward")
	check(absf(tip.get_center().y) < .05, "The nozzle is at the height of the eyes")
	var foot := Vector3.ZERO
	for spot: Vector3 in sheets["Primer"].surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
		if spot.y < foot.y:
			foot = spot
	var hull: TriangleMesh = sheets["Side panels"].generate_triangle_mesh()
	var ground := hull.intersect_ray(foot + Vector3(0, .1, 0), Vector3.DOWN)
	check(not ground.is_empty() and absf(ground.position.y - foot.y) < .1, "The mast stands on the fuselage")


# Nothing of the panel stands between the pilot and the pictures.
func check_clear(dash: Node3D) -> void:
	var bodies := {}
	for part in ["Panel", "Consoles", "Seat"]:
		bodies[part] = dash.get_node(part).mesh.generate_triangle_mesh()
	for id: String in WINDOWS:
		var glass: Node3D = dash.get_node(id)
		var size: Vector2 = glass.mesh.size
		# The words of the side displays end above the edge of their housing.
		var low := Page.WORDS / 512 - .5 if id in ["LeftDisplay", "RightDisplay"] else .47
		var spots := [Vector2.ZERO, Vector2(-.47, -.47), Vector2(.47, -.47), Vector2(-.47, low), Vector2(.47, low)]
		if id == "LevelDisplay":
			var foot := .5 - Situation.NARROW * .5 - .01
			spots = [Vector2.ZERO, Vector2(-.48, -.48), Vector2(.48, -.48), Vector2(-foot, .48), Vector2(foot, .48)]
		for spot: Vector2 in spots:
			var at: Vector3 = glass.transform * Vector3(spot.x * size.x, -spot.y * size.y, 0)
			for part: String in bodies:
				check(bodies[part].intersect_segment(Vector3.ZERO, at * .9995).is_empty(), "%s covers %s at %s" % [part, id, spot])


# --- Head-up display and small windows ------------------------------------------------------------

func check_glass(dash: Node3D) -> void:
	var faces: Faces = dash.faces
	var glass: Node3D = dash.get_node("CombinerHUD")
	# A point of the glass and the world behind it lie on one line from the eye.
	for eye in [Vector3.ZERO, Vector3(.015, -.01, .01)]:
		for way: Vector3 in [Vector3.FORWARD, Vector3(.08, .06, -1).normalized(), Vector3(-.1, -.08, -1).normalized(), Vector3(.02, -.17, -1).normalized()]:
			var at := Faces.through(way, eye) / Faces.SCALE
			var spot: Vector3 = glass.transform * Vector3(at.x, -at.y, 0)
			check((spot - eye).angle_to(way) < .002, "Symbols cover what they mark: %s from %s" % [way, eye])
	check(Faces.through(Vector3.BACK) == Vector2.INF, "Nothing behind the pilot")
	# The ladder climbs with the world: five degrees of pitch are five degrees on the glass.
	var see = dash.picture
	var before := [see.frame, see.heading, see.path]
	for pitch in [0.0, 5.0, -7.0]:
		see.frame = Basis(Vector3.RIGHT, deg_to_rad(pitch))
		var level := faces._on_glass(see.frame.transposed() * Vector3.FORWARD)
		var nose := faces._on_glass(Vector3.FORWARD)
		check(absf((level.y - nose.y) / Faces.DEGREE_ - pitch) < .35 and absf(level.x) < .5, "The horizon at %d degrees of pitch: %s" % [pitch, level - nose])
	see.frame = before[0]
	# Everything that keeps its place lies inside the frame of the glass.
	for spot: Vector2 in [Vector2(-254, -200), Vector2(-158, -162), Vector2(0, -272), Vector2(104, -246), Vector2(-292, 90), Vector2(-292, 176), Vector2(300, 106),
			Vector2(-338, -48), Vector2(-338, 33), Vector2(326, -20), Vector2(248, 176), Vector2(0, 230), Faces.RING + Vector2(Faces.RADIUS + 9, 0), Faces.RING - Vector2(0, Faces.RADIUS + 9)]:
		check(Faces.on_pane(spot), "On the glass: %s" % spot)
	check(not Faces.on_pane(Vector2(-300, -200)) and not Faces.on_pane(Vector2(330, 200)), "The corners are cut")
	check(faces.bracket(16, dash.picture.systems.on_speed) == 0 and faces.bracket(12, dash.picture.systems.on_speed) > 0, "The brackets stand level at 16 degrees")


# The windows of the shared texture keep apart and have the shape of their glass.
func check_atlas(dash: Node3D) -> void:
	var parts := {"HUD": Faces.ARCH, "TouchPanel": Faces.TOUCH, "PilotWindow": Faces.PILOT, "StandbyDisplay": Faces.STANDBY, "EngineWindow": Faces.ENGINE, "RadioWindow": Faces.RADIO}
	for id: String in parts:
		check(Rect2(Vector2.ZERO, Faces.SHEET).encloses(parts[id]), id + " fits on the sheet")
		for other: String in parts:
			check(id == other or not parts[id].intersects(parts[other]), "%s keeps apart from %s" % [id, other])
		if id != "HUD":
			var size: Vector2 = dash.get_node(id).mesh.size
			check(absf(size.aspect() / parts[id].size.aspect() - 1) < .03, "%s has the shape of its glass: %.3f and %.3f" % [id, size.aspect(), parts[id].size.aspect()])
	check(dash.displays.size == Vector2i(1792, 834) and dash.displays.screens.size() == 3, "Three pictures on one sheet")
	check(absf(dash.get_node("LevelDisplay").mesh.size.aspect() / Situation.PAGE.aspect() - 1) < .03, "The large display too")


# --- Displays ---------------------------------------------------------------------------------------

func pages(dash: Node3D) -> Array:
	return [dash.displays.screens[0].page, dash.displays.screens[1].page]


# The pages follow the flight, but never against the pilot.
func check_phases(dash: Node3D) -> void:
	var panel = dash.faces.panel
	var before := [panel.clearance_ft, panel.speed_kt, dash.wheels]
	var screens: Array = dash.displays.screens
	var stand := func(feet: int, knots: int) -> void:
		panel.clearance_ft = feet
		panel.speed_kt = knots
		dash._change_pages()
	for i in 2:
		screens[i].page = Station.PHASES[0][i]
	dash._phase = 0
	stand.call(10, 0)
	check(pages(dash) == [Page.COMPASS, Page.ENGINE], "Rose and engines on the ground")
	stand.call(10, 160)
	check(pages(dash) == Station.PHASES[0], "They stay during the run")
	stand.call(80, 180)
	check(pages(dash) == [Page.COMPASS, Page.STORES], "Rose and stores in the air")
	stand.call(20, 140)
	check(pages(dash) == Station.PHASES[1], "They stay until the jet has slowed down")
	stand.call(8, 60)
	check(pages(dash) == Station.PHASES[0], "And change after the landing")
	stand.call(80, 180)
	screens[1].page = Page.FUEL
	stand.call(8, 60)
	check(pages(dash) == [Page.COMPASS, Page.FUEL], "The page that the pilot chose stays: %s" % [pages(dash)])
	screens[1].page = Page.ENGINE
	stand.call(80, 180)
	# The deck of the carrier lies high above the water.
	dash.wheels = 1.0
	stand.call(72, 0)
	check(pages(dash) == Station.PHASES[0], "On the deck as on the ground: %s" % [pages(dash)])
	dash.wheels = before[2]
	stand.call(before[0], before[1])


# Point of the glass of a display on the screen, in its sides.
func on_display(dash: Node3D, side: int, at: Vector2) -> Vector2:
	var glass: Node3D = dash.get_node(dash.monitors[side])
	return game.camera.unproject_position(glass.global_transform * Vector3((at.x - .5) * dash._tube(side).x, (.5 - at.y) * dash._tube(side).y, 0))


func press(dash: Node3D, side: int, at: Vector2) -> void:
	check(game.panel.touch(game.camera, on_display(dash, side, at)), "%s takes the touch at %s" % [dash.monitors[side], at])


func check_pages(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	for part in dash.monitors:
		check(game.camera.is_position_in_frustum(dash.get_node(part).global_position), "J brings into view: " + part)
	for side in 2:
		var one: Page = screens[side]
		var reached := {}
		one.page = Page.STORES
		for i in 4: # The words above.
			press(dash, side, Vector2(70 + i * 124, 24) / 512)
			check(one.page == one.menu()[i][1] and one.menu()[i][2], "Display %d, word %s opens %s" % [side, one.menu()[i][0], Page.NAMES[one.page]])
			check(one.menu().filter(func(row: Array) -> bool: return row[2]).size() == 1, "One word marks the page")
			reached[one.page] = true
		one.page = Page.ENGINE
		for i in Page.SYSTEMS.size(): # The blue ones below.
			press(dash, side, Vector2(64 + i * 96, Page.WORDS - 8) / 512)
			check(one.page == Page.SYSTEMS[i], "Display %d, blue word %d opens %s" % [side, i, Page.NAMES[Page.SYSTEMS[i]]])
			reached[one.page] = true
		check(reached.size() == Page.NAMES.size(), "The words lead to every page: %s" % [reached.keys()])
		one.page = Page.HYDRO
		press(dash, side, Vector2(70 + 3 * 124, 24) / 512)
		press(dash, side, Vector2(70 + 2 * 124, 24) / 512)
		check(one.page == Page.HYDRO, "SYS brings back the last system")
		one.page = Page.STORES
		press(dash, side, Vector2(.5, .5))
		check(one.page == Page.STORES + 1, "The glass turns the page")
		press(dash, side, Vector2(.5, .93))
		check(one.page == Page.HYDRO, "And the blue words come first where they stand")
	for page in Page.NAMES.size():
		screens[0].page = page
		game.move_camera(0)
		check(screens[0]._video.visible == (page == Page.SENSOR) and not screens[0]._chart.visible, "Layers of " + Page.NAMES[page])
	# The keyboard turns them too.
	screens[0].page = Page.FUEL
	screens[1].page = Page.FUEL
	key(KEY_MINUS)
	check(screens[0].page == Page.FUEL + 1, "- turns the left display")
	key(KEY_EQUAL)
	check(screens[1].page == Page.FUEL + 1, "= turns the right display")
	# A display behind the pilot takes no clicks.
	var glass: Node3D = dash.get_node(dash.monitors[0])
	var ahead_: Transform3D = game.camera.global_transform
	var spot := on_display(dash, 0, Vector2(.5, .5))
	game.camera.global_transform = Transform3D(ahead_.basis.rotated(ahead_.basis.y.normalized(), PI), ahead_.origin)
	check(dash._place(game.camera, 0, game.camera.unproject_position(glass.global_position)) == Vector2.INF, "No clicks behind the pilot")
	game.camera.global_transform = ahead_
	check(dash._place(game.camera, 0, spot).distance_to(Vector2(.5, .5)) < .01, "And the middle of the glass ahead")


func check_level(dash: Node3D) -> void:
	var one: Level = dash.displays.level
	var bank = game.panel.switches
	var place := func(title: String) -> Vector2: return Situation.box(Situation.EDGE_KEYS.find(title)).get_center() / Situation.PAGE
	for i in Situation.EDGE_KEYS.size():
		var box := Situation.box(i)
		for y in [box.position.y, box.end.y]:
			check(box.position.x > 384 - Situation.half(y) + 2 and box.end.x < 384 + Situation.half(y) - 2, "%s stands on the narrowing glass" % Situation.EDGE_KEYS[i])
		check(Situation.hit(box.get_center()) == i, "Its place answers: " + Situation.EDGE_KEYS[i])
	for title: String in one.layers:
		var before: bool = one.layers[title]
		press(dash, Displays.MIDDLE, place.call(title))
		check(one.layers[title] != before, "%s changes what the picture shows" % title)
		game.move_camera(.05)
		press(dash, Displays.MIDDLE, place.call(title))
		check(one.layers[title] == before, "And back: " + title)
	press(dash, Displays.MIDDLE, place.call("PIC"))
	game.move_camera(.05)
	check(one.page == Level.PICTURE and one._video.visible and not one._chart.visible, "PIC shows the camera")
	press(dash, Displays.MIDDLE, place.call("PIC"))
	game.move_camera(.05)
	check(one.page == Level.SITUATION and one._chart.visible and not one._video.visible, "And the picture of the situation again")
	press(dash, Displays.MIDDLE, Vector2(.5, .5))
	check(one.page == Level.SITUATION, "The glass between the keys does nothing")
	var km: int = bank.km
	press(dash, Displays.MIDDLE, place.call("RNG"))
	check(bank.km != km, "RNG changes the range")
	km = bank.km
	bank.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(bank.km != km, "The start-up names the same key")
	check(bank.parts.size() == 8 and bank.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")
	# The strip below the arc.
	var feet: int = dash.faces.panel.altitude_ft
	for step in [[0, 2000], [1600, 2000], [1700, 5000], [30000, 40000], [58000, 60000]]:
		dash.faces.panel.altitude_ft = step[0]
		check(Situation.ceiling(dash.picture) == step[1], "At %d feet the side view reaches up to %d" % step)
	dash.faces.panel.altitude_ft = feet


func check_touch_panel(dash: Node3D) -> void:
	var faces: Faces = dash.faces
	var gun: Node = game.cannon
	var screens: Array = dash.displays.screens
	var touch := func(index: int) -> void:
		press(dash, Displays.TOUCH, Vector2((index % 3 + .5) / 3, (index / 3 + .5) / 3 * Faces.ROWS / Faces.TOUCH.size.y))
		for i in 3: # The key acts in the first frame, and the pictures follow.
			game.move_camera(.05)
	for i in 9:
		check(Faces.key_at(Vector2((i % 3 + .5) / 3, (i / 3 + .5) / 3 * Faces.ROWS / Faces.TOUCH.size.y)) == i, "Key %d has its place" % i)
	check(Faces.key_at(Vector2(.5, .95)) == -1, "The clock is no key")
	check(game.state == game.FLYING, "The jet is under way")
	touch.call(3)
	check(gun.armed and gun.mode != gun.Weapon.MAVERICK and screens[1].page == Page.STORES, "A/A arms a weapon for the air and shows the stores")
	check(Faces.mode(dash.picture) == "A/A" and faces.active(3) and not faces.active(7), "And its key lights up")
	var first: int = gun.mode
	touch.call(3)
	check(gun.mode != first and gun.mode != gun.Weapon.MAVERICK and gun.armed, "Again: the next one")
	touch.call(4)
	check(gun.mode == gun.Weapon.MAVERICK and Faces.mode(dash.picture) == "A/S", "A/S takes the one for the ground")
	touch.call(7)
	check(gun.mode == gun.Weapon.SAFE and screens[0].page == Page.COMPASS, "FPL makes them safe and shows the course")
	touch.call(6)
	check(screens[1].page == Page.HYDRO, "APP shows gear and hook")
	var radar: bool = game.panel.switches.radar
	touch.call(5)
	check(game.panel.switches.radar != radar and faces.active(5) == radar, "EMC silences the radar")
	touch.call(5)
	check(game.panel.switches.radar == radar, "And lets it work again")
	touch.call(8)
	check(faces.second, "The arrow brings the other nine keys")
	for i in 8:
		touch.call(i)
		check(Page.NAMES[screens[1].page] == Faces.KEYS[1][i] and faces.active(i), "%s opens its page on the right display" % Faces.KEYS[1][i])
	touch.call(8)
	check(not faces.second, "And back")


# --- The jet ----------------------------------------------------------------------------------------

func check_engines(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var pushed := []
	for throttle in [0.0, .6, 1.0]:
		for i in 200:
			jet._engine(throttle, 1, .2, 1)
		pushed.append([jet.fan[0], jet.egt[0], jet.core[0], jet.supply[0]])
	for i in 4:
		check(pushed[0][i] < pushed[1][i] and pushed[1][i] < pushed[2][i], "Figure %d follows the throttle: %s" % [i, pushed])
	check(pushed[2][0] < 104 and pushed[2][1] < 1000 and pushed[2][2] < 104, "Full power stays on the arcs: %s" % [pushed[2]])
	check(absf(jet.bar(0) - 350) < 15, "The hydraulics of the Rafale work at 350 bar: %d" % jet.bar(0))


func check_fuel(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var held := jet.fuel
	var tanks := jet.outside
	check(is_equal_approx(Systems.CELLS.values().reduce(func(sum, share) -> float: return sum + share), 1.0), "The tanks hold all the fuel")
	for share in [1.0, .7, .3, .05, 0.0]:
		jet.fuel = jet.INTERNAL * share
		var cells := jet.cells()
		var sum := 0.0
		for tank: String in cells:
			sum += cells[tank]
			check(cells[tank] >= 0 and cells[tank] <= Systems.room(tank) + .01, "%s holds what fits" % tank)
		check(absf(sum - jet.fuel) < .1 and absf(jet.sides().x + jet.sides().y - jet.fuel) < .1, "The page shows %.2f of the fuel" % share)
	jet.fuel = jet.INTERNAL * .7
	check(jet.cells()["WING L"] == 0 and is_equal_approx(jet.cells()["FEEDER L"], Systems.room("FEEDER L")), "The wings run dry first and the feeders last")
	# Tanks under the wings or the belly give theirs before all others.
	jet.hang([true, false, true])
	jet.fuel = jet.INTERNAL + 500
	check(is_equal_approx(jet.spare(), .25) and is_equal_approx(jet.cells()["WING R"], Systems.CELLS.WING * .498 * jet.INTERNAL), "Drop tanks first: %.2f" % jet.spare())
	jet.hang(tanks)
	jet.fuel = held


# The surfaces on the HYDR page move with the stick.
func check_controls(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var before := jet.stick
	jet.stick = Vector2.ZERO
	var rest := jet.surfaces()
	jet.stick = Vector2(0, 1)
	var pull := jet.surfaces()
	check(pull.INNER[0] < rest.INNER[0] and pull.CANARD[0] > rest.CANARD[0], "A pull lifts the elevons and the nose of the canards")
	jet.stick = Vector2(1, 0)
	var roll := jet.surfaces()
	check(roll.OUTER[0] > rest.OUTER[0] and roll.OUTER[1] < rest.OUTER[1], "A roll to the right lowers the left elevons and lifts the right ones")
	jet.stick = before


func check_messages(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	jet.faults.clear()
	check(jet.messages().is_empty(), "Nothing to say")
	jet.faults = {"SKIN": 9.0, "CAUTION GEN R": 3.0, "CAUTION BINGO": 5.0, "FIRE RIGHT": 1.0}
	check(jet.messages().map(func(row) -> String: return row[0]) == ["R ENG FIRE", "BINGO", "GEN RIGHT", "AIRFRAME"],
		"Warnings first, then cautions, the newest first, then advisories: %s" % [jet.messages()])
	jet.faults.clear()
	jet.condition = .28
	jet.burning = true
	var states := jet._states()
	check(states["FIRE RIGHT"] and states["FIRE APU"] and states["CAUTION GAIN"] and states["CAUTION OXY"] and not states["FIRE LEFT"], "A wounded jet")
	jet.condition = 1.0
	jet.burning = false
	for title in Systems.WORDS:
		check(jet._states().has(title), "Something can cause " + title)


# What the displays say follows the flight.
func check_flight(dash: Node3D) -> void:
	var see = dash.picture
	var jet: Systems = see.systems
	var plane = game.plane
	var before := [plane.position, plane.speed, plane.yaw, see.nav.route, see.nav.guidance, jet.held, jet.pace, jet.parked]
	plane.speed = 200.0
	plane.yaw = -deg_to_rad(70)
	plane.position.y = 1500
	game.move_camera(.05)
	check(Signs.degrees(see.heading) == 70 and absi(Signs.ground_speed(see) - 389) <= 1, "Heading and speed: %d, %d" % [Signs.degrees(see.heading), Signs.ground_speed(see)])
	check(absf(jet.mach - .6) < .03, "Mach: %.2f" % jet.mach)
	var here := Vector2(see.position.x, see.position.z)
	check(is_equal_approx(Signs.bearing(see, here + Vector2(1000, 0)), PI / 2) and is_equal_approx(Signs.time_to(see, here + Vector2(0, -2000)), 10), "East is at 90 degrees, and two kilometres take ten seconds")
	check(Signs.clock(23.99, 60) == "00:00:24", "Past midnight: " + Signs.clock(23.99, 60))
	var base := Signs.home(see)
	check(base.size() == 2 and Signs.fields(see).values().all(func(at: Vector2) -> bool: return here.distance_to(at) >= here.distance_to(base[1])), "The magenta course leads to the nearest field: %s" % [base])
	# A contact keeps its place on both pictures.
	var at := Signs.project(here + Vector2(sin(see.heading), -cos(see.heading)) * see.nav.km * 500.0, see, Vector2(384, 372), 292.0)
	check(at.distance_to(Vector2(384, 372 - 146)) < 1, "Half the range straight ahead lies halfway to the rim: %s" % at)
	# The automatic pilot has the jet while nobody holds the stick.
	jet.parked = false
	jet.held = 0
	check(not jet.alone() and not dash.faces.holds().has(true), "In the hands of the pilot")
	jet.held = 5
	jet.pace = 0
	check(jet.alone() and dash.faces.holds()[2] and dash._lit("AUTO GUID"), "It holds the speed, and its lamp burns")
	plane.position = before[0]
	plane.speed = before[1]
	plane.yaw = before[2]
	jet.held = before[5]
	jet.pace = before[6]
	jet.parked = before[7]


# The page shows what hangs from the jet, and what has left it.
func check_stores(dash: Node3D) -> void:
	var see = dash.picture
	var before := [see.stations, see.weapons]
	see.stations = PackedInt32Array(Stores.DEFAULT)
	see.weapons = [{"name": "GUN", "code": "GUN", "count": 500, "carried": true, "selected": false}, {"name": "AIM-9X", "code": "AIM9X", "count": 4, "carried": true, "selected": true},
		{"name": "AIM-120", "code": "AIM120", "count": 2, "carried": true, "selected": false}, {"name": "AGM-65", "code": "AGM65", "count": 6, "carried": true, "selected": false}] as Array[Dictionary]
	check(Wings.manifest(see) == PackedStringArray(["4 MICA", "2 AASM X3", "2 METEOR", "1 DROP TANK", "1 TARGET POD"]), "All aboard: %s" % [Wings.manifest(see)])
	check(Wings.called(see, see.weapons[1]) == "MICA" and Wings.called(see, see.weapons[2]) == "METEOR" and Wings.called(see, see.weapons[3]) == "AASM X3", "By the names of this jet")
	# A mission of the campaign hands out one kind for the ground, which borrows the shape of another.
	var gun: Cannon = game.cannon
	var usual := gun.profile(gun.Weapon.MAVERICK)
	var other := Picture.new()
	other.stations = see.stations
	for title: String in ["AASM", "Exocet"]:
		gun.carry(Sortie.STORES[title])
		other._stores(gun)
		var words := Wings.called(other, other.weapons[3])
		check(words == title.to_upper(), "The campaign's %s: %s" % [title, words])
	gun.carry(usual)
	see.weapons[1].count = 3
	check(Wings.gone(see, 0) and not Wings.gone(see, 9) and not Wings.gone(see, 1), "The outer missile at the left leaves first")
	see.weapons[1].count = 0
	see.weapons[3].count = 3
	check([0, 1, 8, 9].all(func(i: int) -> bool: return Wings.gone(see, i)) and Wings.gone(see, 2) and not Wings.gone(see, 7), "And the bombs of one rack before the other")
	check(not Wings.gone(see, 4) and not Wings.gone(see, 5), "Tank and pod stay")
	for i in see.stations.size():
		for code in Stores.STATIONS[i]:
			check(not Wings.label(code).is_empty() and Wings.label(code).length() < 13, "A name for store %d" % code)
	check(Wings.PLACES.size() == Stores.KIT.parts.size(), "A place for each of the ten stations")
	see.stations = before[0]
	see.weapons = before[1]


# --- Lamps and levers ---------------------------------------------------------------------------------

func burns(dash: Node3D, title: String) -> bool:
	return dash.lamps[title].all(func(bulb: StandardMaterial3D) -> bool: return bulb.emission_energy_multiplier > 1)


func check_lamps(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	jet.faults.clear()
	dash.displays.screens[0].awake = 60.0
	dash.picture.now = 0.0
	dash._lights(true, 1)
	for title: String in FAULTS + ["WARN"]:
		check(not burns(dash, title), "Dark without a fault: " + title)
	for title: String in FAULTS:
		jet.faults = {title: 0.0}
		dash._lights(true, 1)
		check(burns(dash, title), "Its caption burns: " + title)
		check(FAULTS.all(func(other: String) -> bool: return other == title or not burns(dash, other)), "And no other: " + title)
		dash._lights(false, 1)
		check(not burns(dash, title), "Not without power: " + title)
	jet.faults = {"FIRE RIGHT": 0.0}
	dash._lights(true, 1)
	check(burns(dash, "WARN"), "The attention lamp burns with a warning")
	jet.faults.clear()
	var before := [jet.hook, dash.wheels, jet.apu]
	jet.hook = true
	dash.wheels = 1.0
	jet.apu = 60.0
	dash._lights(true, 1)
	check(["HOOK", "CAUTION HOOK DOWN", "GEAR LEFT", "GEAR NOSE", "GEAR RIGHT", "APU"].all(func(title: String) -> bool: return burns(dash, title)), "Hook, wheels and auxiliary power")
	jet.hook = false
	dash.wheels = .5
	jet.apu = 0.0
	dash._lights(true, 1)
	check(["HOOK", "CAUTION HOOK DOWN", "GEAR LEFT", "GEAR NOSE", "GEAR RIGHT", "APU"].all(func(title: String) -> bool: return not burns(dash, title)), "All out again, and the wheels are not locked yet")
	jet.hook = before[0]
	dash.wheels = before[1]
	jet.apu = before[2]
	dash._lights(true, 1)


func check_levers(dash: Node3D) -> void:
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var handle: MeshInstance3D = dash.moving["Handle GEAR"]
	var up := handle.transform
	check(dash.wheels == 0 and not dash._lit("GEAR NOSE"), "Clean")
	game.effects.gear_down = true
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and dash._lit("GEAR NOSE") and not handle.transform.is_equal_approx(up), "The gear handle moves with the wheels")
	var box := handle.mesh.get_aabb()
	var tip := Vector3(box.get_center().x, box.get_center().y, box.end.z)
	check((handle.transform * tip).y < (up * tip).y, "Down is down")
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	# The lever and the stick follow the pilot.
	var rest: Transform3D = dash.moving["Throttle"].transform
	var held: float = game.plane.throttle
	game.plane.throttle = 1.0 if held < .5 else 0.0
	for i in 60:
		dash.fly(game, .05, 1, 1)
	check(not dash.moving["Throttle"].transform.is_equal_approx(rest), "The throttle moves")
	game.plane.throttle = held
	# The handle of the parking brake slides out of its house, straight along its rod.
	var states: Array = game.panel.switches.states()
	var brake: Node3D = dash.moving["Switch BRAKE"]
	var places := []
	for set_ in [true, false]:
		states[3] = set_
		for i in 40:
			dash.operate(states, 1, -1, .05)
		places.append(brake.transform)
	check(absf(places[0].origin.distance_to(places[1].origin) - Station.SLIDE) < .001 and places[0].basis.is_equal_approx(places[1].basis), "The brake handle slides")
	check(places[0].origin.length() < places[1].origin.length(), "Pulled, it comes toward the pilot: %s and %s" % [places[0].origin, places[1].origin])


# The film on the glass shines by the light of the sky alone.
func check_night(dash: Node3D) -> void:
	var before: float = game.weather.hour
	game.weather.set_hour(12)
	dash.fly(game, .05, 1, 1)
	var day: Color = dash._film.albedo_color
	game.weather.set_hour(23)
	dash.fly(game, .05, 1, 1)
	var night: Color = dash._film.albedo_color
	check(day.b > day.g and day.a > .05 and night.get_luminance() < day.get_luminance() * .4, "A violet glass that goes dark at night: %s, %s" % [day, night])
	game.weather.set_hour(before)
	dash.fly(game, .05, 1, 1)


func check_mirrors(pit: Node3D) -> void:
	for title in ["Left", "Right", "Crown"]:
		var holder: Node3D = pit.optics.get_node(title)
		var glass: MeshInstance3D = holder if title == "Crown" else holder.get_node("Glass")
		check(glass.is_visible_in_tree() and glass.mesh is ArrayMesh and glass.mesh.get_faces().size() > 6, "Mirror cut by the model: " + title)
		check(is_zero_approx(glass.material_override.get_shader_parameter("cut")), "Its frame is in the model")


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
		for i in 90:
			game.move_camera(.05)
	check(not bank.cold and pit.panel.powered, "Ready to go")
