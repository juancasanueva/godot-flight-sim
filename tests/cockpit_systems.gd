extends "res://tests/controls.gd"


## Hundredths below the eye where the cockpit begins one metre ahead: above that the window may show.
var ahead := 50
var rails := 46 # And beside the seat, half a metre from its middle.


func shift(code: int) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	event.shift_pressed = true
	game._unhandled_input(event)


# Turn to a control, wherever it is in this cockpit, and click it.
func reach(index: int) -> void:
	var pit = game.panel
	var bank = pit.switches
	if not bank.on_rail():
		pit.release_gaze()
		pit.reading = false
		pit.closeness = 0
		game.orbit = pit.bearing(bank.parts[index].position)
		game.move_camera(0)
	check(Rect2(Vector2.ZERO, screen.size).has_point(bank.center(index)), "Control in view: %d" % index)
	click(bank.center(index))


# The F-16 start-up turns the head to each of its own switches.
func check_guided_start() -> void:
	var pit = game.panel
	var bank = pit.switches
	shift(KEY_6)
	check(bank.cold and not bank.on_rail() and not bank.visible, "No rail over the F-16 panel")
	var eye: Vector3 = game.camera.global_position
	for i in 20:
		game.move_camera(.03)
		check(game.camera.global_position == eye, "The eye holds still over the switches")
	for index in 4:
		for i in 90:
			game.move_camera(.05)
		var middle := Vector2(screen.size) * .5
		check(bank.pending() == index and bank.center(index).distance_to(middle) < 40,
			"Looking at switch %d: %s" % [index, bank.center(index)])
		var lever: Node3D = bank.parts[index]
		var before := lever.transform
		click(middle)
		if index == 2:
			for i in 30:
				game.move_camera(.05)
			check(pit.reading and pit.dashboard.displays.screens[1].page == bank.Page.ENG, "Watch the engine spool up")
			for i in 60:
				game.move_camera(.05)
		else:
			game.move_camera(.5)
		check(not lever.transform.is_equal_approx(before), "Switch %d moves" % index)
	for i in 60:
		game.move_camera(.05)
	check(not bank.cold and not bank.active and game.orbit == Vector2.ZERO and pit.closeness == 0
		and pit.dashboard.displays.screens[1].page == bank.Page.HSD, "Ready to go, eyes to the front")

	# A look around by hand interrupts the guide until the next step.
	shift(KEY_6)
	for i in 90:
		game.move_camera(.05)
	var drag := InputEventMouseButton.new()
	drag.button_index = MOUSE_BUTTON_RIGHT
	drag.pressed = true
	game._unhandled_input(drag)
	var move := InputEventMouseMotion.new()
	move.relative = Vector2(200, 0)
	game._unhandled_input(move)
	drag.pressed = false
	game._unhandled_input(drag)
	var turned: Vector2 = game.orbit
	for i in 20:
		game.move_camera(.05)
	check(game.orbit == turned and bank.cold, "Free look during the start-up")
	key(KEY_1)
	for i in 90:
		game.move_camera(.05)
	check(bank.center(1).distance_to(Vector2(screen.size) * .5) < 40, "The next step takes over")
	key(KEY_ESCAPE)
	check(not bank.cold and not pit.gazing and game.orbit == Vector2.ZERO, "Cancel looks ahead again")


func point(at: Vector2) -> void:
	var move := InputEventMouseMotion.new()
	move.position = at
	game._unhandled_input(move)


