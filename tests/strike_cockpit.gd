extends "res://tests/cockpit_systems.gd"
## The F-15E front cockpit: three displays with keys all around, up-front controller, engine
## monitor, dials, lamps, switches, head-up display and mirrors.
const Page := preload("res://flight/cockpit/strike_page.gd")
const Faces := preload("res://flight/cockpit/strike_faces.gd")
const Station := preload("res://flight/cockpit/strike.gd")
const Sector := preload("res://flight/cockpit/strike_pages/sector.gd")
const Profile := preload("res://flight/cockpit/strike_pages/profile.gd")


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
	game.effects.trim.airframe = "Strike" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The F-15E needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["LeftDisplay", "RightDisplay", "CentreDisplay", "Upfront 0", "Upfront 5", "Engines", "Standby", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check(dash.displays.size == Vector2i(1536, 512) and dash.displays.screens.size() == 3, "Three pictures side by side")
	check_clear(dash)
	check_closed(dash)
	check_dials(dash)
	check_glass()
	check_upfront(dash)
	check_pages(dash)
	check_radar()
	check_lamps(dash)
	check_levers(dash)
	check_start(pit)
	check_mirrors(pit)
	print("F-15E cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Degrees clockwise of a needle from where the model has it.
func angle(dash: Node3D, title: String) -> float:
	var turn: Basis = dash._rest[title].basis.inverse() * dash.moving[title].transform.basis
	return fposmod(rad_to_deg(-turn.get_euler().y), 360)


func near(a: float, b: float) -> bool:
	return absf(wrapf(a - b, -180, 180)) < 1


func check_dials(dash: Node3D) -> void:
	for pair in [[0, 0], [100, 60], [250, 177.5], [500, 275], [800, 342]]:
		check(is_equal_approx(Station.speed_angle(pair[0]), pair[1]), "Airspeed dial at %d kt" % pair[0])
	game.plane.speed = 150.0
	game.plane.throttle = .7
	game.plane.yaw = -PI / 2 # East.
	for i in 80:
		game.move_camera(.05)
	var jet: Station.Systems = dash.picture.systems
	var panel = game.panel.panel
	check(near(angle(dash, "SPEED"), Station.speed_angle(panel.speed_kt)), "The airspeed needle follows the jet")
	check(near(angle(dash, "ALTITUDE"), fposmod(panel.altitude_ft, 1000) * .36), "One turn per 1000 feet")
	check(near(angle(dash, "ALPHA"), 270 - jet.units() * 7.6), "Angle of attack in units")
	check(near(angle(dash, "HYD UTIL"), 130 + jet.utility * .06), "Hydraulic pressure")
	check(near(angle(dash, "FUEL"), 240 + jet.internal() * .017142857), "Internal fuel")
	# The mark for east stands left of the north mark, and has to come round to the pilot.
	var card: Basis = dash._rest["COMPASS"].basis.inverse() * dash.moving["COMPASS"].transform.basis
	check((card * Vector3.LEFT).is_equal_approx(Vector3.BACK), "The compass card shows east when flying east")


# Nothing of the panel stands between the pilot and the pictures.
func check_clear(dash: Node3D) -> void:
	var panel: TriangleMesh = dash.get_node("Panel").mesh.generate_triangle_mesh()
	for title: String in dash.monitors + ["Engines", "Upfront 0", "Upfront 5"]:
		var glass: Node3D = dash.get_node(title)
		var size: Vector2 = glass.mesh.size
		for corner: Vector2 in [Vector2.ZERO, Vector2(-.4, -.4), Vector2(.4, -.4), Vector2(-.4, .4), Vector2(.4, .4)]:
			var at: Vector3 = glass.transform * Vector3(corner.x * size.x, corner.y * size.y, 0)
			check(panel.intersect_segment(Vector3.ZERO, at).is_empty(), "%s is covered at %s" % [title, corner])


# Below the rails of the canopy the pilot sees cockpit in every direction, and never the world outside.
func check_closed(dash: Node3D) -> void:
	var shells: Array[TriangleMesh] = []
	for title in ["Panel", "Consoles", "Seat", "Canopy"]:
		shells.append(dash.get_node(title).mesh.generate_triangle_mesh())
	var open := []
	for eye in [Vector3.ZERO, Vector3(-.04, .02, 0), Vector3(.04, .02, 0)]:
		for down in range(46, 92, 3):
			for back in range(-30, 52, 2): # Both side walls,
				for side in [-.505, .505]:
					open.append([eye, Vector3(side, down * -.01, back * .01)])
			for across in range(-50, 51, 2): # and the bulkhead behind the seat.
				open.append([eye, Vector3(across * .01, down * -.01, .515)])
	var holes := open.filter(func(line: Array) -> bool:
		return not shells.any(func(shell: TriangleMesh) -> bool: return faces_pilot(shell, line[0], line[1])))
	check(holes.is_empty(), "The world shows through the cockpit in %d of %d directions, as from %s to %s" % ([holes.size(), open.size()] + (holes[0] if holes else [0, 0])))


# Whether a line of sight meets a sheet from the front; the engine does not draw the others.
func faces_pilot(shell: TriangleMesh, eye: Vector3, to: Vector3) -> bool:
	var way := (to - eye).normalized()
	for i in 40:
		var hit := shell.intersect_ray(eye, way)
		if hit.is_empty():
			return false
		var first: int = hit.face_index * 3
		var points := shell.get_meta("points", PackedVector3Array()) as PackedVector3Array
		if points.is_empty():
			points = shell.get_faces()
			shell.set_meta("points", points)
		if (points[first + 2] - points[first]).cross(points[first + 1] - points[first]).dot(way) < 0:
			return true
		eye = hit.position + way * 1e-5
	return false


# Symbols stay on the world: the same direction meets the same spot of the scene from any head position.
func check_glass() -> void:
	check(absf(Faces.through(Vector3.FORWARD).x) < 1 and absf(Faces.through(Vector3.FORWARD).y) < 200, "Straight ahead is on the glass")
	for eye in [Vector3.ZERO, Vector3(.015, -.01, .01)]:
		for way in [Vector3(0, 0, -1), Vector3(.08, .06, -1), Vector3(-.05, -.09, -1)]:
			var spot: Vector2 = Faces.through(way.normalized(), eye) / Faces.SCALE
			var up := Vector3(0, cos(Faces.RAKE), sin(Faces.RAKE))
			var at := Faces.SPOT + Vector3.RIGHT * spot.x - up * spot.y
			check((at - eye).normalized().is_equal_approx(way.normalized()), "Collimated symbol at %s from %s" % [way, eye])
	check(Faces.through(Vector3.BACK) == Vector2.INF, "Nothing behind the pilot")


func check_upfront(dash: Node3D) -> void:
	var faces: Faces = dash.faces
	var rows := faces.upfront()
	check(rows.size() == 6 and rows.all(func(row) -> bool: return row.size() == 2), "Six lines of two fields")
	check(rows[0][0].begins_with("LAW") and rows[0][1].begins_with("STR"), "The menu of the up-front controller: %s" % [rows])
	for row in rows:
		check((row[0] + row[1]).length() < 20, "Twenty characters a line: %s" % [row])
	# With a route to fly the first four lines hold steering data.
	dash.picture.nav.guidance = "G1 090°"
	dash.picture.nav.route = PackedVector2Array([Vector2(dash.picture.position.x + 5000, dash.picture.position.z)])
	rows = faces.upfront()
	check(rows[0][0] == "090/5.0" and rows[0][1] == "STR G1" and rows[1][0].begins_with("ETE"), "Steering data: %s" % [rows])
	for row in rows:
		check((row[0] + row[1]).length() < 20, "Twenty characters a line: %s" % [row])


# Screen position of a key, given its display and place in millimetres from the middle.
func bezel(dash: Node3D, side: int, x: float, y: float) -> Vector2:
	return game.camera.unproject_position(dash.get_node(dash.monitors[side]).global_transform * Vector3(x * .001, y * .001, 0))


func check_pages(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	check(screens[0].page == Page.ADI and screens[1].page == Page.HSI and screens[2].page == Page.TSD, "Attitude, rose and map")
	check(screens[0].mono and screens[1].mono and not screens[2].mono, "Only the low display has colours")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for side in 3:
		var out := Vector2(90.5, 88) if side < 2 else Vector2(78, 78)
		var gap := 24.0 if side < 2 else 20.1
		for i in 5:
			check(game.panel.touch(game.camera, bezel(dash, side, (i - 2) * gap, -out.y))
				and screens[side].page == Page.LOWER[i], "Lower key %d of display %d" % [i, side])
		for column in 2:
			for row in Page.SIDES[column].size():
				screens[side].page = Page.MENU
				game.panel.touch(game.camera, bezel(dash, side, out.x * (column * 2 - 1), (2 - row) * gap))
				check(screens[side].page == Page.SIDES[column][row], "The menu of display %d opens %s" % [side, Page.NAMES[Page.SIDES[column][row]]])
		for i in Page.UPPER.size():
			screens[side].page = Page.MENU
			game.panel.touch(game.camera, bezel(dash, side, (i - 2) * gap, out.y))
			check(screens[side].page == (Page.UPPER[i] if Page.UPPER[i] >= 0 else Page.MENU), "Upper key %d of the menu" % i)
		screens[side].page = Page.HSI
		game.panel.touch(game.camera, bezel(dash, side, -out.x, 0))
		check(screens[side].page == Page.HSI, "Keys without a legend do nothing")
		game.panel.touch(game.camera, bezel(dash, side, out.x, -2 * gap))
		check(screens[side].page == Page.MENU, "M brings the menu back")
		for i in Page.NAMES.size():
			screens[side].page = i
			game.move_camera(0)
			check(screens[side]._chart.visible == (i == Page.TSD) and screens[side]._video.visible == (i == Page.TPOD)
				and screens[side]._fan.visible == (i == Page.GROUND), "Layers of " + Page.NAMES[i])
		screens[side].page = Page.ADI
		game.panel.touch(game.camera, bezel(dash, side, 0, 0))
		check(screens[side].page == Page.ADI + 1, "A click on the glass turns the page")
		# The range key works on every display that shows a range.
		screens[side].page = Page.AIR
		var reach: int = game.panel.switches.km
		var before: int = screens[side].page
		game.panel.switches.use(game.camera, bezel(dash, side, 2 * gap, out.y))
		check(game.panel.switches.km != reach and screens[side].page == before, "The range key of display %d" % side)
		reach = game.panel.switches.km
		game.panel.switches.hover(game.camera, bezel(dash, side, 2 * gap, out.y))
		game.panel.switches.advance(.01)
		check(game.panel.switches.km == reach, "Pointing at it changes nothing")
	# Its neighbour keeps its own key.
	screens[2].page = Page.MENU
	game.panel.switches.use(game.camera, bezel(dash, 2, 20.1, 78))
	check(screens[2].page == Page.UPPER[3], "The key beside the range key")
	key(KEY_J)
	screens[0].page = Page.ADI
	screens[1].page = Page.HSI
	key(KEY_MINUS)
	check(screens[0].page == Page.ADI + 1, "- turns the left page")
	key(KEY_EQUAL)
	check(screens[1].page == Page.HSI + 1, "= turns the right page")


# The ground radar paints slopes that face the jet, hides what lies behind them and leaves water dark.
func check_radar() -> void:
	var sector := Sector.new()
	var hill := func(_x: float, z: float) -> float: return 0.0 if z > -2000 else (400.0 if z > -4000 else 5.0)
	for i in Sector.BEAMS:
		sector.sweep(1, Vector3(0, 500, 0), 0.0, 10000.0, hill)
	var beam := Sector.BEAMS / 2
	var at := func(metres: float) -> float: return sector.echo(beam, int(metres / 10000 * Sector.CELLS))
	check(at.call(1000) < .1, "Water stays dark")
	check(at.call(2080) > .7, "The slope that faces the jet is bright: %s" % at.call(2080))
	check(at.call(5000) < .1, "Shadow behind the hill")
	check(Profile.warns(hill, Vector3(0, 380, 0), Vector3(0, 0, -200)), "Terrain ahead above the path")
	check(not Profile.warns(hill, Vector3(0, 1500, 0), Vector3(0, 0, -200)), "High above it")


func check_lamps(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	game.move_camera(0)
	var fire: StandardMaterial3D = dash.lamps["FIRE R"][0]
	jet.faults.clear()
	dash._lights(true, 1)
	var dark := fire.emission_energy_multiplier
	jet.faults["FIRE R"] = 0.0
	dash.picture.now = 0.0
	dash._lights(true, 1)
	check(fire.emission_energy_multiplier > dark * 5, "The fire light burns")
	check(dash.lamps["TF FAIL"][0].emission_energy_multiplier < dark * .1, "A light that burns all over is black at rest")
	jet.faults.clear()
	jet.faults["R GEN"] = 0.0
	check(dash.faces.alight("R GEN") and not dash.faces.alight("L GEN"), "One caption lights")
	jet.faults.clear()
	for title in ["SHOOT", "READY", "NOSE", "LEFT", "RIGHT", "FLAP", "FLAP MOVING", "GEAR UNSAFE", "A/A", "A/G", "NAV", "INST", "AI", "SAM", "LOW ALT", "LASER ARMED", "EMIS LMT"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	dash.picture.warning = 0
	check(not dash._lit("SAM"), "Quiet sky")
	dash.picture.warning = 2
	check(dash._lit("SAM"), "A missile lights the warning panel")
	dash.picture.warning = 0
	dash.picture.target = dash.Picture.Contact.new()
	dash.picture.shoot = false
	check(range(20).all(func(i) -> bool: dash.picture.now = i * .05; return dash._lit("SHOOT")), "A steady light for a lock")
	dash.picture.shoot = true
	check(range(20).any(func(i) -> bool: dash.picture.now = i * .05; return not dash._lit("SHOOT")), "It flashes to shoot")
	dash.picture.target = null
	var modes := ["A/A", "A/G", "NAV", "INST"].filter(func(title) -> bool: return dash._lit(title))
	check(modes.size() == 1, "One master mode at a time: %s" % [modes])


func check_levers(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	var handle: Transform3D = dash.moving["Handle GEAR"].transform
	game.effects.gear_down = not game.effects.gear_down
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(not dash.moving["Handle GEAR"].transform.is_equal_approx(handle), "The gear handle moves")
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 0 and jet.flaps == 0 and not dash._lit("FLAP") and not dash._lit("NOSE"), "Clean")
	game.effects.gear_down = true
	dash.fly(game, .05, 1, 1)
	dash.fly(game, .05, 1, 1)
	check(dash._lit("FLAP MOVING") and dash._lit("GEAR UNSAFE"), "On the way")
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and jet.flaps == 30 and dash._lit("FLAP") and dash._lit("NOSE"), "Gear and flaps for the approach")
	# The starter handle is pulled out, not tilted.
	var states := [true, true, false, true, true, true, true, false]
	dash.operate(states, 1, -1, 1)
	var pushed: Transform3D = dash.moving["Switch START"].transform
	states[2] = true
	dash.operate(states, 1, -1, 1)
	var pulled: Transform3D = dash.moving["Switch START"].transform
	check(pulled.basis.is_equal_approx(pushed.basis) and pulled.origin.z > pushed.origin.z + .01, "The starter handle comes toward the pilot")
	# Night vision has a lever of its own.
	var off: Transform3D = dash.moving["Switch NVG"].transform
	states[7] = true
	dash.operate(states, 1, -1, 1)
	var turned: Basis = off.basis.inverse() * dash.moving["Switch NVG"].transform.basis
	check(absf(turned.get_euler().x) > .4 and absf(turned.get_euler().y) < .01, "The night vision lever tips over")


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


func check_mirrors(pit: Node3D) -> void:
	for title in ["Left", "Right", "Crown"]:
		var holder: Node3D = pit.optics.get_node(title)
		var glass: MeshInstance3D = holder if title == "Crown" else holder.get_node("Glass")
		check(glass.is_visible_in_tree() and glass.mesh is ArrayMesh and glass.mesh.get_faces().size() > 6, "Mirror cut by the model: " + title)
		check(is_zero_approx(glass.material_override.get_shader_parameter("cut")), "Its frame is in the model")
		if title != "Crown":
			for part: Node3D in holder.get_children():
				check(part == glass or not part.visible, "No housing besides that of the bow")
	var glass: MeshInstance3D = pit.optics.get_node("Left/Glass")
	var crown: MeshInstance3D = pit.optics.get_node("Crown")
	pit.select_aircraft("Hornet")
	check(is_equal_approx(glass.mesh.get_aabb().size.y, pit.dashboard.mirror.y) or absf(glass.mesh.get_aabb().size.y - pit.dashboard.mirror.y) < .02, "The Hornet gets its own back")
	pit.select_aircraft("Kurnass")
	check(not crown.visible and (glass.mesh as QuadMesh).size.is_equal_approx(pit.optics.GLASS), "The shared mirrors come back whole")
