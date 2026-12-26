extends "res://tests/cockpit_systems.gd"
## The Su-57 cockpit: one display across the panel with three windows, one above it and one on the right
## console, the ground on its radar, metric readings, lights, levers, three mirrors and a closed frame.
const Faces := preload("res://flight/cockpit/felon_faces.gd")
const Station := preload("res://flight/cockpit/felon.gd")
const Scope := preload("res://flight/cockpit/felon_pages/scope.gd")
const Plant := preload("res://flight/cockpit/felon_pages/plant.gd")
const Arms := preload("res://flight/cockpit/felon_pages/arms.gd")
const Side := preload("res://flight/cockpit/felon_pages/side.gd")
const Signs := preload("res://flight/cockpit/felon_pages/signs.gd")
const Wide := Station.Wide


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
	game.effects.trim.airframe = "Felon" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The Su-57 needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["WideDisplay", "UpperDisplay", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check(game.camera.is_position_in_frustum(pit.optics.get_node("Crown").global_position), "The mirror on the crown is in view")
	check_closed(dash)
	check_planes(dash)
	check_glasses(dash)
	check_readings(dash)
	check_scope(dash)
	check_stores(dash)
	check_keys(dash)
	check_missile(dash)
	check_lights(dash)
	check_levers(dash)
	check_mirrors(pit)
	check_start(pit)
	print("Su-57 cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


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


# The live picture lies on the glass of the model: the case around it must not cover a part of it.
func check_glasses(dash: Node3D) -> void:
	var shell := drawn_from(dash, Vector3.ZERO)
	for title in ["UpperDisplay", "WideDisplay"]:
		var glass: Node3D = dash.get_node(title)
		var half: Vector2 = Station.GLASSES[title] * .5
		var hidden := 0
		for i in 11:
			for j in 11:
				if title == "WideDisplay" and j > 6:
					continue # The stick stands before its foot.
				var at := Vector2(i - 5, 5 - j) / 5.0 * half * Vector2(.94, .9)
				var spot := glass.transform * Vector3(at.x, at.y, 0)
				var hit := shell.intersect_ray(Vector3.ZERO, spot.normalized())
				hidden += int(hit.is_empty() or hit.position.length() < spot.length() - .0005)
		check(hidden == 0, "Nothing covers the %s: %d spots" % [title, hidden])


func check_readings(dash: Node3D) -> void:
	game.plane.speed = 150.0
	game.plane.throttle = .7
	for i in 60:
		game.move_camera(.05)
	var jet: Station.FelonSystems = dash.picture.systems
	check(jet.fuel < jet.LOADED and jet.fuel > jet.LOADED - 200, "Fuel in kilograms: %s" % jet.fuel)
	var burnt := jet.fuel
	jet.fuel = 5000
	var held := jet.held()
	check(is_equal_approx(held[0] + held[1] + held[2] + held[3], 5000) and is_equal_approx(held[1], jet.LOADED * jet.CELLS[1]) and held[0] == 0 and held[3] == 0,
		"The centre tank is the last one: %s" % [held])
	jet.fuel = burnt
	check(jet.bars(0) > 270 and jet.bars(0) < 290, "Hydraulic pressure in bars: %s" % jet.bars(0))
	jet.alpha = 0
	jet.flaps = 0
	check(is_zero_approx(jet.vortex()), "The edges ahead of the wing lie flat at speed")
	jet.alpha = 10
	var leaning := jet.vortex()
	jet.alpha = 60
	check(leaning < -10 and jet.vortex() == -jet.DROOP, "They lean down with the angle of attack: %s" % leaning)
	jet.alpha = 0
	var down := jet.wheels
	jet.warn(true, false)
	jet.wheels = 1
	check(not jet._states()["CRITICAL"], "Low with the wheels down is a landing, not an alarm")
	jet.wheels = 0
	check(jet._states()["CRITICAL"], "Low with the wheels up")
	jet.warn(false, false)
	jet.wheels = 1
	jet.alpha = 30
	check(jet._states()["CRITICAL"], "Too steep, wheels down or not")
	jet.alpha = 0
	jet.wheels = down


# The round picture of the radar shows the ground that the charts know, as it lies around the jet.
func check_scope(dash: Node3D) -> void:
	var window: Scope = dash.displays.screens[Wide.SCOPE]
	var see = dash.picture
	check(window.page == Scope.VSD and window.titles[window.page] == "RDR", "The radar is the first page")
	see.nav.radar = true
	see.heading = 1.0
	window.refresh()
	check(window._returns.visible, "Echoes of the ground")
	var charts: ShaderMaterial = window._returns.material
	for title in ["bay", "north_height", "south_height", "bounds"]:
		check(charts.get_shader_parameter(title) != null, "The echoes have a chart: " + title)
	check(charts.get_shader_parameter("own").is_equal_approx(Vector3(see.position.x, see.position.z, see.position.y)), "Around the jet")
	check(is_equal_approx(charts.get_shader_parameter("turn"), 1.0) and is_equal_approx(charts.get_shader_parameter("span"), see.nav.km * 1000.0), "Its heading is up, its range at the rim")
	see.nav.radar = false
	window.refresh()
	check(not window._returns.visible, "No echoes on standby")
	see.nav.radar = true
	window.page = Scope.TO
	window.refresh()
	check(not window._returns.visible and window._chart.visible, "The other page has the map")
	window.page = Scope.VSD


func check_stores(dash: Node3D) -> void:
	var window: Arms = dash.displays.screens[Wide.ARMS]
	check(window.titles == ["WPN", "CHK", "ALR"] and window.page == Arms.WPN, "The upper display opens with the stores")
	check(Signs.left({"carried": false, "count": 4, "code": "AIM120"}) == "0", "Nothing hangs there")
	check(Signs.left({"carried": true, "count": 3, "code": "AIM120"}) == "3" and Signs.left({"carried": true, "count": -1, "code": "AIM9X"}) == "2", "What is left of a store")
	for item in dash.picture.weapons:
		check(Signs.STORES.has(item.code), "Own name for " + item.code)
	var jet: Station.FelonSystems = dash.picture.systems
	var before: Array = [jet.wheels, dash.picture.panel.clearance_ft]
	dash.picture.panel.clearance_ft = 900.0
	jet.wheels = 0.0
	var rows := Arms.lines(dash.picture)
	check(rows[0] == ["GEAR", "UP", false], "The list for the landing misses the gear: %s" % [rows[0]])
	jet.wheels = 1.0
	check(Arms.lines(dash.picture)[0] == ["GEAR", "DOWN", true], "And ticks it once it is down")
	dash.picture.panel.clearance_ft = 3.0
	check(Arms.lines(dash.picture)[0][0] == "GENERATOR 1", "On the ground it is the list for the take-off")
	jet.wheels = before[0]
	dash.picture.panel.clearance_ft = before[1]


# Point of the glass, or of the frame around it, in front of a pixel of a window.
func spot(dash: Node3D, side: int, pixel: Vector2) -> Vector2:
	for title: String in Station.HOLDS:
		if side in Station.HOLDS[title]:
			var share := Station.room(title, side)
			var at: Vector2 = share.position + pixel / dash.displays.screens[side].area * share.size - Station.GLASSES[title] * .5
			return game.camera.unproject_position(dash.get_node(title).global_transform * Vector3(at.x, -at.y, 0))
	return Vector2.INF


func check_keys(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	check(screens.size() == 5 and screens[Wide.PLANT].page == Plant.LG and screens[Wide.SIDE].page == Side.PROGRAM, "First pages")
	# The windows of the wide display fill it from side to side.
	var end := 0.0
	for side: int in Station.HOLDS.WideDisplay:
		var share := Station.room("WideDisplay", side)
		check(is_equal_approx(share.position.x, end) and is_equal_approx(share.size.y, Station.GLASSES.WideDisplay.y), "Window %d joins the one before it" % side)
		end = share.end.x
	check(is_equal_approx(end, Station.GLASSES.WideDisplay.x), "Up to the right edge")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for part in ["WideDisplay", "UpperDisplay"]:
		check(game.camera.is_position_in_frustum(dash.get_node(part).global_position), "J brings the displays into view: " + part)
	for side in screens.size():
		var window: Station.FlankerPage = screens[side]
		var first := window.page
		if side == Wide.SIDE: # Beside the right leg.
			game.orbit = Vector2(-.5, .5)
			for i in 20:
				game.move_camera(.05)
		for page in window.titles.size():
			window.page = page
			game.move_camera(0)
			check(window._video.visible == (page == window.pod_page), "Camera layer of " + window.titles[page])
			for legend in window.legends():
				# On the key itself, outside the glass, and on its legend.
				var edge := window.spot(legend[0], legend[1])
				var inward: Vector2 = [Vector2.DOWN, Vector2.LEFT, Vector2.UP, Vector2.RIGHT][legend[0]]
				for off in [-18, 14]:
					var hit: Vector2i = dash.touch(game.camera, spot(dash, side, edge + inward * off))
					check(hit == Vector2i(side, legend[3]), "%s: key %s gives %s, not %s" % [window.titles[page], legend[2], hit, legend[3]])
		window.page = first
	game.orbit = Vector2.ZERO
	for i in 30:
		game.move_camera(.05)
	# The radar page takes touches on the glass as well.
	var scope: Scope = screens[Wide.SCOPE]
	var km: int = game.panel.switches.km
	game.panel.touch(game.camera, spot(dash, Wide.SCOPE, Scope.RANGE_BOX.get_center()))
	check(game.panel.switches.km != km, "The range at the foot of the list")
	km = game.panel.switches.km
	game.panel.touch(game.camera, spot(dash, Wide.SCOPE, scope.spot(Scope.LEFT, 6) + Vector2(12, 0)))
	check(game.panel.switches.km != km, "+ changes the range")
	game.panel.touch(game.camera, spot(dash, Wide.SCOPE, Scope.MENU_BOX.get_center()))
	check(scope.page == Scope.TO, "MENU opens the map")
	dash.displays.turn(Wide.SCOPE, Scope.PRESS + Scope.MAP)
	game.move_camera(0)
	check(not scope.shows[Scope.MAP] and not scope._chart.visible, "The MAP key hides it")
	dash.displays.turn(Wide.SCOPE, Scope.PRESS + Scope.MAP)
	scope.page = Scope.VSD
	check(dash.touch(game.camera, Vector2(4, 4)).x == -1, "The sky takes no touch")
	key(KEY_MINUS)
	check(scope.page != Scope.VSD, "Minus turns the page of the radar")
	key(KEY_EQUAL)
	check(screens[Wide.PLANT].page != Plant.LG, "Equal turns the page of the engines")
	scope.page = Scope.VSD
	screens[Wide.PLANT].page = Plant.LG
	for side in screens.size():
		check(dash.outline(game.camera, side).size() == 5, "Outline of window %d" % side)
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)


func check_missile(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	screens[Wide.PLANT].page = screens[Wide.PLANT].pod_page
	dash.displays._borrowed = Plant.FUE
	dash.displays.turn(Wide.PLANT, 1)
	check(screens[Wide.PLANT].page == Plant.FUE, "A click sends the seeker picture away")
	screens[Wide.PLANT].page = Plant.OLS
	dash.displays._borrowed = Plant.FUE
	game.panel.touch(game.camera, spot(dash, Wide.PLANT, screens[Wide.PLANT].spot(Plant.BOTTOM, 1)))
	check(screens[Wide.PLANT].page == Plant.HYD and dash.displays._borrowed == -1, "A key opens its page during the flight of a missile")
	screens[Wide.PLANT].page = Plant.LG


func check_lights(dash: Node3D) -> void:
	var jet: Station.FelonSystems = dash.picture.systems
	game.move_camera(0)
	for title in ["FIRE L", "FIRE R", "FIRE", "HYDRAULIC", "FCS", "BINGO"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	check(dash.caution != null, "Master caution")
	var fire: StandardMaterial3D = dash.lamps["FIRE R"][0]
	jet.faults.clear()
	dash.picture.now = 0.0
	dash._lights(true, 1)
	var dark := fire.emission_energy_multiplier
	jet.faults["FIRE R"] = 0.0
	dash._lights(true, 1)
	check(fire.emission_energy_multiplier > dark * 20 and dash.caution.emission_energy_multiplier > 5, "The fire light burns and calls for attention")
	check(dash.lamps["FIRE L"][0].emission_energy_multiplier < 1, "Only the engine that burns")
	jet.faults.clear()
	var held := jet.fuel
	jet.fuel = 1000
	check(jet._states()["FUEL LOW"] and jet._states()["BINGO"], "Little fuel left")
	jet.fuel = held
	check(not jet._states()["FUEL LOW"], "Enough fuel")


func check_levers(dash: Node3D) -> void:
	var jet: Station.FelonSystems = dash.picture.systems
	var handle: Transform3D = dash.moving["Handle GEAR"].transform
	game.effects.gear_down = not game.effects.gear_down
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(not dash.moving["Handle GEAR"].transform.is_equal_approx(handle), "The gear handle moves")
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 0 and jet.flaps == 0, "Clean")
	var lights: Transform3D = dash.moving["Switch LIGHTS"].transform
	var arm: Transform3D = dash.moving["Switch ARM"].transform
	game.effects.gear_down = true
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and jet.flaps == jet.FLAPS, "Gear and flaps for the approach")
	check(not dash.moving["Switch LIGHTS"].transform.is_equal_approx(lights), "Landing lights with the gear")
	dash.picture.nav.armed = not dash.picture.nav.armed
	dash._flip("ARM", dash.picture.nav.armed, 0)
	check(not dash.moving["Switch ARM"].transform.is_equal_approx(arm), "The master arm switch follows")
	dash.picture.nav.armed = not dash.picture.nav.armed
	check(game.panel.switches.parts.size() == 8 and game.panel.switches.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")
	var range_: int = game.panel.switches.km
	game.panel.switches.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(game.panel.switches.km != range_, "The range keys work as a control")


func check_mirrors(pit: Node3D) -> void:
	for title in ["Left", "Right", "Crown"]:
		var holder: Node3D = pit.optics.get_node(title)
		var glass: MeshInstance3D = holder if title == "Crown" else holder.get_node("Glass")
		check(glass.is_visible_in_tree() and glass.mesh is ArrayMesh and glass.mesh.get_faces().size() > 6, "Mirror cut by the model: " + title)
		check(is_zero_approx(glass.material_override.get_shader_parameter("cut")), "Its frame is in the model")
	var crown: MeshInstance3D = pit.optics.get_node("Crown")
	var glass: MeshInstance3D = pit.optics.get_node("Left/Glass")
	pit.select_aircraft("Mirage")
	check(not crown.visible and (glass.mesh as QuadMesh).size.is_equal_approx(pit.optics.GLASS)
		and glass.material_override.get_shader_parameter("cut") == 1.0, "The shared mirrors come back whole")


func check_start(pit: Node3D) -> void:
	pit.select_aircraft("Felon")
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