# In the F-16 the pointer works the panel at any time in flight.
func check_free_clicks() -> void:
	game.settings.values[game.settings.FLIGHT_CONTROLS] = game.settings.FlightMode.RATE
	game.start(game.RANGE, game.FLYING)
	key(KEY_I)
	key(KEY_Z)
	var pit = game.panel
	var bank = pit.switches
	var screens: Array = pit.dashboard.displays.screens
	var km: int = bank.km
	game.move_camera(0)
	var rocker: Vector2 = bank.center(5) if bank.camera else game.camera.unproject_position(bank._spot(5))
	point(rocker)
	game.move_camera(.01)
	check(bank.hovered == 5 and bank.guide.visible and not bank.active, "The pointer names the control under it")
	click(rocker)
	check(bank.km != km and not game.cannon.tapped, "Click the range rocker while flying")
	var page: int = screens[0].page
	click(game.camera.unproject_position(pit.dashboard.get_node("Radar").global_position))
	check(screens[0].page != page and not game.cannon.tapped, "Click a display while flying")
	var sky := Vector2(screen.size) * Vector2(.5, .2)
	point(sky)
	game.move_camera(.01)
	check(bank.hovered < 0 and not bank.guide.visible, "Nothing to click in the sky")
	click(sky)
	check(game.cannon.tapped, "Clicks outside the controls still fire")
	game.cannon.release()
	point(rocker)
	game.move_camera(5)
	check(bank.hovered < 0, "The name goes away when the pointer rests")

	# The mouse steers until the pilot leans in.
	game.settings.values[game.settings.FLIGHT_CONTROLS] = game.settings.FlightMode.MOUSE_AIM
	check(game.mouse_aim.accepts(game), "Mouse Aim steers")
	km = bank.km
	click(rocker)
	check(bank.km == km, "A steering mouse has no pointer to click with")
	key(KEY_J)
	check(not game.mouse_aim.accepts(game), "Leaning in frees the mouse")
	for i in 20:
		game.move_camera(.05)
	click(bank.center(5))
	check(bank.km != km, "Click while leaning in")
	key(KEY_J)
	check(game.mouse_aim.accepts(game), "Leaning back steers again")


# A runway is smooth: a full power roll trembles, it does not throw the pilot around.
## In flight the afterburner shakes the view a little; dry thrust and other views do not.
func check_burner() -> void:
	for throttle in [.6, 1.0]:
		game.start(0, game.FLYING)
		key(KEY_I)
		var turn := 0.0
		var sway := 0.0
		for i in 180:
			game.plane.throttle = throttle
			game._process(1.0 / 60)
			var ahead: Basis = game.panel.global_basis * Basis(Vector3.RIGHT, -game.panel.Viper.LOOK_DOWN)
			if i > 90:
				turn = maxf(turn, ahead.get_rotation_quaternion().angle_to(game.camera.global_basis.get_rotation_quaternion()))
				sway = maxf(sway, game.panel.eye.length())
		if throttle < .7:
			check(turn < deg_to_rad(.005), "Dry thrust: %.3f degrees" % rad_to_deg(turn))
		else:
			check(turn > deg_to_rad(.05) and turn < deg_to_rad(.13), "Afterburner: %.3f degrees" % rad_to_deg(turn))
			check(sway < .008, "The head stays in place: %.4f m" % sway)


## Every part of every cockpit has to know where the eye is, or it shakes far out.
func check_steady() -> void:
	const Steady := preload("res://flight/cockpit/steady.gd")
	var pit: Node3D = game.panel
	var before: String = game.effects.trim.airframe
	game.start(5, game.FLYING)
	key(KEY_I)
	game._process(1.0 / 60)
	for aircraft in ["Falcon", "Eagle", "Tomcat", "Flanker", "Fulcrum", "Warthog", "Hornet", "Strike"]:
		pit.select_aircraft(aircraft)
		pit.eye = Vector3(.01, .02, -.03)
		pit.steady.place()
		var parts := 0
		var lost := 0
		for part: GeometryInstance3D in pit.find_children("*", "GeometryInstance3D", true, false):
			if not part.is_visible_in_tree() or part.get_viewport() != pit.get_viewport():
				continue
			parts += 1
			var told = part.get_instance_shader_parameter("pilot_eye")
			var local := Transform3D.IDENTITY
			var node: Node3D = part
			while node != pit:
				local = node.transform * local
				node = node.get_parent()
			if told == null or told.w != 1 or (local * Vector3(told.x, told.y, told.z)).distance_to(pit.eye) > .0001:
				lost += 1
		check(pit.visible and parts > 10 and lost == 0, "%s: %d of %d parts miss the eye" % [aircraft, lost, parts])
	var eye: Vector3 = pit.eye
	var place: Vector3 = game.camera.global_position
	pit.jolt(game.camera, Vector3(0, .05, 0))
	var moved: Vector3 = pit.global_basis.inverse() * (game.camera.global_position - place)
	check(moved.length() > .04 and (pit.eye - eye).distance_to(moved) < .005, "A jolt moves the eye with the camera")
	var shader: Shader = Steady.steady("shader_type spatial;\nrender_mode unshaded;\nuniform vec4 tint;\nvoid vertex() {\n\tUV *= 2.0;\n}\n")
	check(shader.code.contains("steady.gdshaderinc") and shader.code.contains("void vertex() {\n\tHOLD_STEADY\n"), "Engine shaders hold steady")
	check(Steady.steady("shader_type spatial;") == null, "Other shaders stay as they are")
	pit.select_aircraft(before)


