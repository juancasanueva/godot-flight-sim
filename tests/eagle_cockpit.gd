extends "res://tests/cockpit_systems.gd"
## The F-15EX front cockpit: one large touchscreen of eight, five or two windows under a strip
## of status boxes, a narrow head-up display, and the engine and standby displays beside it.
const Page := preload("res://flight/cockpit/eagle_page.gd")
const Large := preload("res://flight/cockpit/eagle_displays.gd")
const Station := preload("res://flight/cockpit/eagle.gd")
const Search := preload("res://flight/cockpit/eagle_pages/search.gd")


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
	game.effects.trim.airframe = "Eagle" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The F-15EX needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["LargeDisplay", "Engines", "Standby", "Keypad", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check_closed(dash)
	check_formats(dash.displays)
	check_touch(dash)
	check_pages(dash)
	check_search()
	check_strip(dash)
	check_lamps(dash)
	check_levers(dash)
	check_start(pit)
	check_mirrors(pit)
	print("F-15EX cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func check_formats(large: Large) -> void:
	check(large.screens.size() == 8, "Eight windows")
	for format in 3:
		large.arrange(format)
		var shown: Array = large.screens.filter(func(window) -> bool: return window.visible)
		check(shown.size() == [8, 5, 2][format], "Windows of format %d" % format)
		for window in shown:
			var place := Rect2(window.position, window.size * window.scale)
			check(Rect2(0, Large.STRIP, large.size.x, large.size.y - Large.STRIP).encloses(place), "Below the strip: %s" % place)
			for other in shown:
				check(other == window or not place.intersects(Rect2(other.position, other.size * other.scale)), "Windows never overlap")
	large.arrange(Large.EIGHT)


# Screen position of a point of the large display, in its own pixels.
func glass(dash: Node3D, at: Vector2) -> Vector2:
	var face: Node3D = dash.get_node("LargeDisplay")
	var share := at / Vector2(dash.displays.size) - Vector2.ONE * .5
	return game.camera.unproject_position(face.global_transform * Vector3(share.x * Station.LARGE.x, -share.y * Station.LARGE.y, 0))


func tap(dash: Node3D, side: int, spot := Vector2(.5, .5)) -> bool:
	var window = dash.displays.screens[side]
	return game.panel.touch(game.camera, glass(dash, window.position + spot * window.size * window.scale))


func check_touch(dash: Node3D) -> void:
	var large: Large = dash.displays
	var windows := large.screens
	large.chosen = 2
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	check(windows[0].page == Page.ADI and windows[2].page == Page.CAMERA and windows[1].page == Page.FCS, "As in the picture: attitude, camera, controls")
	var before := windows[4].page
	var held := windows[large.chosen].page
	check(tap(dash, 4) and windows[large.chosen].page == before and windows[4].page == held, "A tap swaps a small window with the selected one")
	tap(dash, 4)
	check(windows[4].page == before, "And back")
	tap(dash, 0)
	check(large.chosen == 0 and windows[0].page == Page.ADI, "The first tap selects a large window")
	tap(dash, 0)
	check(windows[0].page == Page.ADI + 1, "The next one turns its page")
	for i in 5:
		tap(dash, 0, Vector2(.5 + (i - 2) / 6.0, .97))
		check(windows[0].page == Page.LOWER[i], "Legend %d of the lower row" % i)
	tap(dash, 0, Vector2(.97, .5 + 2 / 6.0))
	check(windows[0].page == Page.MENU, "M brings the menu")
	for column in 2:
		for row in Page.SIDES[column].size():
			windows[0].page = Page.MENU
			tap(dash, 0, Vector2(.03 + .94 * column, .5 + (row - 2) / 6.0))
			check(windows[0].page == Page.SIDES[column][row], "The menu opens " + Page.TITLES_[Page.SIDES[column][row]])
	for pair in [[Page.UPPER, .03], [Page.UNDER, .97]]:
		for i in 5:
			windows[0].page = Page.MENU
			tap(dash, 0, Vector2(.5 + (i - 2) / 6.0, pair[1]))
			check(windows[0].page == (pair[0][i] if pair[0][i] >= 0 else Page.MENU), "Row of the menu, legend %d" % i)
	# A missile has borrowed the right window.
	windows[1].page = Page.TPOD
	large._borrowed = Page.FCS
	tap(dash, 1, Vector2(.5 - 2 / 6.0, .97))
	check(windows[1].page == Page.LOWER[0] and large._borrowed == -1, "A legend opens its page during the flight of a missile")
	windows[1].page = Page.FCS
	tap(dash, 0, Vector2(.5, .97))
	windows[0].page = Page.TSD
	var reach: int = game.panel.switches.km
	game.panel.switches.use(game.camera, glass(dash, windows[0].position + Vector2(.5 + 2 / 6.0, .03) * windows[0].size * windows[0].scale))
	check(game.panel.switches.km != reach and windows[0].page == Page.TSD, "RNG changes the range")
	# Pointing changes nothing.
	var pages := windows.map(func(window) -> int: return window.page)
	for side in 8:
		game.panel.switches.hover(game.camera, glass(dash, windows[side].position + windows[side].size * windows[side].scale * .5))
	check(pages == windows.map(func(window) -> int: return window.page) and large.chosen == 0, "Pointing changes nothing")
	# SSB steps through the formats; every window that is left keeps its page.
	for format in [Large.FIVE, Large.TWO, Large.EIGHT]:
		check(game.panel.touch(game.camera, glass(dash, large.strip.box("SSB").get_center())) and large.format == format, "SSB brings format %d" % format)
		check(windows[large.chosen].visible, "The selected window stays in sight")
	check(pages == windows.map(func(window) -> int: return window.page), "The pages stay")
	key(KEY_J)
	windows[0].page = Page.ADI
	windows[1].page = Page.HSI
	key(KEY_MINUS)
	check(windows[0].page == Page.ADI + 1, "- turns the left page")
	key(KEY_EQUAL)
	check(windows[1].page == Page.HSI + 1, "= turns the right page")


func check_pages(dash: Node3D) -> void:
	var window = dash.displays.screens[0]
	for other in dash.displays.screens:
		other.page = Page.ADI
	for i in Page.TITLES_.size():
		window.page = i
		game.move_camera(0)
		check(window._chart.visible == (i in [Page.TSD, Page.SIT]) and window._video.visible == (i in [Page.TPOD, Page.CAMERA])
			and window._fan.visible == (i == Page.GROUND), "Layers of " + Page.TITLES_[i])
	var pod = dash.displays.pod
	window.page = Page.CAMERA
	game.move_camera(0)
	check(pod.mode == pod.AHEAD and (-pod.lens.global_basis.z).angle_to(-game.plane.attitude().z) < .01, "The navigation camera looks along the nose")
	dash.displays.screens[1].page = Page.TPOD
	game.move_camera(0)
	check(pod.mode != pod.AHEAD and not window._video.visible, "The targeting camera comes first")
	dash.displays.screens[1].page = Page.ADI
	window.page = Page.ADI
	game.move_camera(0)
	check(pod.mode == pod.IDLE, "No camera runs unseen")


# The infrared search shows what is hot and ahead, near its angle above the nose.
func check_search() -> void:
	var level := Search.spot(Vector3(0, 0, -1))
	check(level.is_equal_approx(Search.AREA.get_center()), "Dead ahead in the middle")
	check(Search.spot(Vector3(.5, 0, -1)).x > level.x and Search.spot(Vector3(0, .3, -1)).y < level.y, "Right is right and up is up")
	check(Search.spot(Vector3(0, 0, 1)) == Vector2.INF, "Nothing from behind")


func check_strip(dash: Node3D) -> void:
	var strip = dash.displays.strip
	var jet: Station.Systems = dash.picture.systems
	jet.faults.clear()
	check(not strip.cautious() and strip.words("CAUTION") == "CAUTION", "Nothing to say")
	dash.picture.warning = 2
	check(strip.words("CAUTION") == "MISSILE", "A missile matters more than anything")
	dash.picture.warning = 0
	jet.faults["R GEN"] = dash.picture.now
	check(strip.cautious() and strip.listed(), "A new caution opens the list")
	jet.faults["R GEN"] = dash.picture.now - 60
	check(not strip.listed(), "It closes by itself")
	game.panel.touch(game.camera, glass(dash, strip.box("CAUTION").get_center()))
	check(strip.listed(), "A tap on CAUTION opens it again")
	game.panel.touch(game.camera, glass(dash, strip.box("CAUTION").get_center()))
	check(not strip.listed(), "And closes it")
	jet.faults.clear()


func check_lamps(dash: Node3D) -> void:
	for title in ["FIRE L", "FIRE R", "AMAD FIRE", "NOSE", "LEFT", "RIGHT", "GEAR UNSAFE", "A/A", "A/G", "NAV", "AI", "SAM", "LOW ALT", "CAN UNLKD", "SHOOT"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	dash.picture.warning = 2
	check(dash._lit("SAM"), "A missile lights the warning panel")
	dash.picture.warning = 0
	check(["A/A", "A/G", "NAV"].filter(func(title) -> bool: return dash._lit(title)).size() == 1, "One master mode at a time")
	check(dash.lamps["SHOOT"].size() == 2, "An attack light on either side of the bow")
	check(not dash._lit("SHOOT"), "Dark without a target")
	# The mark for east stands left of the north mark, and has to come round to the pilot.
	game.plane.yaw = -PI / 2
	for i in 80:
		game.move_camera(.05)
	var card: Basis = dash._rest["COMPASS"].basis.inverse() * dash.moving["COMPASS"].transform.basis
	check((card * Vector3.LEFT).is_equal_approx(Vector3.BACK), "The compass card shows east when flying east")


func check_levers(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var up: Transform3D = dash.moving["Handle GEAR"].transform
	check(dash.wheels == 0 and jet.flaps == 0 and not dash._lit("NOSE"), "Clean")
	game.effects.gear_down = true
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(not dash.moving["Handle GEAR"].transform.is_equal_approx(up) and dash.wheels == 1 and dash._lit("NOSE"), "The gear handle moves")


func check_start(pit: Node3D) -> void:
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
		var glass_: MeshInstance3D = holder if title == "Crown" else holder.get_node("Glass")
		check(glass_.is_visible_in_tree() and glass_.mesh is ArrayMesh and glass_.mesh.get_faces().size() > 6, "Mirror cut by the model: " + title)
		check(is_zero_approx(glass_.material_override.get_shader_parameter("cut")), "Its frame is in the model")
