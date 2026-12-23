extends "res://tests/cockpit_systems.gd"
## The F-14A front cockpit: round glass, vertical and horizontal displays, dials, tapes, flags,
## lights, switches and mirrors cut to the shape of the canopy bow.
const Page := preload("res://flight/cockpit/tomcat_page.gd")
const Faces := preload("res://flight/cockpit/tomcat_faces.gd")
const Station := preload("res://flight/cockpit/tomcat.gd")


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
	game.effects.trim.airframe = "Tomcat" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The F-14A needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["VerticalDisplay", "Threat", "Fuel", "Alpha", "Sweep", "Standby", "Turn", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check_dials(dash)
	check_wings(dash)
	check_symbols(dash)
	check_pages(dash)
	check_lights(dash)
	check_flags(dash)
	check_levers(dash)
	check_closed(dash)
	check(faces_pilot(dash.get_node("Canopy").mesh.generate_triangle_mesh(), Vector3.ZERO, Vector3(.01, -.04, -1)), "The round glass faces the pilot")
	check_mirrors(pit)
	check_start(pit)
	check_frame()
	print("F-14A cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Degrees clockwise of a needle from where the model has it.
func angle(dash: Node3D, title: String) -> float:
	var turn: Basis = dash._rest[title].basis.inverse() * dash.moving[title].transform.basis
	return fposmod(rad_to_deg(-turn.get_euler().y), 360)


func near(a: float, b: float) -> bool:
	return absf(wrapf(a - b, -180, 180)) < 1


func check_dials(dash: Node3D) -> void:
	for item in [[Station.KNOTS, 100, 24], [Station.KNOTS, 350, 173], [Station.MACH, 1, 187], [Station.CLIMB, 0, 270],
			[Station.CLIMB, -4, 125], [Station.RADAR, 9000, 320], [Station.RADAR, -5, 0]]:
		check(is_equal_approx(Faces.read(item[0], item[1]), item[2]), "Printed scale at %s" % [item[1]])
	game.plane.speed = 150.0
	game.plane.throttle = .7
	game.plane.yaw = -PI / 2 # East.
	for i in 80:
		game.move_camera(.05)
	var jet: Station.Systems = dash.picture.systems
	var panel = game.panel.panel
	check(near(angle(dash, "SPEED"), Faces.read(Station.KNOTS, panel.speed_kt)), "The airspeed needle follows the jet")
	check(near(angle(dash, "MACH"), Faces.read(Station.MACH, jet.mach)), "Mach number on the inner scale")
	check(near(angle(dash, "ALTITUDE"), fposmod(panel.altitude_ft, 1000) * .36), "One turn per 1000 feet")
	check(near(angle(dash, "RADALT"), Faces.read(Station.RADAR, panel.clearance_ft)), "Radar altitude")
	check(near(angle(dash, "LOAD"), 255 + jet.load * 22.5), "Accelerometer")
	for i in 2:
		check(near(angle(dash, "OIL " + "LR"[i]), 158 + jet.pressure[i] * 2.3), "Oil pressure")
	# The mark for east stands right of the north mark, and has to come up to the index.
	var card: Basis = dash._rest["CARD"].basis.inverse() * dash.moving["CARD"].transform.basis
	check((card * Vector3.RIGHT).is_equal_approx(Vector3.FORWARD), "The compass card shows east when flying east")
	var home: Vector2 = dash.faces._tacan()
	var line: Vector2 = home - Vector2(dash.picture.position.x, dash.picture.position.z)
	check(home != Vector2.INF and near(angle(dash, "TACAN"), rad_to_deg(atan2(line.x, -line.y) - dash.picture.heading)), "The needle points at the runway")


func check_wings(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	for item in [[100, 20], [240, 44], [330, 68]]:
		game.plane.speed = float(item[0])
		game.move_camera(.05)
		check(absf(jet.sweep - item[1]) < .1, "Wings at %d degrees at %d m/s: %s" % [item[1], item[0], jet.sweep])
	game.plane.speed = 150.0
	for i in 40:
		game.move_camera(.05)
	check(jet.fuel <= jet.INTERNAL and absf(jet.body()[0] + jet.body()[1] - minf(jet.fuel, jet.INTERNAL - jet.WINGS)) < 1, "Both sides hold what the wings do not")
	var held := jet.fuel
	jet.fuel = 1500
	check(jet.feed()[0] < jet.FEED and jet._states()["L FUEL LOW"], "Both sides run low")
	jet.fuel = held
	check(jet.units() > 5 and jet.units() < 15, "Angle of attack in units: %s" % jet.units())


func check_symbols(dash: Node3D) -> void:
	var see = dash.picture
	var before := [see.nav.armed, see.weapon, see.gear, game.panel.panel.clearance_ft]
	for item in [[true, "AIM-9X", false, 900, "AA"], [true, "GUN", true, 900, "AA"], [true, "AGM-65", false, 900, "AG"],
			[false, "AIM-9X", false, 900, "CRUISE"], [false, "", true, 900, "LDG"], [false, "", true, 6, "TO"]]:
		see.nav.armed = item[0]
		see.weapon = item[1]
		see.gear = item[2]
		game.panel.panel.clearance_ft = item[3]
		check(Faces.mode(see) == item[4], "Display mode " + item[4])
	see.nav.armed = before[0]
	see.weapon = before[1]
	see.gear = before[2]
	game.panel.panel.clearance_ft = before[3]
	check(dash.faces._inside(Vector2(0, 0)) and not dash.faces._inside(Vector2(0, -200)) and not dash.faces._inside(Vector2(250, -100)), "Symbols stay within the ring")


func check_pages(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	check(screens[0].page == Page.VDI and screens[1].page == Page.NAV, "The world ahead and the compass rose")
	check(not screens[0].low and screens[1].low, "The lower tube is the tall one")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	check(game.camera.is_position_in_frustum(dash.get_node("HorizontalDisplay").global_position)
		and game.camera.is_position_in_frustum(dash.get_node("Fuel").global_position), "J brings the whole panel into view")
	for side in 2:
		var glass: Node3D = dash.get_node(dash.monitors[side])
		var ring: Array = Page.RINGS[side]
		for i in ring.size():
			check(screens[side].page == ring[i], "Page %s" % Page.NAMES[ring[i]])
			game.move_camera(0)
			check(screens[side]._video.visible == (ring[i] == Page.TV) and not screens[side]._chart.visible, "Layers of " + Page.NAMES[ring[i]])
			# The upper end of the tall tube counts as well.
			var spot := Vector3(.05, .095 if side else .06, 0)
			check(game.panel.touch(game.camera, game.camera.unproject_position(glass.global_transform * spot)), "The glass takes clicks")
		check(screens[side].page == ring[0], "And round again")
	key(KEY_J)
	key(KEY_MINUS)
	check(screens[0].page == Page.TV, "- turns the upper display")
	key(KEY_MINUS)
	key(KEY_EQUAL)
	check(screens[1].page == Page.TID, "= turns the lower display")
	# The camera of a missile leaves the lower tube on the page it had.
	screens[1].page = Page.TV
	screens[1].turn(1)
	check(screens[1].page == Page.TID, "The camera does not stay below")
	screens[1].page = Page.NAV


func check_lights(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	game.move_camera(0)
	for title in ["L FIRE", "R FIRE", "L STALL", "R STALL", "WHEELS", "BRAKES", "NWS ENGA", "SAM", "AI", "SEAM LOCK", "COLLISION", "HOT TRIG",
			"GUN RATE LOW", "SW COOL ON", "MSL PREP OFF", "NORM", "LOW ALT"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	check(dash.caution != null, "Master caution")
	var fire: StandardMaterial3D = dash.lamps["R FIRE"][0]
	jet.faults.clear()
	dash.picture.now = 0.0
	dash._lights(true, 1)
	var dark := fire.emission_energy_multiplier
	jet.faults["R FIRE"] = 0.0
	dash._lights(true, 1)
	check(fire.emission_energy_multiplier > dark * 20 and dash.caution.emission_energy_multiplier > 5, "The fire light burns and calls for attention")
	check(dash.lamps["L FIRE"][0].emission_energy_multiplier < 1, "Only the engine that burns")
	jet.faults.clear()
	jet.faults["R GEN"] = 0.0
	check(dash.faces.alight("R GEN") and not dash.faces.alight("L GEN"), "One caption lights")
	jet.faults.clear()
	jet.condition = .2
	jet.burning = true
	var states := jet._states()
	check(states["R FIRE"] and states["CADC"] and states["R STALL"] and not states["L FIRE"], "A wounded jet")
	jet.condition = 1.0
	jet.burning = false
	dash.picture.warning = 2
	check(dash._lit("SAM"), "A missile lights the warning lights")
	dash.picture.warning = 0
	check(not dash._lit("SAM") and dash._lit("GUN RATE LOW") and not dash._lit("GUN RATE HIGH"), "Quiet sky")
	# The indexer keeps out of sight until the wheels are down.
	jet.wheels = 0
	check(jet.indexer() == 9, "No indexer with the wheels up")
	jet.wheels = 1
	check(absi(jet.indexer()) <= 1, "Indexer for the approach")


func check_flags(dash: Node3D) -> void:
	var see = dash.picture
	var stores: Array = see.weapons.duplicate(true)
	var armed: bool = see.nav.armed
	see.nav.armed = true
	for item in see.weapons:
		item.carried = true
		item.selected = item.code == "AIM9X"
		item.count = {"GUN": 600, "AIM9X": 1, "AIM120": 2, "AGM65": 0}[item.code]
	var shown := range(8).map(func(i: int) -> int: return dash.faces.flag(i))
	check(shown == [2, 1, 0, 0, 0, 0, 1, 0], "Selected, ready and empty stations: %s" % [shown])
	see.weapons.assign(stores)
	see.nav.armed = armed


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
	check(dash.wheels == 0 and jet.flaps == 0, "Clean")
	game.effects.gear_down = true
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and jet.flaps == jet.FLAPS, "Gear and flaps for the approach")
	var states := [true, true, false, true, true, true, true, false]
	dash.operate(states, 1, -1, 1)
	var chosen: Array = Station.MODES.keys().filter(func(title: String) -> bool: return near(angle(dash, title), 45))
	check(chosen.size() == 1 and Station.MODES[chosen[0]] == Faces.mode(dash.picture), "One display mode button is turned: %s" % [chosen])
	check(game.panel.switches.parts.size() == 8 and game.panel.switches.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")
	var range_: int = game.panel.switches.km
	game.panel.switches.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(game.panel.switches.km != range_, "The course knob changes the range")


func check_start(pit: Node3D) -> void:
	pit.select_aircraft("Tomcat")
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


## The sills of the windscreen close the corners at the blade and at the glareshield.
func check_frame() -> void:
	var model: Node3D = preload("res://models/interior/tomcat_canopy.glb").instantiate()
	var walls := PackedVector3Array()
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if mesh.name.begins_with("Pane"):
			continue
		var pose := mesh.transform
		var parent := mesh.get_parent() as Node3D
		while parent:
			pose = parent.transform * pose
			parent = parent.get_parent() as Node3D
		walls.append_array(pose * mesh.mesh.get_faces())
	model.free()
	# Right and down, as seen from the eyes.
	for spot in [Vector2(1.03, .90), Vector2(1.04, .95), Vector2(1.05, 1.0), Vector2(.545, .55), Vector2(.52, .55), Vector2(.50, .52)]:
		for side in [-1, 1]:
			var way := Vector3(spot.x * side, -spot.y, -1)
			var closed := false
			for i in range(0, walls.size(), 3):
				if Geometry3D.ray_intersects_triangle(Vector3.ZERO, way, walls[i], walls[i + 1], walls[i + 2]) != null:
					closed = true
					break
			check(closed, "No gap in the frame at %s" % [spot * Vector2(side, 1)])


func check_mirrors(pit: Node3D) -> void:
	for title in ["Left", "Right", "Crown"]:
		var holder: Node3D = pit.optics.get_node(title)
		var glass: MeshInstance3D = holder if title == "Crown" else holder.get_node("Glass")
		check(glass.is_visible_in_tree() and glass.mesh is ArrayMesh and glass.mesh.get_faces().size() > 6, "Mirror cut by the model: " + title)
		check(is_zero_approx(glass.material_override.get_shader_parameter("cut")), "Its frame is in the model")
		for spot: Vector2 in glass.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV]:
			if not Rect2(-.001, -.001, 1.002, 1.002).has_point(spot):
				check(false, "The picture covers the glass")
		if title != "Crown":
			for part: Node3D in holder.get_children():
				check(part == glass or not part.visible, "No housing besides that of the bow")
	var crown: MeshInstance3D = pit.optics.get_node("Crown")
	pit.select_aircraft("Hornet")
	check(crown.is_visible_in_tree() and crown.material_override.get_shader_parameter("cut") == 1.0
		and is_equal_approx(crown.rotation.x, pit.optics.LEAN) and crown.position.is_equal_approx(pit.dashboard.crown), "The F/A-18F gets its own mirrors back")
	var glass: MeshInstance3D = pit.optics.get_node("Left/Glass")
	check(glass.material_override.get_shader_parameter("cut") == 1.0 and is_equal_approx(glass.position.z, .008), "On its bow")
	pit.select_aircraft("Kurnass")
	check(not crown.visible and (glass.mesh as QuadMesh).size.is_equal_approx(pit.optics.GLASS)
		and pit.optics.get_node("Left").get_children().all(func(part) -> bool: return part.visible), "The shared mirrors come back whole")
