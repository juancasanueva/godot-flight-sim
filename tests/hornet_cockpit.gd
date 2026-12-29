extends "res://tests/cockpit_systems.gd"
## The F/A-18F cockpit: three displays with keys all around, dials, lamps, switches,
## head-up display and mirrors.
const Page := preload("res://flight/cockpit/hornet_page.gd")
const Faces := preload("res://flight/cockpit/hornet_faces.gd")
const Station := preload("res://flight/cockpit/hornet.gd")
const Racks := preload("res://flight/cockpit/hornet_pages/racks.gd")
const Checklist := preload("res://flight/cockpit/hornet_pages/checklist.gd")
const Sortie := preload("res://flight/campaign/sortie/sortie.gd")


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
	game.effects.trim.airframe = "Hornet" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The Hornet needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["LeftDisplay", "RightDisplay", "CentreDisplay", "Touchscreen", "Engines", "Standby", "Threats", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check(dash.displays.size == Vector2i(1536, 512) and dash.displays.screens.size() == 3, "Three pictures side by side")
	check_closed(dash)
	check_corners(dash)
	check_dials(dash)
	check_pages(dash)
	check_lamps(dash)
	check_levers(dash)
	check_stores()
	check_checklist(dash)
	check_start(pit)
	check_mirrors(pit)
	print("F/A-18F cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# The outer frame of the canopy does not stop short of the bow: it curls up into its edge.
func check_corners(dash: Node3D) -> void:
	var shell := drawn_from(dash, Vector3.ZERO)
	for spot: Vector3 in [Vector3(.480, -.310, -.532), Vector3(.465, -.290, -.550), Vector3(.456, -.270, -.568), Vector3(.448, -.250, -.580), Vector3(.440, -.230, -.582)]:
		for side in [-1, 1]:
			check(not shell.intersect_ray(Vector3.ZERO, (spot * Vector3(side, 1, 1)).normalized()).is_empty(), "The corner of the canopy frame is closed at %s" % [spot * Vector3(side, 1, 1)])


# Degrees clockwise of a needle from where the model has it.
func angle(dash: Node3D, title: String) -> float:
	var turn: Basis = dash._rest[title].basis.inverse() * dash.moving[title].transform.basis
	return fposmod(rad_to_deg(-turn.get_euler().y), 360)


func check_dials(dash: Node3D) -> void:
	for pair in [[0, 0], [100, 36], [200, 90], [400, 198], [600, 268]]:
		check(is_equal_approx(Station.speed_angle(pair[0]), pair[1]), "Airspeed dial at %d kt" % pair[0])
	for pair in [[0, 270], [2, 325], [-2, 215]]:
		check(is_equal_approx(Station.climb_angle(pair[0]), pair[1]), "Climb dial at %d" % pair[0])
	game.plane.speed = 150.0
	game.plane.throttle = .7
	game.plane.yaw = -PI / 2 # East.
	for i in 80:
		game.move_camera(.05)
	var jet: Station.Systems = dash.picture.systems
	check(absf(angle(dash, "SPEED") - Station.speed_angle(game.panel.panel.speed_kt)) < 1, "The airspeed needle follows the jet")
	check(absf(angle(dash, "ALTITUDE") - fposmod(game.panel.panel.altitude_ft, 1000) * .36) < 1, "One turn per 1000 feet")
	check(jet.hydraulic[0] > 2500 and absf(angle(dash, "HYD L") - fposmod(215 + jet.hydraulic[0] * .058, 360)) < 1, "Hydraulic pressure")
	# The mark for east stands left of the north mark, and has to come round to the pilot.
	var card: Basis = dash._rest["COMPASS"].basis.inverse() * dash.moving["COMPASS"].transform.basis
	check((card * Vector3.LEFT).is_equal_approx(Vector3.BACK), "The compass card shows east when flying east")
	check(absf(Faces.bracket(8.1, Vector2(7.4, 8.8))) < .1 and Faces.bracket(10, Vector2(7.4, 8.8)) < -20
		and Faces.bracket(6, Vector2(7.4, 8.8)) > 20, "Too slow, the bracket climbs above the flight path")


# Screen position of a key, given its side and place in millimetres from the middle.
func bezel(dash: Node3D, side: int, x: float, y: float) -> Vector2:
	return game.camera.unproject_position(dash.get_node(dash.monitors[side]).global_transform * Vector3(x, y, 0))


func check_pages(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	check(screens[0].page == Page.STORES and screens[1].page == Page.RDR and screens[2].page == Page.HSI, "Stores, radar and map")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for side in 3:
		var out := .074 if side < 2 else .088
		var gap := .020 if side < 2 else .024
		for i in 5:
			check(game.panel.touch(game.camera, bezel(dash, side, (i - 2) * gap, -out))
				and screens[side].page == Page.LOWER[i], "Lower key %d of display %d" % [i, side])
		for column in 2:
			for row in Page.SIDES[column].size():
				screens[side].page = Page.MENU
				game.panel.touch(game.camera, bezel(dash, side, out * (column * 2 - 1), (2 - row) * gap))
				check(screens[side].page == Page.SIDES[column][row], "The menu of display %d opens %s" % [side, Page.NAMES[Page.SIDES[column][row]]])
				var stays: int = screens[side].page
				game.panel.touch(game.camera, bezel(dash, side, out * (column * 2 - 1), (2 - row) * gap))
				check(screens[side].page == stays, "Keys without a legend do nothing")
		for i in Page.NAMES.size():
			screens[side].page = i
			game.move_camera(0)
			check(screens[side]._chart.visible == (i == Page.HSI) and screens[side]._video.visible == (i == Page.FLIR), "Layers of " + Page.NAMES[i])
		screens[side].page = Page.ADI
		game.panel.touch(game.camera, bezel(dash, side, 0, 0))
		check(screens[side].page == Page.ENGINES, "A click on the glass turns the page")
	# A missile has borrowed the right display.
	screens[1].page = Page.FLIR
	dash.displays._borrowed = Page.RDR
	game.panel.touch(game.camera, bezel(dash, 1, .074, 0))
	check(screens[1].page == Page.FLIR and dash.displays._borrowed == Page.RDR, "A key without a legend keeps the missile view")
	screens[1].page = Page.FLIR
	dash.displays._borrowed = Page.RDR
	game.panel.touch(game.camera, bezel(dash, 1, .020, -.074))
	check(screens[1].page == Page.STORES and dash.displays._borrowed == -1, "A key opens its page during the flight of a missile")
	screens[1].page = Page.FLIR
	dash.displays._borrowed = Page.RDR
	game.panel.touch(game.camera, bezel(dash, 1, 0, 0))
	check(screens[1].page == Page.RDR, "A click on the glass sends the missile view away")
	var reach: int = game.panel.switches.km
	game.panel.switches.use(game.camera, bezel(dash, 2, -.024, .088))
	check(game.panel.switches.km != reach, "The scale key changes the range of the map")
	key(KEY_J)
	screens[0].page = Page.STORES
	screens[1].page = Page.RDR
	screens[2].page = Page.HSI
	key(KEY_MINUS)
	check(screens[0].page == Page.FLIR, "- turns the left page")
	key(KEY_EQUAL)
	check(screens[1].page == Page.STORES, "= turns the right page")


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
	jet.faults.clear()
	jet.faults["R GEN"] = 0.0
	check(dash.faces.alight("R GEN") and not dash.faces.alight("L GEN"), "One caption lights")
	jet.faults.clear()
	jet.apu = 100
	check(dash.lamps.has("APU READY") and dash._lit("APU READY"), "The light of the starter's turbine")
	jet.apu = 0
	check(not dash._lit("APU READY"), "goes out with it")
	# Every lamp of the model has a name that the cockpit knows, or stays dark on purpose.
	for title in ["LOCK", "SHOOT", "NOSE", "LEFT", "RIGHT", "HALF", "FULL", "FLAPS", "GEAR UNSAFE", "HOOK", "LAUNCH", "A/A", "A/G", "MISSILE", "GO", "NO GO"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	check_bomb(dash)
	dash.picture.warning = 0
	check(dash._lit("GO") and not dash._lit("NO GO") and dash._lit("STBY") and not dash._lit("JAM ON"), "Quiet sky")
	dash.picture.warning = 2
	check(dash._lit("MISSILE") and dash._lit("DCOY ON") and dash._lit("JAM ON"), "A missile lights the warning panel")
	dash.picture.warning = 0
	# Slow is the green V on top, which asks for the nose to go down.
	var bright := []
	dash.picture.gear = true
	dash.faces.panel.clearance_ft = 500
	for alpha in [12.0, 8.1, 5.0]:
		jet.alpha = alpha
		dash._lights(true, 1)
		bright.append(dash._indexer.map(func(bulb) -> bool: return bulb.emission_energy_multiplier > 1))
	check(bright == [[false, false, true], [false, true, false], [true, false, false]], "Indexer on the approach: %s" % [bright])
	check(dash._indexer[2].albedo_color.g > dash._indexer[2].albedo_color.r and dash._indexer[0].albedo_color.r > dash._indexer[0].albedo_color.g, "Green for slow, red for fast")
	dash.picture.gear = false
	dash._lights(true, 1)
	check(dash._indexer.all(func(bulb) -> bool: return bulb.emission_energy_multiplier < 1), "Dark with the gear up")


func check_levers(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	var handle: Transform3D = dash.moving["Handle GEAR"].transform
	game.effects.gear_down = not game.effects.gear_down
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(not dash.moving["Handle GEAR"].transform.is_equal_approx(handle), "The gear handle moves")
	game.effects.gear_down = true
	game.panel.panel.clearance_ft = 800
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and jet.flaps == 40 and dash._lit("FULL") and dash._lit("NOSE"), "Gear and full flaps for the approach")
	game.panel.panel.clearance_ft = 7
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(jet.flaps == 30 and dash._lit("HALF"), "Half flaps on the ground")
	game.panel.panel.deck_status = "APPROACH"
	for i in 60:
		dash.fly(game, .05, 1, 1)
	check(jet.hook and dash.hook == 1, "The hook goes down for the carrier")
	game.panel.panel.deck_status = "CATAPULT"
	check(dash._lit("LAUNCH"), "Launch bar light on the catapult")
	game.panel.panel.deck_status = ""


func check_stores() -> void:
	for pair in [[4, 2, 2], [3, 2, 1], [1, 1, 0], [0, 0, 0], [-1, 2, 2]]:
		check(Racks.on_wing(pair[0], 0) == pair[1] and Racks.on_wing(pair[0], 1) == pair[2], "%d missiles on two wings" % pair[0])


func check_checklist(dash: Node3D) -> void:
	var see = dash.picture
	see.panel.clearance_ft = 900
	see.systems.wheels = 0.0
	var state := func(title: String) -> Array: return Checklist.lines(see).filter(func(line) -> bool: return line[0] == title)
	check(not state.call("GEAR")[0][2] and state.call("GEAR")[0][1] == "UP", "Gear still up")
	see.systems.wheels = 1.0
	see.systems.flaps = 40.0
	check(state.call("GEAR")[0][2] and state.call("FLAPS")[0][2], "Ticked once it is down")
	see.panel.clearance_ft = 5
	check(state.call("GEAR").is_empty() and not state.call("FLAPS")[0][2], "Take-off list on the ground wants half flaps")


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
	pit.select_aircraft("Plain") # No model of its own: the common cockpit.
	var left: Node3D = pit.optics.get_node("Left")
	check(not pit.optics.get_node("Crown").visible, "No mirror at the crown of the common cockpit")
	check((left.get_node("Glass").mesh as QuadMesh).size.is_equal_approx(pit.optics.GLASS) and pit.optics.get_node("Right").position.is_equal_approx(pit.optics.PLACE)
		and left.get_children().all(func(part: Node3D) -> bool: return part.visible), "The shared mirrors come back whole")


# The campaign hands out a bomb: with it in the hand the jet is in A/G, as with the usual missile.
func check_bomb(dash: Node3D) -> void:
	var see = dash.picture
	var gun = game.cannon
	var before := [gun.mode, gun.profile(gun.Weapon.MAVERICK), see.nav.armed]
	see.nav.armed = true
	for title: String in ["AGM-65", "GBU-24", "AGM-88"]:
		gun.carry(Sortie.STORES[title])
		gun.mode = gun.Weapon.MAVERICK
		see._stores(gun)
		check(dash._lit("A/G") and not dash._lit("A/A"), "A/G with the campaign's " + title)
	gun.mode = gun.Weapon.LONG
	see._stores(gun)
	check(dash._lit("A/A") and not dash._lit("A/G"), "A/A with a missile against aircraft")
	gun.mode = before[0]
	gun.carry(before[1])
	see._stores(gun)
	see.nav.armed = before[2]
