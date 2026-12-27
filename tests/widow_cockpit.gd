extends "res://tests/cockpit_systems.gd"
## The YF-23 cockpit: two displays with keys all around, the flat screen on the pedestal, up-front
## controller, engine display, lamps, switches, head-up display, two mirrors on a round bow, and a
## closed shell.
const Systems := preload("res://flight/cockpit/widow_systems.gd")
const Faces := preload("res://flight/cockpit/widow_faces.gd")
const Page := preload("res://flight/cockpit/widow_page.gd")
const Station := preload("res://flight/cockpit/widow.gd")
const LEAN_ := deg_to_rad(9.05) # As in widow_canopy.py: the bow leans forward by this much,
const HUB := Vector3(0, -306.1, -444.2) # and this is the middle of its circle, mm.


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
	game.effects.trim.airframe = "Widow" # The model of the jet itself is optional.
	game.runway.rolling = false # In the air.
	game.effects.gear_down = false
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The YF-23 needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["LeftDisplay", "RightDisplay", "Upfront 0", "Upfront 5", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	for side in ["Left", "Right"]:
		check(game.camera.is_position_in_frustum(pit.optics.get_node(side + "/Glass").global_position), "The mirror is in view: " + side)
	check(dash.displays.size == Vector2i(1536, 512) and dash.displays.screens.size() == 3, "Three pictures side by side")
	rails = 57
	check_clear(dash)
	check_closed(dash)
	check_planes(dash)
	check_bow(dash)
	check_wall(dash)
	check_corners(dash)
	check_glass(dash)
	check_upfront(dash)
	check_pages(dash)
	check_flat(dash)
	check_jet(dash)
	check_notes(dash)
	check_lamps(dash)
	check_levers(dash)
	check_mirrors(pit)
	check_start(pit)
	print("YF-23 cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# --- The model -------------------------------------------------------------------------

# Nothing of the panel stands between the pilot and the pictures.
func check_clear(dash: Node3D) -> void:
	for title: String in dash.monitors + ["Engines", "Upfront 0", "Upfront 5"]:
		var glass: Node3D = dash.get_node(title)
		var size: Vector2 = glass.mesh.size
		for part in ["Panel", "Consoles", "Seat"]:
			var body: TriangleMesh = dash.get_node(part).mesh.generate_triangle_mesh()
			for corner: Vector2 in [Vector2.ZERO, Vector2(-.4, -.4), Vector2(.4, -.4), Vector2(-.4, .4), Vector2(.4, .4)]:
				var at: Vector3 = glass.transform * Vector3(corner.x * size.x, corner.y * size.y, 0)
				check(body.intersect_segment(Vector3.ZERO, at * .9995).is_empty(), "%s covers %s at %s" % [part, title, corner])


# The bow is a true circle: its inner edge keeps one distance from the middle, and no sky shows between its bands.
func check_bow(dash: Node3D) -> void:
	const EDGE := 470 # Of the bolted frame behind it, mm.
	var up := Vector3(0, cos(LEAN_), -sin(LEAN_))
	for eye: Vector3 in [Vector3.ZERO, Vector3(-60, 40, -30), Vector3(60, 40, -30)]:
		var shell := drawn_from(dash, eye * .001, 1000)
		var seen := []
		var feet := []
		for i in range(-64, 65, 4):
			var way := Vector3.RIGHT * sin(deg_to_rad(i)) + up * cos(deg_to_rad(i))
			var first := 0
			var gap := 0
			for mm in range(412, EDGE): # The head-up display ends below that.
				var spot := HUB + way * mm
				var hit := shell.intersect_ray(eye, (spot - eye).normalized())
				if first and hit.is_empty() and mm > 427: # Farther in, a mirror hangs clear of it.
					gap = mm
				if first == 0 and not hit.is_empty():
					first = mm
			check(gap == 0, "The sky shows through the bow at %d degrees, %d mm, seen from %s" % [i, gap, eye])
			if absi(i) < 22: # The mirrors hang before the shoulders.
				seen.append(first)
			elif absi(i) > 62: # The seal of the windscreen comes out beside the feet.
				feet.append(first)
		if eye == Vector3.ZERO:
			check(seen.max() - seen.min() <= 6, "Its inner edge is a circle: %s" % [seen])
			check(seen.min() - feet.min() <= 15 and feet[0] == feet[1], "Down to its feet: %s" % [feet])


# A solid wall closes the arch behind the seat, wherever the head looks from.
func check_wall(dash: Node3D) -> void:
	const RING := 520 # Inside the arch of widow_canopy.py, mm,
	const AXIS := -.718 # and the height of its middle.
	for eye: Vector3 in [Vector3.ZERO, Vector3(-.12, .06, -.05), Vector3(.12, .06, -.05)]:
		var shell := drawn_from(dash, eye, 1000)
		var open := 0
		for i in range(-70, 71, 5):
			for mm in range(0, RING, 14):
				var spot := Vector3(sin(deg_to_rad(i)) * mm * .001, AXIS + cos(deg_to_rad(i)) * mm * .001, .600)
				open += int(shell.intersect_ray(eye * 1000, (spot - eye).normalized()).is_empty())
		check(open == 0, "A wall closes the arch behind the seat: open at %d places seen from %s" % [open, eye])


# Beside the seat nothing is open between the arch and the sills.
func check_corners(dash: Node3D) -> void:
	const EDGE := [[230, 280], [300, 370], [380, 440], [460, 490], [540, 530], [600, 545], [660, 550], [800, 550]] # Down and across, mm: the arch, then the sill.
	const SWAY := .012 # The head is never quite still.
	for eye: Vector3 in [Vector3.ZERO, Vector3(-SWAY, SWAY, 0), Vector3(SWAY, SWAY, 0), Vector3(-.10, .04, -.04), Vector3(.10, .04, -.04)]:
		var shell := drawn_from(dash, eye, 1000)
		var open := []
		for k in EDGE.size() - 1:
			for down in range(EDGE[k][0], EDGE[k + 1][0], 6):
				var far := lerpf(EDGE[k][1], EDGE[k + 1][1], inverse_lerp(EDGE[k][0], EDGE[k + 1][0], down))
				for side in [-1, 1]:
					for across in range(140, int(far), 6):
						var spot := Vector3(side * across, -down, 600) * .001
						if shell.intersect_ray(eye * 1000, (spot - eye).normalized()).is_empty():
							open.append(spot)
		check(open.is_empty(), "The corners beside the seat are closed: open at %d places seen from %s, as at %s" % [open.size(), eye, open[0] if open else null])


# --- Glass and controller --------------------------------------------------------------

# A point of the glass and the world behind it lie on one line from the eye.
func check_glass(dash: Node3D) -> void:
	var faces: Faces = dash.faces
	var glass: Node3D = dash.get_node("CombinerHUD")
	for eye in [Vector3.ZERO, Vector3(.015, -.01, .01)]:
		for way: Vector3 in [Vector3.FORWARD, Vector3(.08, .06, -1).normalized(), Vector3(-.1, -.08, -1).normalized()]:
			var at := Faces.pierce(way, eye) / Faces.SCALE
			var spot: Vector3 = glass.transform * Vector3(at.x, -at.y, 0)
			check((spot - eye).angle_to(way) < .002, "Symbols cover what they mark: %s from %s" % [way, eye])
	check(Faces.pierce(Vector3.BACK) == Vector2.INF, "Nothing behind the pilot")
	# What the pilot flies by stands inside the frame of the glass.
	var pane: PackedVector2Array = [Vector2(-114, 96), Vector2(114, 96), Vector2(178, 2), Vector2(147, -127), Vector2(94, -157), Vector2(-94, -157), Vector2(-147, -127), Vector2(-178, 2)]
	for spot: Vector2 in [Vector2.ZERO, Vector2(0, -230), Vector2(-272, -138), Vector2(290, -138), Vector2(faces.words_end, 174), Vector2(faces.steer.x + 110, faces.steer.y + 52)]:
		var at := Vector2(spot.x, -spot.y) / Faces.SCALE * 1000 + Vector2(0, Faces.PLACE.y * 1000)
		check(Geometry2D.is_point_in_polygon(at, pane), "On the glass: %s, which is %s" % [spot, at])


func check_upfront(dash: Node3D) -> void:
	var faces: Faces = dash.faces
	var rows := faces.upfront()
	check(rows.size() == 6 and rows.all(func(row) -> bool: return row.size() == 2), "Six lines of two fields")
	check(rows[0][0] == "B 5000 LB" and rows[0][1].begins_with("STR"), "Bingo fuel and the steerpoint: %s" % [rows])
	for row in rows:
		check((row[0] + row[1]).length() < 20, "Twenty characters a line: %s" % [row])
	# With a route to fly the first four lines hold steering data.
	dash.picture.nav.guidance = "G1 090°"
	dash.picture.nav.route = PackedVector2Array([Vector2(dash.picture.position.x + 5000, dash.picture.position.z)])
	rows = faces.upfront()
	check(rows[0][0] == "090/5.0" and rows[0][1] == "STR G1" and rows[1][0].begins_with("ETE"), "Steering data: %s" % [rows])
	for row in rows:
		check((row[0] + row[1]).length() < 20, "Twenty characters a line: %s" % [row])
	dash.picture.nav.route = PackedVector2Array()
	dash.picture.nav.guidance = ""


# --- Displays --------------------------------------------------------------------------

# Screen position of a key, given its display and place in millimetres from the middle.
func bezel(dash: Node3D, side: int, x: float, y: float) -> Vector2:
	return game.camera.unproject_position(dash.get_node(dash.monitors[side]).global_transform * Vector3(x * .001, y * .001, 0))


func check_pages(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	check(screens[0].page == Page.ADI and screens[1].page == Page.HSI and screens[2].page == Page.TSD, "Attitude, rose and map")
	check(screens.all(func(one) -> bool: return not one.mono), "All of them in colour")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for part in dash.monitors:
		check(game.camera.is_position_in_frustum(dash.get_node(part).global_position), "J brings into view: " + part)
	for side in 2:
		var one: Page = screens[side]
		for i in 5:
			check(game.panel.touch(game.camera, bezel(dash, side, (i - 2) * 24, -86)) and one.page == one.lower[i], "Lower key %d of display %d" % [i, side])
		for column in 2:
			for row in one.sides[column].size():
				one.page = Page.MENU
				game.panel.touch(game.camera, bezel(dash, side, 90.5 * (column * 2 - 1), (2 - row) * 24 + 4))
				check(one.page == one.sides[column][row], "The menu of display %d opens %s" % [side, Page.TITLES_[one.sides[column][row]]])
		for i in one.upper.size():
			one.page = Page.MENU
			game.panel.touch(game.camera, bezel(dash, side, (i - 2) * 24, 90))
			check(one.page == (one.upper[i] if one.upper[i] >= 0 else Page.MENU), "Upper key %d of the menu" % i)
		one.page = Page.HSI
		game.panel.touch(game.camera, bezel(dash, side, -90.5, 4))
		check(one.page == Page.HSI, "Keys without a legend do nothing")
		game.panel.touch(game.camera, bezel(dash, side, 90.5, -44))
		check(one.page == Page.MENU, "M brings the menu back")
		for i in Page.TITLES_.size():
			one.page = i
			game.move_camera(0)
			check(one._chart.visible == (i == Page.TSD) and one._video.visible == (i == Page.TPOD) and one._fan.visible == (i == Page.GROUND), "Layers of " + Page.TITLES_[i])
		one.page = Page.ADI
		game.panel.touch(game.camera, bezel(dash, side, 0, 0))
		check(one.page == Page.ADI + 1, "A click on the glass turns the page")
		one.page = Page.AIR
		var reach_: int = game.panel.switches.km
		game.panel.switches.use(game.camera, bezel(dash, side, 48, 90))
		check(game.panel.switches.km != reach_ and one.page == Page.AIR, "The range key of display %d" % side)
	# A missile has borrowed the right display.
	screens[1].page = Page.TPOD
	dash.displays._borrowed = Page.HSI
	game.panel.touch(game.camera, bezel(dash, 1, -24, -86))
	check(screens[1].page == Page.TSD and dash.displays._borrowed == -1, "A key opens its page during the flight of a missile")
	key(KEY_J)
	screens[0].page = Page.ADI
	screens[1].page = Page.HSI
	key(KEY_MINUS)
	check(screens[0].page == Page.ADI + 1, "- turns the left page")
	key(KEY_EQUAL)
	check(screens[1].page == Page.HSI + 1, "= turns the right page")
	screens[0].page = Page.ADI
	screens[1].page = Page.HSI


# The screen on the pedestal has no keys: a tap turns the page, and HOME brings tiles.
func check_flat(dash: Node3D) -> void:
	var one: Page = dash.displays.screens[Station.CENTRE]
	var others := [dash.displays.screens[0].page, dash.displays.screens[1].page]
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	var tap := func(at: Vector2) -> void: # Given in pixels of the page.
		var share := (at - Page.Signs.FRAME.position) / Page.Signs.FRAME.size
		game.panel.touch(game.camera, bezel(dash, Station.CENTRE, (share.x - .5) * 151, (.5 - share.y) * 113))
	for page in Page.TILES:
		check(one.page == page, "A tap brings the next page: %s" % Page.TITLES_[page])
		tap.call(Vector2(256, 200))
	check(one.page == Page.TILES[0], "And starts again")
	for i in Page.TILES.size():
		tap.call(Page.HOME.get_center())
		check(one.page == Page.MENU, "HOME brings the tiles")
		tap.call(Vector2(256, 90))
		check(one.page == Page.MENU, "Nothing beside them")
		tap.call(Page.tile(i).get_center())
		check(one.page == Page.TILES[i], "Tile %d" % i)
		check(Page.Signs.FRAME.encloses(Page.tile(i)) and Page.Signs.FRAME.encloses(Page.HOME), "On the screen")
	one.page = Page.TSD
	var km: int = game.panel.switches.km
	game.panel.switches.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(game.panel.switches.km != km and one.page == Page.TSD, "The rocker beside it changes the range of the map")
	check([dash.displays.screens[0].page, dash.displays.screens[1].page] == others, "The other two keep their pages")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)


# --- The jet behind them ---------------------------------------------------------------

func check_jet(dash: Node3D) -> void:
	var jet := Systems.new()
	var held := jet.cells()
	check(held.values().all(func(share: float) -> bool: return is_equal_approx(share, 1)), "Full tanks")
	check(is_equal_approx(Systems.CELLS.values().reduce(func(a, b): return a + b), 1), "The tanks hold all the fuel")
	jet.fuel = jet.full * .5
	held = jet.cells()
	var sum := 0.0
	for title: String in held:
		sum += held[title] * jet.CELLS[title] * jet.full
	check(is_equal_approx(sum, jet.fuel) and held["WING L"] == 0 and held["F2"] == 1, "The wings run dry first: %s" % held)
	check(jet.balance() > Systems.BALANCE.x and jet.balance() < Systems.BALANCE.y, "The centre of gravity moves with the fuel")
	# Pull: both tails turn their trailing edge up. Roll: they part, and so do the ailerons.
	jet.stick = Vector2(0, 1)
	var angles := jet.surfaces()
	check(angles.TAIL[0] < -10 and angles.TAIL[0] == angles.TAIL[1], "Pull")
	jet.stick = Vector2(1, 0)
	angles = jet.surfaces()
	check(angles.TAIL[0] > angles.TAIL[1] and angles.AIL[0] > 0 and angles.AIL[1] < 0, "Roll to the right")
	var see = dash.picture
	check(see.systems is Systems and see.systems.full == Systems.TOTAL, "Its own systems")


func check_notes(dash: Node3D) -> void:
	var jet := Systems.new()
	check(jet.advisories().is_empty(), "A sound jet has nothing to say")
	jet.parked = true
	check(jet.advisories() == ["HOLD BRAKE"], "Before the start")
	jet.parked = false
	jet.condition = .4
	jet.burning = true
	jet.core = [95.0, 95.0]
	jet.pressure = [80.0, 80.0]
	jet.hydraulic = [3000.0, 3000.0]
	jet._lamps(5)
	var words := jet.advisories()
	check(words.has("BBW OFF") and words.has("VMS DEGD") and words.has("R ENGINE") and not words.has("L GEN OUT"), "A wounded jet: %s" % [words])
	check(jet.lit("FIRE R") and not jet.lit("FIRE L"), "The right engine burns")
	jet.fuel = 3000.0
	jet._lamps(6)
	check(jet.advisories()[0] == "BINGO FUEL", "The newest note comes first")
	check(dash.displays.screens[0].advises and not dash.displays.screens[1].advises, "They stand on the left display")


func check_lamps(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	game.move_camera(0)
	for title in ["SHOOT", "NOSE", "LEFT", "RIGHT", "GEAR UNSAFE", "A/A", "A/G", "NAV", "INST", "SAM", "LOW ALT", "FIRE L", "FIRE R", "AMAD FIRE", "APU READY", "EPU", "OXY FLOW"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	check(dash.caution != null, "Master caution")
	var fire: StandardMaterial3D = dash.lamps["FIRE R"][0]
	jet.faults.clear()
	dash._lights(true, 1)
	var dark := fire.emission_energy_multiplier
	jet.faults["FIRE R"] = 0.0
	dash.picture.now = 0.0
	dash._lights(true, 1)
	check(fire.emission_energy_multiplier > dark * 5 and dash.caution.emission_energy_multiplier > 5, "The fire light burns and calls for attention")
	check(dash.lamps["LOW ALT"][0].emission_energy_multiplier < dark * .1, "A light that burns all over is black at rest")
	jet.faults.clear()
	dash.picture.warning = 0
	check(not dash._lit("SAM"), "Quiet sky")
	dash.picture.warning = 2
	check(dash._lit("SAM"), "A missile lights the warning")
	dash.picture.warning = 0
	dash.picture.target = dash.Picture.Contact.new()
	dash.picture.shoot = false
	check(range(20).all(func(i) -> bool: dash.picture.now = i * .05; return dash._lit("SHOOT")), "A steady light for a lock")
	dash.picture.shoot = true
	check(range(20).any(func(i) -> bool: dash.picture.now = i * .05; return not dash._lit("SHOOT")), "It flashes to shoot")
	dash.picture.target = null
	for gear in [true, false]:
		dash.picture.gear = gear
		var modes := ["A/A", "A/G", "NAV", "INST"].filter(func(title) -> bool: return dash._lit(title))
		check(modes == (["INST"] if gear else ["NAV"]), "One master mode at a time: %s" % [modes])


func check_levers(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var handle: Transform3D = dash.moving["Handle GEAR"].transform
	check(dash.wheels == 0 and jet.flaps == 0 and not dash._lit("NOSE") and not dash._lit("GEAR UNSAFE"), "Clean")
	game.effects.gear_down = true
	dash.fly(game, .05, 1, 1)
	dash.fly(game, .05, 1, 1)
	check(dash._lit("GEAR UNSAFE") and not dash._lit("NOSE"), "On the way")
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and jet.flaps == Station.FLAPS and dash._lit("NOSE"), "Gear and flaps for the approach")
	check(not dash.moving["Handle GEAR"].transform.is_equal_approx(handle), "The gear handle moves")
	var arm: AABB = dash.moving["Handle GEAR"].mesh.get_aabb()
	var tip := Vector3(arm.get_center().x, arm.end.y, arm.get_center().z)
	check((dash.moving["Handle GEAR"].transform * tip).y < (handle * tip).y, "Down is down")
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var states := [true, true, false, true, true, true, true, true]
	dash.operate(states, 1, -1, 1)
	var held := {}
	for title in ["Switch BATT", "Switch POWER", "Switch START", "Switch BRAKE", "Switch RADAR", "Switch NVG", "Switch UFC"]:
		held[title] = dash.moving[title].transform
	dash.operate(states.map(func(on: bool) -> bool: return not on), 1, -1, 1)
	for title in held:
		check(not dash.moving[title].transform.is_equal_approx(held[title]), title + " moves")
	check(game.panel.switches.parts.size() == 8 and game.panel.switches.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")


func check_mirrors(pit: Node3D) -> void:
	for title in ["Left", "Right"]:
		var holder: Node3D = pit.optics.get_node(title)
		var glass: MeshInstance3D = holder.get_node("Glass")
		check(glass.is_visible_in_tree() and glass.mesh is ArrayMesh and glass.mesh.get_faces().size() > 6, "Mirror cut by the model: " + title)
		check(is_zero_approx(glass.material_override.get_shader_parameter("cut")), "Its frame is in the model")
	check(not pit.optics.get_node("Crown").visible, "None on the crown")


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