func check_takeoff_roll() -> void:
	game.start(5, game.FLYING)
	key(KEY_I)
	var press := InputEventKey.new()
	press.keycode = KEY_W
	press.physical_keycode = KEY_W
	press.pressed = true
	Input.parse_input_event(press)
	Input.flush_buffered_events()
	var sway := 0.0
	var turn := 0.0
	for i in 420:
		game._physics_process(1.0 / 60)
		game._process(1.0 / 60)
		sway = maxf(sway, game.camera.global_position.distance_to(game.panel.global_position))
		var ahead: Basis = game.panel.global_basis * Basis(Vector3.RIGHT, -game.panel.Viper.LOOK_DOWN)
		turn = maxf(turn, ahead.get_rotation_quaternion().angle_to(game.camera.global_basis.get_rotation_quaternion()))
	press.pressed = false
	Input.parse_input_event(press)
	Input.flush_buffered_events()
	check(game.runway.rolling and game.plane.speed > 100 and game.audio.mix.bump > .4, "Fast roll")
	check(sway < .003, "The eye stays in its place: %.4f m" % sway)
	check(turn > deg_to_rad(.01) and turn < deg_to_rad(.12), "Faint tremor: %.3f degrees" % rad_to_deg(turn))


# A jet without a cockpit of its own would have the rail.
func check_rail() -> void:
	game.panel.select_aircraft("Plain")
	game.panel.switches.enter(game, true)
	var bank = game.panel.switches
	bank.camera = game.camera
	check(bank.on_rail() and bank.visible and bank.keys.size() == 8, "Rail in the other cockpits")
	for index in 4:
		check(bank.pending() == index, "Rail step %d" % index)
		bank._press(index)
		bank.advance(4)
	check(not bank.cold, "The rail starts the jet")
	game.panel.select_aircraft("Falcon")
	check(not bank.on_rail() and not bank.visible, "And leaves with them")


