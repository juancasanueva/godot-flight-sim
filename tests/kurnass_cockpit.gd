extends "res://tests/cockpit_systems.gd"
## The F-4E front cockpit: radar scope, warning receiver, gunsight, dials, flags, lights, switches
## and three mirrors in the bow.
const Page := preload("res://flight/cockpit/kurnass_page.gd")
const Search := preload("res://flight/cockpit/kurnass_pages/search.gd")
const Ground := preload("res://flight/cockpit/kurnass_pages/ground.gd")
const Receiver := preload("res://flight/cockpit/kurnass_pages/receiver.gd")
const Faces := preload("res://flight/cockpit/kurnass_faces.gd")
const Station := preload("res://flight/cockpit/kurnass.gd")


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
	game.effects.trim.airframe = "Kurnass" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The F-4E needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["RadarScope", "WarningScope", "Attitude", "Standby", "Fuel", "Tas", "Altitude", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	for mirror in ["Left/Glass", "Right/Glass", "Crown"]:
		check(game.camera.is_position_in_frustum(pit.optics.get_node(mirror).global_position), "In view: mirror " + mirror)
	check_dials(dash)
	check_sight(dash)
	check_gun(dash)
	check_pages(dash)
	check_radar(dash)
	check_camera(dash)
	check_receiver(dash)
	check_lights(dash)
	check_levers(dash)
	check_closed(dash)
	check_gaps(dash)
	check(faces_pilot(dash.get_node("Canopy").mesh.generate_triangle_mesh(), Vector3.ZERO, Vector3(0, -.03, -1)), "The glass of the sight faces the pilot")
	check_mirrors(pit)
	check_start(pit)
	print("F-4E cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Degrees clockwise of a needle from where the model has it.
func angle(dash: Node3D, title: String) -> float:
	var turn: Basis = dash._rest[title].basis.inverse() * dash.moving[title].transform.basis
	return fposmod(rad_to_deg(-turn.get_euler().y), 360)


func near(a: float, b: float) -> bool:
	return absf(wrapf(a - b, -180, 180)) < 1


func check_dials(dash: Node3D) -> void:
	for item in [[Station.KNOTS, 100, 34], [Station.KNOTS, 400, 226], [Station.CLIMB, 0, 270], [Station.CLIMB, -4, 125],
			[Station.RADAR, 500, 195], [Station.RADAR, 5000, 330], [Station.FLOW, 3, 222]]:
		check(is_equal_approx(Faces.read(item[0], item[1]), item[2]), "Printed scale at %s" % [item[1]])
	game.plane.speed = 150.0
	game.plane.throttle = .7
	game.plane.yaw = -PI / 2 # East.
	for i in 80:
		game.move_camera(.05)
	var jet: Station.Systems = dash.picture.systems
	var panel = game.panel.panel
	check(near(angle(dash, "SPEED"), Faces.read(Station.KNOTS, panel.speed_kt)), "The airspeed needle follows the jet")
	check(near(angle(dash, "SPEED") - angle(dash, "MACH"), Faces.read(Station.KNOTS, jet.mach * Station.SONIC)), "The Mach number stands under the needle")
	check(near(angle(dash, "ALTITUDE"), fposmod(panel.altitude_ft, 1000) * .36), "One turn per 1000 feet")
	check(near(angle(dash, "RADALT"), Faces.read(Station.RADAR, panel.clearance_ft)), "Radar altitude")
	check(near(angle(dash, "ALPHA"), 270 - 8.9 * jet.units()) and jet.units() > 9 and jet.units() < 16, "Angle of attack in units: %s" % jet.units())
	for side in 2:
		check(near(angle(dash, "RPM " + "LR"[side]), 17 + jet.core[side] * 2.5), "Engine speed")
		check(near(angle(dash, "FLOW " + "LR"[side]), Faces.read(Station.FLOW, jet.supply[side] * .001)), "Fuel flow")
	var card: Basis = dash._rest["CARD"].basis.inverse() * dash.moving["CARD"].transform.basis
	check((card * Vector3.RIGHT).is_equal_approx(Vector3.FORWARD), "The compass card shows east when flying east")
	var home: Vector2 = dash.faces.station()
	var line: Vector2 = home - Vector2(dash.picture.position.x, dash.picture.position.z)
	check(home != Vector2.INF and near(angle(dash, "TACAN"), rad_to_deg(atan2(line.x, -line.y) - dash.picture.heading)), "The needle points at the runway")
	check(jet.fuel <= jet.INTERNAL and jet.body() == jet.FUSELAGE, "The wings empty first")
	var held := jet.fuel
	jet.fuel = 1500
	check(jet.body() == 1500 and jet._states()["FUEL LEVEL LOW"], "Low fuel")
	jet.fuel = held


func check_sight(dash: Node3D) -> void:
	var see = dash.picture
	var before := [see.nav.armed, see.weapon]
	for item in [[true, "AIM-9X", "A/A", 0], [true, "GUN", "A/A", 0], [true, "AGM-65", "A/G", 35], [false, "GUN", "CAGE", 0], [true, "", "CAGE", 0]]:
		see.nav.armed = item[0]
		see.weapon = item[1]
		check(Faces.mode(see) == item[2] and Faces.depression(see) == item[3], "Sight for %s: %s" % [item[1], Faces.mode(see)])
	see.panel.powered = false
	check(Faces.mode(see) == "OFF", "The sight needs power")
	see.panel.powered = true
	see.nav.armed = before[0]
	see.weapon = before[1]
	# The ring stays on the glass when the pilot looks along the nose.
	var at: Vector2 = dash.faces._on_glass(Vector3.FORWARD)
	var room := Faces.SIGHT.size * .5
	check(absf(at.x) + 45 * Faces.MIL < room.x and absf(at.y) + 45 * Faces.MIL < room.y, "The ring fits on the glass: %s" % at)


# One step of a steady turn.
func turn_on(plane: RefCounted, cannon: Node) -> void:
	plane.speed = 220.0
	plane.yaw -= .15 / 60
	plane.pitch = .1
	plane.position += plane.attitude() * Vector3.FORWARD * 220 / 60.0
	var pose := Transform3D(plane.attitude(), plane.position)
	game.jet.transform = pose
	cannon.advance(1 / 60.0, pose, pose.basis * Vector3.FORWARD * 220)


# In a steady turn the dot lies where the ring outside the cockpit lies.
func check_gun(dash: Node3D) -> void:
	var cannon = game.cannon
	cannon.mode = cannon.Weapon.GUN
	var plane = game.plane
	for i in 120:
		turn_on(plane, cannon)
		game.move_camera(1 / 60.0)
	cannon.sight._project(game.camera, cannon.rounds.elapsed)
	check(dash.picture.weapon == "GUN" and Faces.mode(dash.picture) == "A/A", "The gun is selected")
	var at: Vector2 = dash.faces._on_glass(dash.faces.lead) / Faces.SCALE
	var glass: Node3D = dash.get_node("CombinerHUD")
	var dot: Vector2 = game.camera.unproject_position(glass.global_transform * Vector3(at.x, -at.y, 0))
	check(dash.faces.lead.angle_to(Vector3.FORWARD) > .02, "The dot lags behind the nose: %s" % dash.faces.lead)
	check(dot.distance_to(cannon.sight.aim) < 2, "Both sights agree: %s and %s" % [dot, cannon.sight.aim])
	# The aircraft moves 60 times a second, however often the screen does.
	var before: Vector3 = dash.faces.lead
	var jump := 0.0
	for i in 72:
		if i * 60 / 144 != (i - 1) * 60 / 144:
			turn_on(plane, cannon)
		game.move_camera(1 / 144.0)
		jump = maxf(jump, before.angle_to(dash.faces.lead))
		before = dash.faces.lead
	check(jump < .0015, "The dot stays still in a steady turn at 144 frames a second: %.4f" % jump)
	cannon.mode = cannon.Weapon.SAFE
	plane.pitch = 0
	for i in 40:
		game.move_camera(.05)


func check_pages(dash: Node3D) -> void:
	var scope = dash.displays.screens[0]
	var receiver = dash.displays.screens[1]
	check(scope.page == Page.RADAR and receiver.page == Receiver.PRIORITY, "Radar and warning receiver")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for part in ["RadarScope", "WarningScope", "Fuel", "Release"]:
		check(game.camera.is_position_in_frustum(dash.get_node(part).global_position), "J brings the whole panel into view: " + part)
	for side in 2:
		var glass: Node3D = dash.get_node(dash.monitors[side])
		var page = dash.displays.screens[side]
		var first: int = page.page
		for i in page.titles.size():
			check(game.panel.touch(game.camera, game.camera.unproject_position(glass.global_position)), "The glass takes clicks")
			check(page.page == (first + i + 1) % page.titles.size(), "Next page: %s" % page.titles[page.page])
			game.move_camera(0)
			check(page._video.visible == (side == 0 and page.page == Page.TV), "Camera only on its own page")
	key(KEY_J)
	key(KEY_MINUS)
	check(scope.page == Page.MAP and scope.page != receiver.page or receiver.page == Receiver.PRIORITY, "- turns the scope")
	key(KEY_EQUAL)
	check(receiver.page == Receiver.OPEN, "= turns the receiver")
	scope.page = Page.RADAR
	receiver.page = Receiver.PRIORITY


func check_radar(dash: Node3D) -> void:
	check(Search.plot(0, 0, 10000) == Vector2(256, Search.NEAR) and Search.plot(0, 10000, 10000) == Vector2(256, Search.FAR), "Range upward")
	check(Search.plot(Search.SCAN, 5000, 10000).x == 256 + Search.WIDE, "Bearing across")
	check(Search.plot(PI / 2, 5000, 10000) == Vector2.INF and Search.plot(0, 11000, 10000) == Vector2.INF, "Only what the radar scans")
	check(Search.antenna(0).x == -1 and is_equal_approx(Search.antenna(Search.PERIOD).x, 1) and Search.antenna(Search.PERIOD * 1.5).y == -1, "The antenna goes and comes back")
	check(Search.since(1, Search.PERIOD) < .001 and absf(Search.since(0, Search.PERIOD) - Search.PERIOD * .5) < .001, "Age of an echo")
	check(Search.steering_room(5000, 10000) == 1 and Search.steering_room(12000, 10000) == 0 and Search.steering_room(0, 10000) == 0, "Room for errors between the ends of the range")
	var see = dash.picture
	var before = see.target
	var foe = see.Contact.new()
	foe.place = see.position + see.frame * Vector3(300, 200, -3000)
	see.target = foe
	var aim: Vector2 = Search.aim(see)
	check(aim.x > 5 and aim.y < -5, "The dot shows the way to the target: %s" % aim)
	see.target = before
	var ahead: Vector2 = Vector2(see.position.x, see.position.z) + Vector2.UP.rotated(see.heading) * see.nav.km * 500
	check(Ground.place(ahead, see).distance_to(Ground.APEX + Vector2(0, -Ground.RADIUS * .5)) < 1, "The ground ahead stands above the jet")
	check(Ground.place(Vector2(see.position.x, see.position.z) * 2 - ahead, see) == Vector2.INF, "And nothing from behind")


# The tube has no corners, so the symbols use its middle; the picture has to fit them.
func check_camera(dash: Node3D) -> void:
	var see = dash.picture
	var pod = dash.displays.pod
	var before = see.target
	var foe = see.Contact.new()
	for away in [900.0, 6000.0]:
		foe.place = see.position + see.frame * Vector3(0, 0, -away)
		see.target = foe
		pod.follow(see, func(_x: float, _z: float) -> float: return 0.0)
		var wide: float = 2 * pod.lens.position.distance_to(foe.place) * tan(deg_to_rad(pod.lens.fov) * .5)
		var jet: float = pod.SPAN / wide * dash.displays.screens[0]._video.size.x
		var box: float = pod.size_of_target() * 512 * Page.TUBE
		check(is_equal_approx(jet, box), "The box has the size of a target %d m away: %.1f and %.1f" % [away, box, jet])
	see.target = before
	pod.suspend()


func check_receiver(dash: Node3D) -> void:
	var see = dash.picture
	var receiver = dash.displays.screens[1]
	var before: Array = see.contacts.duplicate()
	see.contacts.clear()
	for item in [[see.HOSTILE, 4000, false], [see.HOSTILE, 9000, true], [see.MISSILE, 7000, true], [see.ALLY, 500, false], [see.HOSTILE, 5000, false],
			[see.HOSTILE, 6000, false], [see.HOSTILE, 7000, false]]:
		var contact = see.Contact.new()
		contact.kind = item[0]
		contact.distance = item[1]
		contact.hunting = item[2]
		contact.speed = 250.0
		see.contacts.append(contact)
	var found: Array = receiver.heard()
	check(found.size() == Receiver.MOST and found.map(func(contact) -> float: return contact.distance) == [7000.0, 9000.0, 4000.0, 5000.0, 6000.0],
		"The missile first, then the fighter that hunts, then the near ones")
	receiver.page = Receiver.OPEN
	check(receiver.heard().size() == 6, "Open shows all of them, but no friends")
	check(dash._lit("RWR OPEN") and dash._lit("RWR SEARCH") and dash._lit("RWR ACT/PWR"), "Keys of the receiver")
	receiver.page = Receiver.PRIORITY
	see.contacts.assign(before)
	check(not dash._lit("RWR OPEN"), "And out again")


func check_lights(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	game.move_camera(0)
	for title in Station.WHITE_GLASS + Station.RED_GLASS + ["L OVERHT", "R OVERHT", "LOW ALT", "WHEELS", "IN RANGE", "PULL UP", "RWR LAUNCH", "RWR POWER", "RWR H"]:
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
	jet.condition = .2
	jet.burning = true
	var states := jet._states()
	check(states["R FIRE"] and states["PITCH AUG OFF"] and states["DUCT TEMP HIGH"] and not states["L FIRE"], "A wounded jet")
	jet.condition = 1.0
	jet.burning = false
	# White glass at rest, and in its own colour when it burns.
	var see = dash.picture
	var before := [see.weapon, see.nav.armed, see.shoot, jet.hook]
	see.weapon = "AGM-65"
	dash._lights(true, 1)
	check(dash.lamps["LI"][0].emission_energy_multiplier > 1 and dash.lamps["CTR"][0].emission_energy_multiplier == 0
		and dash.lamps["CTR"][0].albedo_color == Station.PALE, "The stations of the weapon light up")
	see.shoot = true
	see.now = 0.0
	dash._lights(true, 1)
	check(dash.lamps["SHOOT"].size() > 0 and dash.lamps["SHOOT"][0].emission_energy_multiplier > 5, "SHOOT")
	see.weapon = before[0]
	see.nav.armed = before[1]
	see.shoot = before[2]
	jet.hook = true
	check(dash.faces.alight("HOOK DOWN") and not dash.faces.alight("SPEEDBRAKE OUT") and not dash.faces.alight("-"), "One caption at the knee")
	jet.hook = before[3]
	for words in ["AUTOPILOT PITCH TRIM", "FUEL LEVEL LOW", "IFF"]:
		check(" ".join(Faces._halves(words)) == words and Faces._halves(words).size() == (1 if words == "IFF" else 2), "Two lines: " + words)
	# The indexer keeps out of sight until the wheels are down.
	jet.wheels = 0
	check(jet.indexer() == 9, "No indexer with the wheels up")
	jet.wheels = 1
	check(absi(jet.indexer()) <= 1, "Indexer for the approach")


func check_levers(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	var held := {}
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	for title in ["Handle GEAR", "Handle FLAPS", "Handle HOOK"]:
		held[title] = dash.moving[title].transform
	check(dash.wheels == 0 and jet.flaps == 0, "Clean")
	game.effects.gear_down = true
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and jet.flaps == jet.FLAPS and jet.slats == 1, "Gear, flaps and slats for the approach")
	for title in ["Handle GEAR", "Handle FLAPS"]:
		check(not dash.moving[title].transform.is_equal_approx(held[title]), title + " moves")
	# The wheel at the end of the gear handle goes down with the wheels.
	var arm: AABB = dash.moving["Handle GEAR"].mesh.get_aabb()
	var tip := Vector3(arm.get_center().x, arm.get_center().y, arm.end.z)
	check((dash.moving["Handle GEAR"].transform * tip).y < (held["Handle GEAR"] * tip).y, "Down is down")
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var states := [true, true, false, true, true, true, true, false]
	dash.operate(states, 1, -1, 1)
	check(near(angle(dash, "Switch SIGHT"), Station.KNOB[Faces.mode(dash.picture)]), "The knob of the sight follows the weapon")
	check(game.panel.switches.parts.size() == 8 and game.panel.switches.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")
	var range_: int = game.panel.switches.km
	game.panel.switches.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(game.panel.switches.km != range_, "The range knob changes the range")


# The world must not show between the panel and the canopy frame beside the engine gauges.
func check_gaps(dash: Node3D) -> void:
	var shell := drawn_from(dash, Vector3.ZERO)
	for down in range(310, 400, 10):
		for across in range(284, 324, 4):
			check(not shell.intersect_ray(Vector3.ZERO, Vector3(across, -down, -711).normalized()).is_empty(), "Closed at %d, %d" % [across, down])


func check_mirrors(pit: Node3D) -> void:
	for title in ["Left", "Right", "Crown"]:
		var holder: Node3D = pit.optics.get_node(title)
		var glass: MeshInstance3D = holder if title == "Crown" else holder.get_node("Glass")
		check(glass.is_visible_in_tree() and glass.mesh is ArrayMesh and glass.mesh.get_faces().size() > 6, "Mirror cut by the model: " + title)
		check(is_zero_approx(glass.material_override.get_shader_parameter("cut")), "Its frame is in the model")
	var crown: MeshInstance3D = pit.optics.get_node("Crown")
	var glass: MeshInstance3D = pit.optics.get_node("Left/Glass")
	pit.select_aircraft("Plain") # No model of its own: the common cockpit.
	check(not crown.visible and (glass.mesh as QuadMesh).size.is_equal_approx(pit.optics.GLASS)
		and glass.material_override.get_shader_parameter("cut") == 1.0, "The shared mirrors come back whole")


func check_start(pit: Node3D) -> void:
	pit.select_aircraft("Kurnass")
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
