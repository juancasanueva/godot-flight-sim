extends "res://tests/cockpit_systems.gd"
## The A-10C cockpit: gauges, pages, switches, head-up display and mirrors.
const Page := preload("res://flight/cockpit/warthog_page.gd")
const Faces := preload("res://flight/cockpit/warthog_faces.gd")
const Station := preload("res://flight/cockpit/warthog.gd")
const Stores := preload("res://flight/airframe/warthog_stores.gd")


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
	game.effects.trim.airframe = "Warthog" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The A-10 needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["LeftDisplay", "RightDisplay", "CombinerHUD", "Attitude", "Course", "Threats"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check(pit.optics.get_node("Left").visible and pit.optics.get_node("Right").visible, "Mirrors in the bow")
	check(pit.optics.get_node("Crown").visible, "A third one at its crown")
	var crown: MeshInstance3D = pit.optics.get_node("Crown")
	for point in crown.mesh.get_faces():
		if not game.camera.is_position_in_frustum(crown.global_transform * point):
			check(false, "All of it in view when looking ahead")
			break
	check_clear(dash)
	check_closed(dash)
	check_hood(dash)
	check_dials(dash)
	check_glass()
	check_pages(dash)
	check_lamps(dash)
	check_stores(dash)
	check_start(pit)
	pit.select_aircraft("Falcon")
	check(not pit.optics.get_node("Left").visible, "No mirrors in the F-16")
	pit.select_aircraft("Plain") # No model of its own: the common cockpit.
	check(pit.optics.get_node("Left").visible
		and pit.optics.get_node("Right").position.is_equal_approx(pit.optics.PLACE), "The shared mirrors go back to their place")
	print("A-10C cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Nothing of the panel stands between the pilot and the two displays.
func check_clear(dash: Node3D) -> void:
	var panel: TriangleMesh = dash.get_node("Panel").mesh.generate_triangle_mesh()
	for title: String in dash.monitors:
		var glass: Node3D = dash.get_node(title)
		for corner: Vector2 in [Vector2.ZERO, Vector2(-.4, -.4), Vector2(.4, -.4), Vector2(-.4, .4), Vector2(.4, .4)]:
			var at: Vector3 = glass.transform * Vector3(corner.x * dash.edge, corner.y * dash.edge, 0)
			var hit := panel.intersect_segment(Vector3.ZERO, at)
			check(hit.is_empty(), "%s is covered at %s" % [title, corner])


## Only the view stands above the ends of the hood: the sheet that closes the nose stays behind it.
func check_hood(dash: Node3D) -> void:
	for title in ["Panel", "Canopy"]:
		var shell: TriangleMesh = dash.get_node(title).mesh.generate_triangle_mesh()
		for spot in [Vector2(.36, .175), Vector2(.375, .18), Vector2(.385, .185)]: # Right and down.
			for side in [-1, 1]:
				check(not faces_pilot(shell, Vector3.ZERO, Vector3(spot.x * side, -spot.y, -1)), "%s sticks out above the hood at %s" % [title, spot * Vector2(side, 1)])


# Degrees clockwise of a needle from where the model has it.
func angle(dash: Node3D, title: String) -> float:
	var turn: Basis = dash._rest[title].basis.inverse() * dash.moving[title].transform.basis
	return fposmod(rad_to_deg(-turn.get_euler().y), 360)


func check_dials(dash: Node3D) -> void:
	for pair in [[0, 0], [100, 45], [150, 80.5], [300, 187], [500, 315], [700, 340]]:
		check(is_equal_approx(Station.speed_angle(pair[0]), pair[1]), "Airspeed dial at %d kt" % pair[0])
	for pair in [[0, 270], [1, 314], [-1, 226], [2, 354], [-6, 100], [9, 440]]:
		check(is_equal_approx(Station.climb_angle(pair[0]), pair[1]), "Climb dial at %d" % pair[0])
	game.plane.speed = 150.0
	game.plane.throttle = .7
	game.move_camera(0)
	for i in 80:
		game.move_camera(.05)
	var jet: Station.Systems = dash.picture.systems
	var knots: int = game.panel.panel.speed_kt
	check(absf(angle(dash, "SPEED") - Station.speed_angle(knots)) < 1, "The airspeed needle follows the jet")
	check(absf(angle(dash, "ALTITUDE") - fposmod(game.panel.panel.altitude_ft, 1000) * .36) < 1, "One turn per 1000 feet")
	for title in ["CORE L", "CORE R"]:
		check(absf(angle(dash, title) - Faces.read(Station.CORE, jet.core["LR".find(title[-1])])) < 1 and jet.core[0] > 60, "Live gauge " + title)
	for title in ["ITT L", "FAN R", "FLOW L", "OIL R", "HYD L"]:
		check(angle(dash, title) > 150 or angle(dash, title) < 90, "Alive: " + title)
	check(angle(dash, "FUEL L") > 180 and angle(dash, "FUEL R") < 180, "Each fuel needle climbs its own side")


# Symbols stay on the world: the same direction meets the same spot of the scene from any head position.
func check_glass() -> void:
	check(Faces.through(Vector3.FORWARD).length() < 80, "Straight ahead is near the middle of the glass")
	for eye in [Vector3.ZERO, Vector3(.015, -.01, .01)]:
		for way in [Vector3(0, 0, -1), Vector3(.08, .06, -1), Vector3(-.05, -.09, -1)]:
			var spot: Vector2 = Faces.through(way.normalized(), eye) / Faces.SCALE
			var up := Vector3(0, cos(Faces.RAKE), sin(Faces.RAKE))
			var at := Faces.PANE + Vector3.RIGHT * spot.x - up * spot.y
			check((at - eye).normalized().is_equal_approx(way.normalized()), "Collimated symbol at %s from %s" % [way, eye])
	check(Faces.through(Vector3.BACK) == Vector2.INF, "Nothing behind the pilot")


func check_pages(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	check(screens[0].page == Page.DSMS and screens[1].page == Page.TAD, "Stores left, map right")
	var camera: Camera3D = game.camera
	for side in 2:
		var glass: Node3D = dash.get_node(dash.monitors[side])
		for i in 5:
			var at: Vector2 = camera.unproject_position(glass.global_transform * Vector3((i - 2) * .0183, -.076, 0))
			check(game.panel.switches.use(camera, at) and screens[side].page == i, "Button %s opens its page on side %d" % [Page.NAMES[i], side])
			game.move_camera(0)
			check(screens[side]._chart.visible == (i == Page.TAD) and screens[side]._video.visible == (i == Page.POD), "Layers of " + Page.NAMES[i])
		var middle: Vector2 = camera.unproject_position(glass.global_position)
		game.panel.switches.use(camera, middle)
		check(screens[side].page == Page.TAD, "A click on the glass turns the page")
	key(KEY_MINUS)
	check(screens[0].page == Page.DSMS, "- turns the left page")
	# A missile has borrowed the right display.
	screens[1].page = Page.POD
	dash.displays._borrowed = Page.TAD
	game.panel.switches.use(camera, camera.unproject_position(dash.get_node(dash.monitors[1]).global_transform * Vector3((Page.STAT - 2) * .0183, -.076, 0)))
	check(screens[1].page == Page.STAT and dash.displays._borrowed == -1, "A button opens its page during the flight of a missile")
	screens[1].page = Page.TAD


func check_lamps(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	game.move_camera(0)
	var fire: StandardMaterial3D = dash.lamps["FIRE R"][0]
	var dark := fire.emission_energy_multiplier
	jet.faults["FIRE R"] = 0.0
	dash.picture.now = 0.0
	dash._lights(true, 1)
	check(fire.emission_energy_multiplier > dark * 5, "The fire handle lights up")
	jet.faults.clear()
	check(not dash.faces.alight("R-GEN"), "Dark caption")
	jet.faults["R-GEN"] = 0.0
	check(dash.faces.alight("R-GEN"), "Lit caption")
	jet.faults.clear()
	for caption: String in Faces.CAPTIONS:
		check(caption.is_empty() or caption.length() < 20, "Caption fits: " + caption)
	for title: String in jet._states():
		check(title in ["FIRE L", "FIRE R", "FIRE APU", "ENG FIRE", "LOW", "HYD OIL"]
			or Faces.CAPTIONS.any(func(caption: String) -> bool: return caption.replace("\n", " ") == title), "The panel can show " + title)


func check_stores(dash: Node3D) -> void:
	var rack := Node3D.new()
	for i in 11:
		var pylon := Node3D.new()
		pylon.name = Stores.KIT.parts[i]
		rack.add_child(pylon)
		for code in [Stores.MAVERICK, Stores.PAVEWAY]:
			var store := Node3D.new()
			store.set_meta("store_code", code)
			store.visible = code == Stores.MAVERICK
			pylon.add_child(store)
		pylon.visible = i != 5
	dash._load(rack)
	check(dash.picture.stations[0] == Stores.MAVERICK and dash.picture.stations[5] == Stores.EMPTY, "The page lists what hangs from the wings")
	rack.free()
	dash._load(game.jet)
	check(dash.picture.stations.size() == 11, "Eleven stations")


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
			check(bank.center(step).distance_to(Vector2(screen.size) * .5) < 260 or pit.reading, "The pilot looks at step %d" % (step + 1))
		key(KEY_1 + step)
		for i in 90:
			game.move_camera(.05)
	check(not bank.cold and pit.panel.powered, "Ready to go")