func test() -> void:
	screen.size = Vector2i(1280,720)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_6)
	check(game.state == game.READY and game.route == 5, "6 keeps normal runway launch")
	key(KEY_ENTER)
	key(KEY_I)
	check(game.panel.visible, "I keeps quick cockpit access")
	game.settings.values[game.settings.FLIGHT_CONTROLS] = game.settings.FlightMode.MOUSE_AIM
	shift(KEY_N)
	key(KEY_TAB)
	check(not game.panel.optics.goggles.visible, "Hangar suspends night vision")
	key(KEY_ESCAPE)
	check(game.panel.optics.goggles.visible, "Cockpit restores night vision")
	shift(KEY_I)
	check(not game.mouse_aim.accepts(game), "Panel releases Mouse Aim")
	key(KEY_ESCAPE)
	check(game.mouse_aim.accepts(game), "Mouse Aim resumes after interaction")
	shift(KEY_6)
	var pit = game.panel
	var bank = pit.get("switches")
	if not bank or not bank.cold:
		push_error("Shift+6 starts a parked cold cockpit")
		quit(1)
		return
	var screen_face = pit.panel
	check(bank.active and not screen_face.powered and not game.mouse_aim.accepts(game), "Cold and unlocked")
	var position: Vector3 = game.plane.position
	game._physics_process(.2)
	check(position == game.plane.position and game.plane.throttle == 0, "Held on brake")
	await shot("checklist")
	reach(2)
	check(bank.spool == 0 and not bank.cranking, "Cannot start out of order")
	reach(0)
	reach(1)
	game.move_camera(0)
	check(screen_face.powered and bank.cold, "Battery and avionics energize the panel")
	reach(2)
	reach(3)
	check(bank.cold and bank.cranking, "No brake release while spooling")
	key(KEY_F1)
	game._process(4)
	check(bank.spool < 1 and not bank.guide.visible, "Help pauses checklist")
	key(KEY_ESCAPE)
	game._process(4)
	check(bank.spool == 1, "Engine reaches idle")
	await shot("idle")
	reach(3)
	check(not bank.cold and not bank.active and game.instruments, "Release to pilot view")
	game.start(game.RANGE, game.FLYING)
	key(KEY_I)
	await shot("range")
	check(screen_face.avionics.radar and not screen_face.avionics.targets.is_empty(), "Live contacts")
	key(KEY_Z)
	shift(KEY_I)
	check(bank.active, "Interact in flight")
	var km: int = screen_face.avionics.km
	reach(4)
	reach(5)
	reach(6)
	game.move_camera(0)
	check(not screen_face.avionics.radar and screen_face.avionics.km != km, "Standby and scale")
	check(not game.cannon.tapped and game.cannon.armed, "Panel clicks never fire")
	key(KEY_ESCAPE)
	check(not bank.active and game.state == game.FLYING, "Return to flight without pausing")
	for i in 3:
		key(KEY_U)
	await shot("night")
	var letters: float = pit.dashboard._letters[0].get_shader_parameter("glow")
	check(letters > .02 and letters < .54 and bank.illumination < 1, "Dim night wash")
	shift(KEY_N)
	await shot("goggles")
	check(pit.optics.goggles.visible, "Cockpit night vision")
	key(KEY_H)
	check(not pit.optics.goggles.visible and not pit.visible, "Clean view suspends optics")
	key(KEY_H)
	key(KEY_C)
	check(not pit.optics.goggles.visible and not game.instruments, "No NV in chase view")
	shift(KEY_6)
	key(KEY_ESCAPE)
	check(not bank.cold and game.state == game.READY, "Cancel safely on runway")
	key(KEY_TAB)
	check(game.hangar.visible, "Inspect a parked jet")
	shift(KEY_6)
	check(not game.hangar.visible and bank.cold and bank.active, "Cold start from hangar")
	key(KEY_1)
	key(KEY_2)
	key(KEY_3)
	game._process(4)
	key(KEY_4)
	check(not bank.cold and not bank.active and pit.visible, "Keyboard checklist releases brake")
	check_guided_start()
	check_free_clicks()
	check_takeoff_roll()
	check_burner()
	check_steady()
	check_rail()
	print("Cockpit systems: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Below the rails of the canopy the pilot sees cockpit in every direction, and never the world outside.
func check_closed(dash: Node3D) -> void:
	var open := []
	var tried := 0
	for eye in [Vector3.ZERO, Vector3(-.04, .02, 0), Vector3(.04, .02, 0)]:
		var shell := drawn_from(dash, eye, 1000)
		var spots: Array[Vector3] = []
		for down in range(rails, 92, 3):
			for back in range(-30, 52, 2): # Both side walls,
				for side in [-.505, .505]:
					spots.append(Vector3(side, down * -.01, back * .01))
			for across in range(-50, 51, 2): # the bulkhead behind the seat,
				spots.append(Vector3(across * .01, down * -.01, .515))
		for down in range(ahead, 121): # and what lies ahead, under the panel.
			for across in range(-42, 43):
				spots.append(Vector3(across * .01, down * -.01, -1))
		tried += spots.size()
		for spot in spots:
			if shell.intersect_ray(eye * 1000, (spot - eye).normalized()).is_empty():
				open.append([eye, spot])
	check(open.is_empty(), "The world shows through the cockpit in %d of %d directions, as from %s to %s" % ([open.size(), tried] + (open[0] if open else [0, 0])))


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


# What an eye sees of the cockpit: the engine only draws the sheets that face it.
func drawn_from(dash: Node3D, eye: Vector3, scale := 1.0) -> TriangleMesh:
	var sheets := PackedVector3Array()
	for part: MeshInstance3D in dash.find_children("*", "MeshInstance3D", true, false):
		if not part.is_visible_in_tree() or not part.mesh:
			continue
		var pose := part.transform
		var holder := part.get_parent() as Node3D
		while holder and holder != dash:
			pose = holder.transform * pose
			holder = holder.get_parent() as Node3D
		if not holder: # In a viewport of its own.
			continue
		var points: PackedVector3Array = pose * part.mesh.get_faces()
		for i in range(0, points.size(), 3):
			if (points[i + 2] - points[i]).cross(points[i + 1] - points[i]).dot(points[i] - eye) < 0:
				sheets.append_array([points[i] * scale, points[i + 1] * scale, points[i + 2] * scale])
	var shell := TriangleMesh.new()
	shell.create_from_faces(sheets)
	return shell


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
