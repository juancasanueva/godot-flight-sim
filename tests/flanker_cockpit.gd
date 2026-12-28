extends "res://tests/cockpit_systems.gd"
## The Su-35S cockpit: two wide displays and a small one with keys on their edges, metric
## readings, Russian head-up display modes, lights, levers, three mirrors and a closed frame.
const Faces := preload("res://flight/cockpit/flanker_faces.gd")
const Station := preload("res://flight/cockpit/flanker.gd")
const Tactical := preload("res://flight/cockpit/flanker_pages/tactical.gd")
const Plant := preload("res://flight/cockpit/flanker_pages/plant.gd")
const Wide := Station.Wide
## Millimetres: the engine's test of a ray takes triangles smaller than a grain of rice for lines.
const LARGE := Transform3D(Vector3(1000, 0, 0), Vector3(0, 1000, 0), Vector3(0, 0, 1000), Vector3.ZERO)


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
	game.effects.trim.airframe = "Flanker" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The Su-35 needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["LeftDisplay", "RightDisplay", "Entry", "Standby", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check_closed(dash)
	check_slots(dash)
	check_readings(dash)
	check_modes(dash)
	check_keys(dash)
	check_missile(dash)
	check_lights(dash)
	check_levers(dash)
	check_mirrors(pit)
	check_start(pit)
	check_frame()
	print("Su-35 cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func check_readings(dash: Node3D) -> void:
	game.plane.speed = 150.0
	game.plane.throttle = .7
	for i in 60:
		game.move_camera(.05)
	var jet: Station.Systems = dash.picture.systems
	check(jet.fuel < jet.INTERNAL and jet.fuel > jet.INTERNAL - 200, "Fuel in kilograms: %s" % jet.fuel)
	var held := jet.held()
	check(absf(held[0] + held[1] + held[2] + held[3] - jet.fuel) < 1 and held[3] < jet.INTERNAL * jet.PARTS[3], "The wing tanks run down first")
	check(jet.bars(0) > 270 and jet.bars(0) < 290, "Hydraulic pressure in bars: %s" % jet.bars(0))
	var see = dash.picture
	var own := Vector2(see.position.x, see.position.z)
	check(Station.FlankerPage.way_to(see, own + Vector2(3000, 0)).is_equal_approx(Vector2(90, 3000)), "East is at 90 degrees")
	check(Station.FlankerPage.goal(see) != Vector2.INF, "Without a route the nearest runway is the destination")
	check(Station.FlankerPage.clock(3725) == "01:02:05", "Time")
	var gauges = dash.displays.screens[Wide.FLIGHT]
	var high: float = see.position.y
	see.position.y = 9000
	check(gauges._indicated() < see.speed * 3.6 * .7, "The indicated speed of the display falls behind with height")
	var before := [see.realistic, see.indicated]
	see.realistic = true
	see.indicated = 100.0
	check(is_equal_approx(gauges._indicated(), 360), "With real forces it agrees with the head-up display")
	see.realistic = before[0]
	see.indicated = before[1]
	see.position.y = high
	var rows: Array = dash.faces.entry()
	check(rows.size() == 6 and rows[4][1] == "G: %.1f" % jet.load, "Text of the up-front panel")
	for row in rows:
		check(row.size() == 2, "Two columns")


func check_modes(dash: Node3D) -> void:
	var see = dash.picture
	var before := [see.nav.armed, see.weapon, see.gear, see.target]
	var foe = see.Contact.new()
	for item in [[true, "AIM-120", false, foe, "АТК"], [true, "AIM-120", false, null, "СНП"], [true, "AGM-65", false, foe, "ЗЕМЛЯ"],
			[false, "AIM-120", false, foe, "НАВ"], [false, "", true, null, "ПОС"]]:
		see.nav.armed = item[0]
		see.weapon = item[1]
		see.gear = item[2]
		see.target = item[3]
		check(Faces.mode(see) == item[4], "Head-up display mode " + item[4])
	see.nav.armed = before[0]
	see.weapon = before[1]
	see.gear = before[2]
	see.target = before[3]
	for letter in "АБВГДЕЖЗИКЛМНОПРСТУХЦШЬЭЯ":
		check(Station.Page.Look.Stroke.GLYPHS.has(letter), "Letter " + letter)


# Point of the glass, or of the frame around it, in front of a pixel of a window.
func spot(dash: Node3D, side: int, pixel: Vector2) -> Vector2:
	for title: String in Station.LAYOUT:
		var windows: Array = Station.LAYOUT[title][1]
		if side in windows:
			var glass: Vector2 = Station.LAYOUT[title][0]
			var share: Vector2 = pixel / dash.displays.screens[side].area
			share.x = (share.x + windows.find(side)) / windows.size()
			return game.camera.unproject_position(dash.get_node(title).global_transform
				* Vector3((share.x - .5) * glass.x, (.5 - share.y) * glass.y, 0))
	return Vector2.INF


func check_keys(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	check(screens.size() == 4 and screens[Wide.TACTICAL].page == Tactical.TO and screens[Wide.PLANT].page == Plant.LG, "First pages")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for part in dash.monitors:
		check(game.camera.is_position_in_frustum(dash.get_node(part).global_position), "J brings the displays into view: " + part)
	for side in screens.size():
		var window: Station.FlankerPage = screens[side]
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
		window.page = 0
	# A press shows on the glass.
	var left: Tactical = screens[Wide.TACTICAL]
	dash.displays.turn(Wide.TACTICAL, Tactical.PRESS + Tactical.MAP)
	game.move_camera(0)
	check(not left.shows[Tactical.MAP] and not left._chart.visible, "The MAP key hides the map")
	dash.displays.turn(Wide.TACTICAL, Tactical.PRESS + Tactical.MAP)
	game.move_camera(0)
	check(left._chart.visible, "And brings it back")
	dash.displays.turn(Wide.PLANT, Plant.PRESS + 1)
	check(screens[Wide.FLIGHT].titles[screens[Wide.FLIGHT].page] == "TSD", "Keys over the right half turn the left half")
	dash.displays.turn(Wide.PLANT, Plant.PRESS)
	var km: int = game.panel.switches.km
	var plus := spot(dash, Wide.TACTICAL, left.spot(Tactical.LEFT, 6) + Vector2(12, 0))
	game.panel.touch(game.camera, plus)
	check(game.panel.switches.km != km, "+ changes the range")
	check(game.panel.touch(game.camera, spot(dash, Wide.SIDE, Vector2(200, 300))), "The small display takes clicks")
	check(screens[Wide.SIDE].page == 1, "And goes to its next page")
	screens[Wide.SIDE].page = 0
	for side in screens.size():
		check(dash.outline(game.camera, side).size() == 5, "Outline of window %d" % side)
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)


func check_missile(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	screens[Wide.PLANT].page = Plant.FUE
	dash.displays._borrowed = Plant.FUE
	screens[Wide.PLANT].page = screens[Wide.PLANT].pod_page
	dash.displays.turn(Wide.PLANT, 1)
	check(screens[Wide.PLANT].page == Plant.FUE, "A click sends the seeker picture away")
	screens[Wide.PLANT].page = Plant.OLS
	dash.displays._borrowed = Plant.FUE
	game.panel.touch(game.camera, spot(dash, Wide.PLANT, screens[Wide.PLANT].spot(Plant.BOTTOM, 1)))
	check(screens[Wide.PLANT].page == Plant.HYD and dash.displays._borrowed == -1, "A key opens its page during the flight of a missile")
	screens[Wide.PLANT].page = Plant.LG


func check_lights(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	game.move_camera(0)
	for title in ["MANEUVER", "FIRE L", "FIRE R", "APU FIRE", "FIRE", "HYDRAULIC", "FCS", "CRITICAL", "MANUAL", "LASER", "ANTI ICE",
			"L GEN", "R GEN", "CONTROL LAW", "STANDBY LAW", "FUEL LOW"]:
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
	jet.condition = .2
	jet.burning = true
	var states := jet._states()
	check(states["FIRE R"] and states["FCS"] and states["STANDBY LAW"] and not states["FIRE L"], "A wounded jet")
	jet.condition = 1.0
	jet.burning = false
	var held := jet.fuel
	jet.fuel = 1000
	check(jet._states()["FUEL LOW"] and jet._states()["BINGO"], "Little fuel left")
	jet.fuel = held
	check(not jet._states()["FUEL LOW"], "Enough fuel")
	# Low over the ground, as on every runway, is an alarm only with the wheels up.
	var down := jet.wheels
	jet.warn(true, false)
	jet.wheels = 1
	check(not jet._states()["CRITICAL"], "Low with the wheels down is a landing, not an alarm")
	jet.wheels = 0
	check(jet._states()["CRITICAL"], "Low with the wheels up")
	jet.warn(false, false)
	check(not jet._states()["CRITICAL"], "High with the wheels up")
	jet.wheels = 1
	var angle := jet.alpha
	jet.alpha = 30
	check(jet._states()["CRITICAL"], "Too steep, wheels down or not")
	jet.alpha = angle
	jet.wheels = down
	dash.displays.screens[Wide.TACTICAL].page = Tactical.OLS
	check(dash._lit("LASER"), "The laser light goes with the optical sight")
	dash.displays.screens[Wide.TACTICAL].page = Tactical.TO
	check(not dash._lit("LASER"), "And goes out")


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
	var lights: Transform3D = dash.moving["Switch LIGHTS"].transform
	game.effects.gear_down = true
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and jet.flaps == jet.FLAPS, "Gear and flaps for the approach")
	check(not dash.moving["Switch LIGHTS"].transform.is_equal_approx(lights), "Landing lights with the gear")
	check(game.panel.switches.parts.size() == 8 and game.panel.switches.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")
	var range_: int = game.panel.switches.km
	game.panel.switches.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(game.panel.switches.km != range_, "The range key works as a control")


func check_start(pit: Node3D) -> void:
	pit.select_aircraft("Flanker")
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


## Triangles of a model, seen from the eyes. The glass of the mirrors does not count.
func walls(model: Node3D) -> PackedVector3Array:
	var found := PackedVector3Array()
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if mesh.name.begins_with("Pane"):
			continue
		var pose := mesh.transform
		var parent := mesh.get_parent() as Node3D
		while parent:
			pose = parent.transform * pose
			parent = parent.get_parent() as Node3D
		found.append_array(LARGE * pose * mesh.mesh.get_faces())
	model.free()
	return found


func closed(faces: PackedVector3Array, way: Vector3) -> bool:
	for i in range(0, faces.size(), 3):
		# A face seen from behind is not drawn.
		if Plane(faces[i], faces[i + 1], faces[i + 2]).normal.dot(way) < 0 \
				and Geometry3D.ray_intersects_triangle(Vector3.ZERO, way, faces[i], faces[i + 1], faces[i + 2]) != null:
			return true
	return false


## Open air must not show at the feet of the bow, nor anywhere inside the edge of the hood.
func check_frame() -> void:
	var bow := walls(preload("res://models/interior/flanker_canopy.glb").instantiate())
	# Right and down, as seen from the eyes.
	for spot_ in [Vector2(.855, .35), Vector2(.86, .472), Vector2(.88, .587), Vector2(.911, .666), Vector2(1.011, .748), Vector2(1.096, .804)]:
		for side in [-1, 1]:
			check(closed(bow, Vector3(spot_.x * side, -spot_.y, -1)), "No gap in the frame at %s" % [spot_ * Vector2(side, 1)])
	# Millimetres on the panel, as in flanker_front.py: within the edge on either side.
	var panel := walls(preload("res://models/interior/flanker_front.glb").instantiate())
	for edge: Array in [[Vector2(-200, 82), Vector2(-226, 88), Vector2(-390, 208), Vector2(-398, 222), Vector2(-393, 276), Vector2(-341, 250), Vector2(-200, 250)],
			[Vector2(200, 82), Vector2(332, 82), Vector2(405, 184), Vector2(409, 194), Vector2(404, 268), Vector2(341, 246), Vector2(200, 246)]]:
		var open: Array[Vector2] = []
		for x in range(200, 420, 9):
			for y in range(82, 280, 9):
				var spot_ := Vector2(x * signf(edge[0].x), y)
				if Geometry2D.is_point_in_polygon(spot_, PackedVector2Array(edge)) and not closed(panel, Station.on_panel(spot_.x, spot_.y, 630).origin):
					open.append(spot_)
		check(open.is_empty(), "The panel is closed inside its hood: %d open spots, %s" % [open.size(), open.slice(0, 6)])


# Beside the displays, from a head that has moved to the other side.
func check_slots(dash: Node3D) -> void:
	for side in [-1, 1]:
		var eye := Vector3(.05 * side, .03, -.02)
		var shell := TriangleMesh.new()
		shell.create_from_faces(LARGE * drawn_from(dash, eye).get_faces())
		var open := 0
		for x in range(290, 350, 2):
			for down in range(256, 440, 8):
				open += int(shell.intersect_ray(LARGE * eye, (Vector3(x * .001 * side, down * -.001, -.64) - eye).normalized()).is_empty())
		check(open == 0, "No slot beside the display on side %d: %d open spots" % [side, open])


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
