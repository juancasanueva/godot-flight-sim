extends "res://tests/cockpit_systems.gd"
## The Su-15TM cockpit: radar scope, hanging sight, dials, windows with words, warning receiver,
## switches, one mirror on a round bow, and a closed shell.
const Systems := preload("res://flight/cockpit/flagon_systems.gd")
const Faces := preload("res://flight/cockpit/flagon_faces.gd")
const Scope := preload("res://flight/cockpit/flagon_page.gd")
const Search := preload("res://flight/cockpit/flagon_pages/search.gd")
const Station := preload("res://flight/cockpit/flagon.gd")
const FINE := Faces.FINE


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
	game.effects.trim.airframe = "Flagon" # The model of the jet itself is optional.
	if not game.jet.has_node("FlagonGunPods"):
		var pods := Node3D.new()
		pods.name = "FlagonGunPods"
		game.jet.add_child(pods)
	game.runway.rolling = false # In the air.
	game.effects.gear_down = false
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The Su-15TM needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["RadarScope", "Attitude", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check(game.camera.is_position_in_frustum(pit.optics.get_node("Crown").global_position), "The mirror on the crown is in view")
	check_closed(dash)
	check_planes(dash)
	check_bow(dash)
	check_wall(dash)
	check_corners(dash)
	check_glasses(dash)
	check_sight(dash)
	check_scope(dash)
	check_radar(dash)
	check_gun(dash)
	check_fuel(dash)
	check_receiver(dash)
	check_lights(dash)
	check_runway(dash)
	check_levers(dash)
	check_dials(dash)
	check_mirror(pit)
	check_start(pit)
	print("Su-15TM cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Degrees clockwise of a needle from where the model has it.
func angle(dash: Node3D, title: String) -> float:
	var turn: Basis = dash._rest[title].basis.inverse() * dash.moving[title].transform.basis
	return fposmod(-rad_to_deg(turn.get_euler().y), 360)


func reads(dash: Node3D, title: String, degrees: float) -> void:
	var off := absf(wrapf(angle(dash, title) - degrees, -180, 180))
	check(off < .6, "%s stands at %.1f degrees, not %.1f" % [title, angle(dash, title), fposmod(degrees, 360)])


# The bow is a true circle: its inner edge keeps one distance from the middle, and no sky shows between its bands.
func check_bow(dash: Node3D) -> void:
	const LEAN_ := deg_to_rad(11) # As in flagon_canopy.py: the bow leans forward by this much,
	const HUB := Vector3(0, -82, -395) # and this is the middle of its inner edge,
	const REACH := 310 # of this radius, mm.
	const EDGE := 356 # Of the ring that slides behind it.
	var up := Vector3(0, cos(LEAN_), -sin(LEAN_))
	for eye: Vector3 in [Vector3.ZERO, Vector3(-60, 40, -30), Vector3(60, 40, -30)]:
		var shell := drawn_from(dash, eye * .001, 1000)
		for i in range(-92, 93, 4):
			var way := Vector3.RIGHT * sin(deg_to_rad(i)) + up * cos(deg_to_rad(i))
			var first := 0
			for mm in range(REACH - 12, EDGE):
				var spot := HUB + way * mm
				var hit := shell.intersect_ray(eye, (spot - eye).normalized())
				if first and hit.is_empty() and mm < EDGE - 14:
					check(false, "The sky shows through the bow at %d degrees, %d mm" % [i, mm])
				if first == 0 and not hit.is_empty() and hit.position.distance_to(spot) < 3:
					first = mm
			if eye == Vector3.ZERO and absi(i) >= 20: # The mirror hangs before the crown.
				check(absi(first - REACH) < 4, "Its inner edge is a circle: %d mm at %d degrees" % [first, i])


# A solid wall closes the arch behind the seat, wherever the head looks from.
func check_wall(dash: Node3D) -> void:
	const RING := 290 # Inside the arch of flagon_canopy.py, mm,
	const AXIS := -.075 # and the height of its middle.
	for eye: Vector3 in [Vector3.ZERO, Vector3(-.12, .06, -.05), Vector3(.12, .06, -.05)]:
		var shell := drawn_from(dash, eye, 1000)
		var open := 0
		for i in range(-90, 91, 5):
			for mm in range(0, RING, 14):
				var spot := Vector3(sin(deg_to_rad(i)) * mm * .001, AXIS + cos(deg_to_rad(i)) * mm * .001, .515)
				open += int(shell.intersect_ray(eye * 1000, (spot - eye).normalized()).is_empty())
		check(open == 0, "A wall closes the arch behind the seat: open at %d places seen from %s" % [open, eye])


# Below its middle the arch behind the seat runs down and out to the sills, and the wall goes with it: right
# of the headrest and left of it nothing is open, up to where the glass begins.
func check_corners(dash: Node3D) -> void:
	const EDGE := [[75, 300], [127, 295], [171, 288], [200, 287], [230, 304], [260, 325], [288, 386], [330, 380], [460, 380]] # Down and across, mm: the arch, then the sill.
	const SWAY := .012 # The head is never quite still.
	for eye: Vector3 in [Vector3.ZERO, Vector3(-SWAY, SWAY, 0), Vector3(SWAY, SWAY, 0), Vector3(-.10, .04, -.04), Vector3(.10, .04, -.04)]:
		var shell := drawn_from(dash, eye, 1000)
		var open := []
		for k in EDGE.size() - 1:
			for down in range(EDGE[k][0], EDGE[k + 1][0], 6):
				var far := lerpf(EDGE[k][1], EDGE[k + 1][1], inverse_lerp(EDGE[k][0], EDGE[k + 1][0], down))
				for side in [-1, 1]:
					for across in range(140, int(far), 6):
						var spot := Vector3(side * across, -down, 515) * .001
						if shell.intersect_ray(eye * 1000, (spot - eye).normalized()).is_empty():
							open.append(spot)
		check(open.is_empty(), "The corners beside the seat are closed: open at %d places seen from %s, as at %s" % [open.size(), eye, open[0] if open else null])


# The live pictures lie on the glass of the model: what is around them must not cover a part of them.
func check_glasses(dash: Node3D) -> void:
	var shell := drawn_from(dash, Vector3.ZERO)
	for title in ["RadarScope", "Fuel", "Breath", "Navset"]: # A round mask lies over the tape of the horizon.
		var glass: MeshInstance3D = dash.get_node(title)
		var half: Vector2 = (glass.mesh as QuadMesh).size * .5
		var hidden := 0
		for i in 9:
			for j in 9:
				var spot := glass.transform * Vector3((i - 4) / 4.0 * half.x * .9, (j - 4) / 4.0 * half.y * .86, 0)
				var hit := shell.intersect_ray(Vector3.ZERO, spot.normalized())
				hidden += int(hit.is_empty() or hit.position.length() < spot.length() - .012)
		check(hidden == 0, "Nothing covers %s: %d spots" % [title, hidden])


# Where the figures of flagon_front.py are printed.
func check_dials(dash: Node3D) -> void:
	var see = dash.picture
	var panel = dash.faces.panel
	var jet: Systems = see.systems
	see.speed = 1000 / 3.6
	see.indicated = see.speed
	see.position.y = 2750
	panel.climb = 50.0
	panel.clearance_ft = 200 / .3048
	panel.bank = .3
	jet.mach = 1.6
	jet.load = 5.0
	jet.fan = [50.0, 100.0]
	jet.core = [70.0, 100.0]
	jet.egt = [600.0, 700.0]
	jet.pressure = [57.0, 57.0]
	jet.hydraulic = [3000.0, 3000.0]
	jet.braked = true
	dash._dials(true)
	for item in [["SPEED", 162], ["ALTITUDE", 270], ["KILOMETRES", 33], ["CLIMB", 350], ["RADIO", 423], ["BUG", 340], ["MACH", 375], ["LOAD", 116],
			["LOW L", 196.5], ["LOW R", 358], ["HIGH L", 261.1], ["HEAT L", 74.1], ["HEAT R", -36.8], ["OIL L", 134.9], ["OIL R", 315.1],
			["HYDRAULIC 1", 116.7], ["BRAKE L", 127.5], ["BRAKE R", 322.5], ["AIR 1", 112.5], ["BUS", 418.6], ["VOLTS", 104], ["AMPS", -27.5]]:
		reads(dash, item[0], item[1])
	var wings: Basis = dash._rest["BANK"].basis.inverse() * dash.moving["BANK"].transform.basis
	check(is_equal_approx(wings.get_euler().y, .3), "The aircraft on the horizon leans with the jet: %s" % wings.get_euler())
	jet.braked = false
	panel.climb = -100.0
	dash._dials(false)
	reads(dash, "CLIMB", 160)
	reads(dash, "RADIO", 232)
	reads(dash, "BUS", 245)
	reads(dash, "BRAKE L", 180)
	reads(dash, "TURN", 0)
	panel.bank = 0.0
	see.heading = PI / 2
	dash._steer()
	var card: Basis = dash._rest["CARD"].basis.inverse() * dash.moving["CARD"].transform.basis
	check((card * Vector3.RIGHT).is_equal_approx(Vector3.FORWARD), "The card shows east when flying east")
	var goal: Vector2 = Faces.Sight.Page.goal(see)
	var line := goal - Vector2(see.position.x, see.position.z)
	if goal != Vector2.INF:
		reads(dash, "ROUTE", rad_to_deg(atan2(line.x, -line.y)) - 90)
	for title in ["SLIP", "BALL", "HOUR", "MINUTE", "SECOND", "PEAK", "PRESSURE", "FLOW", "OXYGEN"]:
		check(dash.moving.has(title), "Needle " + title)


func check_fuel(dash: Node3D) -> void:
	game.plane.speed = 150.0
	game.plane.throttle = .7
	for i in 60:
		game.move_camera(.05)
	var jet: Systems = dash.picture.systems
	check(jet.fuel < jet.CONTENTS and jet.fuel > jet.CONTENTS - 300, "Fuel in kilograms: %s" % jet.fuel)
	check(jet.squeezed(jet.hydraulic[0]) > 200 and jet.squeezed(jet.hydraulic[0]) < 220, "Hydraulic pressure: %s" % jet.squeezed(jet.hydraulic[0]))
	var before := jet.fuel
	jet.fuel = jet.CONTENTS * .75
	check(jet.empty("3") and not jet.empty("2") and dash._lit("TANK 3") and not dash._lit("PUMP 3") and dash._lit("PUMP 2"), "The third tank runs dry first")
	jet.fuel = 990.0
	check(jet._states()["FUEL LOW"] and jet.empty("2") and jet.empty("1"), "The last 1000 kg")
	jet.fuel = before
	check(not jet._states()["FUEL LOW"] and not dash._lit("TANK 3"), "Enough fuel")
	jet.step(game.plane, null, 1, .5)
	check(jet.idle_stick > 0, "Nobody moves the stick")
	jet.stick = Vector2(.5, 0)
	jet.step(game.plane, null, 1.5, .5)
	check(jet.idle_stick == 0 and not dash._lit("AUTOPILOT"), "A hand on the stick takes over from the autopilot")
	jet.stick = Vector2.ZERO
	for i in 4:
		jet.step(game.plane, null, 2 + i * .5, .5)
	check(dash._lit("AUTOPILOT"), "Which takes the jet back later")


func check_sight(dash: Node3D) -> void:
	var see = dash.picture
	var before := [see.nav.armed, see.weapon]
	for item in [[true, "AIM-120", 0], [true, "GUN", 0], [true, "AGM-65", 35], [false, "AGM-65", 0]]:
		see.nav.armed = item[0]
		see.weapon = item[1]
		check(Faces.depression(see) == item[2], "The ring for %s lies %d thousandths low" % [item[1], Faces.depression(see)])
	see.nav.armed = before[0]
	see.weapon = before[1]
	# The ring stays on the glass when the pilot looks along the nose, also when it is lowered.
	var room := Faces.SIGHT.size * .5
	for low in [0, Faces.GROUND_ANGLE]:
		var at: Vector2 = dash.faces._on_glass(Vector3.FORWARD.rotated(Vector3.RIGHT, -low * .001))
		check(absf(at.x) + Faces.RINGS[1] * Faces.MIL < room.x and absf(at.y) + Faces.RINGS[0] * Faces.MIL < room.y, "The ring fits on the glass: %s" % at)
	# A pixel of the plate covers the direction it was made for.
	var glass: Node3D = dash.get_node("CombinerHUD")
	for way: Vector3 in [Vector3(0, -.03, -1), Vector3(.06, .08, -1)]:
		var at: Vector2 = dash.faces._on_glass(way.normalized()) / FINE
		var spot: Vector3 = glass.transform * Vector3(at.x, -at.y, 0)
		check((spot - see.eye).normalized().distance_to(way.normalized()) < .001, "The symbols lie on the world: %s" % way)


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
	var before: Vector3 = game.plane.position
	cannon.mode = cannon.Weapon.GUN
	for i in 120:
		turn_on(game.plane, cannon)
		game.move_camera(1 / 60.0)
	game.camera.position = game.plane.position # Without the tremble of the airframe.
	cannon.sight._project(game.camera, cannon.rounds.elapsed)
	check(dash.picture.weapon == "GUN" and dash._lit("PPU") and not dash._lit("URVV"), "The gun is selected")
	reads(dash, "Switch WEAPON", Station.CHOICES["GUN"])
	var dot: Vector2 = game.camera.unproject_position(game.plane.position + game.plane.attitude() * dash.faces.lead * 1000)
	check(dash.faces.lead.angle_to(Vector3.FORWARD) > .02, "The ring lags behind the nose: %s" % dash.faces.lead)
	check(dot.distance_to(cannon.sight.aim) < 2, "Both sights agree: %s and %s" % [dot, cannon.sight.aim])
	cannon.mode = cannon.Weapon.LONG
	game.move_camera(1 / 60.0)
	check(dash.faces.lead == Vector3.FORWARD, "For missiles it stands still")
	dash.operate([true, true, true, false, true, false, false, false], 1, -1, 0)
	reads(dash, "Switch WEAPON", Station.MISSILES)
	cannon.mode = cannon.Weapon.SAFE
	game.plane.pitch = 0
	game.plane.position = before
	for i in 40:
		game.move_camera(.05)


func check_scope(dash: Node3D) -> void:
	var scope = dash.displays.screens[0]
	check(dash.displays.screens.size() == 1 and scope.page == Scope.SCAN, "One scope with the radar picture")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for part in ["RadarScope", "Attitude", "Fuel", "Distance"]:
		check(game.camera.is_position_in_frustum(dash.get_node(part).global_position), "J brings the whole panel into view: " + part)
	var glass: Node3D = dash.get_node("RadarScope")
	for page in [Scope.SEEKER, Scope.SCAN]:
		check(game.panel.touch(game.camera, game.camera.unproject_position(glass.global_position)), "The scope takes clicks")
		check(scope.page == page, "Next page: %s" % scope.titles[scope.page])
		game.move_camera(0)
	key(KEY_J)
	key(KEY_MINUS)
	check(scope.page == Scope.SEEKER, "- turns the scope")
	key(KEY_EQUAL)
	check(scope.page == Scope.SCAN and dash.outline(game.camera, 0).size() == 5, "And back again")


func check_radar(dash: Node3D) -> void:
	var field := Search.FIELD
	check(Search.plot(0, 0, 10000) == Vector2(256, field.end.y) and Search.plot(0, 10000, 10000) == Vector2(256, field.position.y), "Range upward")
	check(Search.plot(Search.SCAN, 5000, 10000) == Vector2(field.end.x, 256), "Bearing across")
	check(Search.plot(PI / 2, 5000, 10000) == Vector2.INF and Search.plot(0, 11000, 10000) == Vector2.INF, "Only what the radar scans")
	check(Search.beam(0).x == -1 and is_equal_approx(Search.beam(Search.PERIOD).x, 1) and Search.beam(Search.PERIOD * 1.5).y == -1, "The beam goes and comes back")
	check(Search.since(1, Search.PERIOD) < .001 and absf(Search.since(0, Search.PERIOD) - Search.PERIOD * .5) < .001, "Age of an echo")
	var see = dash.picture
	var before := [see.target, see.nav.radar, see.now]
	var pen := Search.Stroke.new()
	Search.scale(pen)
	check(pen._lines.size() > 20 and Array(pen._lines).all(func(at: Vector2) -> bool: return field.grow(1).has_point(at)), "The scale lies on the tube")
	# With nothing behind the beam there is nothing to draw, which must not fail.
	for now in [0.0, Search.PERIOD * .999, Search.PERIOD, Search.PERIOD * 1.3]:
		see.now = now
		dash.displays.screens[0].refresh()
	var foe = see.Contact.new()
	foe.place = see.position + see.frame * Vector3(300, 200, -3000)
	foe.distance = 3000
	foe.bearing = .1
	see.target = foe
	check(dash._lit("LOCK") and dash._lit("CAPTURE") and not dash._lit("SEARCH"), "The red jewel says that a target is held")
	dash.operate([true, true, true, false, true, false, false, false], 1, -1, 0)
	reads(dash, "Switch ZONE", rad_to_deg(.1) * Station.ZONE)
	see.target = null
	see.nav.radar = true
	check(dash._lit("SEARCH") and dash._lit("SET") and not dash._lit("LOCK"), "The radar searches")
	see.nav.radar = false
	check(not dash._lit("SEARCH") and not dash._lit("SET") and not dash._lit("EMIT"), "The radar is off")
	see.target = before[0]
	see.nav.radar = before[1]
	see.now = before[2]


func check_receiver(dash: Node3D) -> void:
	for item in [[-.5, "SPO FL"], [.5, "SPO FR"], [-2.5, "SPO RL"], [2.5, "SPO RR"]]:
		check(Faces.quarter(item[0]) == item[1] and dash.lamps.has(item[1]), "Quarter of a threat at %s" % item[0])
	var see = dash.picture
	var before: Array = see.contacts.duplicate()
	see.contacts.clear()
	for item in [[see.HOSTILE, 9000, true, 2.5], [see.ALLY, 500, true, -.5], [see.HOSTILE, 60000, true, -.5]]:
		var contact = see.Contact.new()
		contact.kind = item[0]
		contact.distance = item[1]
		contact.hunting = item[2]
		contact.bearing = item[3]
		contact.speed = 250.0
		see.contacts.append(contact)
	check(dash.faces.hunters().size() == 1 and dash._lit("SPO RR") and not dash._lit("SPO FL"), "Only the hostile fighter in reach")
	see.contacts.assign(before)


func check_lights(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	game.move_camera(0)
	for title in ["FIRE L", "FIRE R", "FUEL LOW", "TANK 1", "TANK 2", "TANK 3", "HYD 1", "GEN R", "SURGE", "ENGINE L", "AB R", "AUTOPILOT", "TRIM", "RAMPS",
			"AIRBRAKE", "COURSE", "BRAKED", "STORE 1", "STORE 6", "LOCK", "LOW", "MARKER", "SET", "FLAPS UP", "PUMP 3", "PPU", "URVV"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	check(dash.caution != null, "Master caution")
	var fire: StandardMaterial3D = dash.lamps["FIRE L"][0]
	jet.faults.clear()
	dash.picture.now = 0.0
	dash._lights(true, 1)
	var dark := fire.emission_energy_multiplier
	var glass := fire.albedo_color
	check(glass == Station.PALE and dark == 0, "The windows are pale glass at rest")
	jet.faults["FIRE L"] = 0.0
	dash._lights(true, 1)
	check(fire.emission_energy_multiplier > 1 and fire.albedo_color != Station.PALE and dash.caution.emission_energy_multiplier > 5, "The fire light burns and calls for attention")
	check(dash.lamps["FIRE R"][0].emission_energy_multiplier == 0, "Only the engine that burns")
	jet.faults.clear()
	jet.condition = .2
	jet.burning = true
	var states := jet._states()
	check(states["FIRE R"] and states["SURGE"] and states["CABIN"] and states["INVERTER"] and not states["FIRE L"], "A wounded jet")
	jet.condition = 1.0
	jet.burning = false
	states = jet._states()
	for title in ["FIRE R", "SURGE", "CABIN", "INVERTER", "HOT L", "OIL L", "GEN L", "HYD 1", "FUEL LOW", "OVERLOAD"]:
		check(not states[title], "A sound jet: no " + title)
	jet.core = [95.0, 30.0]
	dash.picture.throttle = 1.0
	check(dash._lit("AB L") and not dash._lit("AB R") and dash._lit("ENGINE L") and not dash._lit("ENGINE R"), "One afterburner")
	jet.core = [95.0, 95.0]
	dash.picture.throttle = .5
	check(not dash._lit("AB L"), "And without")


# On its wheels the jet meets the air as its nose points, and a sound jet shows no alarm.
func check_runway(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var before := [game.plane.position, game.plane.speed, game.plane.yaw, game.effects.gear_down]
	game.runway.start(game.plane, false)
	game.effects.gear_down = true
	for i in 80:
		game.move_camera(.05)
	check(jet.carried and jet.wheels == 1 and dash._lit("NOSE WHEEL") == (game.plane.speed < 30), "The wheels hold the jet up")
	for speed in [0.0, 20.0, 55.0, 75.0]:
		game.plane.speed = speed
		for i in 40:
			game.move_camera(.05)
		var lit: Array = jet.faults.keys()
		check(absf(jet.alpha) < 4 and lit.is_empty(), "No alarm on the take-off roll at %d m/s: %.1f, %s" % [speed, jet.alpha, lit])
	game.runway.rolling = false
	game.plane.position = before[0]
	game.plane.speed = before[1]
	game.plane.yaw = before[2]
	game.effects.gear_down = before[3]
	for i in 40:
		game.move_camera(.05)


func check_levers(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var handle: Transform3D = dash.moving["Handle GEAR"].transform
	check(dash.wheels == 0 and jet.flaps == 0 and dash._lit("FLAPS UP") and dash._lit("GEAR UP"), "Clean")
	game.effects.gear_down = true
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and jet.flaps == jet.FLAPS and dash._lit("FLAPS DOWN") and not dash._lit("GEAR UP"), "Gear and flaps for the approach")
	check(not dash.moving["Handle GEAR"].transform.is_equal_approx(handle), "The gear handle moves")
	var arm: AABB = dash.moving["Handle GEAR"].mesh.get_aabb()
	var tip := Vector3(arm.get_center().x, arm.get_center().y, arm.end.z)
	check((dash.moving["Handle GEAR"].transform * tip).y < (handle * tip).y, "Down is down")
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var states := [true, true, false, true, true, true, true, true]
	dash.operate(states, 1, -1, 1)
	check(jet.braked and dash._lit("BRAKED"), "The parking brake lights its window")
	var held := {}
	for title in ["Switch RADAR", "Switch NVG", "Switch BRAKE"]:
		held[title] = dash.moving[title].transform
	states[3] = false
	states[4] = false
	states[7] = false
	dash.operate(states, 1, -1, 1)
	for title in held:
		check(not dash.moving[title].transform.is_equal_approx(held[title]), title + " moves")
	check(not jet.braked and not dash._lit("BRAKED"), "And the brake lets go")
	check(game.panel.switches.parts.size() == 8 and game.panel.switches.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")
	var range_: int = game.panel.switches.km
	game.panel.switches.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(game.panel.switches.km != range_, "The toggle beside the scope changes the range")
	# What hangs under the wings shows on the panel.
	var see = dash.picture
	var before: Array = see.weapons.duplicate()
	see.weapons.assign([{"name": "AIM-120", "carried": true, "count": 1}, {"name": "AIM-9X", "carried": false, "count": 0}, {"name": "GUN", "carried": true, "count": -1}])
	check([1, 2, 3, 4, 5, 6].map(func(place: int) -> bool: return dash._hangs(place)) == [true, false, true, true, false, false], "One long missile and the gun pods")
	see.weapons.assign(before)


func check_mirror(pit: Node3D) -> void:
	var crown: MeshInstance3D = pit.optics.get_node("Crown")
	check(crown.is_visible_in_tree() and crown.mesh is ArrayMesh and crown.mesh.get_faces().size() > 6, "One mirror, cut by the model")
	check(is_zero_approx(crown.material_override.get_shader_parameter("cut")), "Its frame is in the model")
	for title in ["Left", "Right"]:
		check(not pit.optics.get_node(title).visible, "And none at the side: " + title)
	var glass: MeshInstance3D = pit.optics.get_node("Left/Glass")
	pit.select_aircraft("Plain") # No model of its own: the common cockpit.
	check(not crown.visible and (glass.mesh as QuadMesh).size.is_equal_approx(pit.optics.GLASS) and pit.optics.get_node("Left").visible
		and glass.material_override.get_shader_parameter("cut") == 1.0, "The shared mirrors come back whole")


func check_start(pit: Node3D) -> void:
	pit.select_aircraft("Flagon")
	key(KEY_I)
	key(KEY_I)
	if not game.instruments:
		key(KEY_I)
	var scope = pit.dashboard.displays.screens[0]
	scope.page = Scope.SEEKER
	shift(KEY_6)
	var bank = pit.switches
	for step in 4:
		check(bank.cold and bank.pending() == step, "Start-up step %d" % (step + 1))
		for i in 120:
			game.move_camera(.05)
		if step < 3:
			check(bank.center(step).distance_to(Vector2(screen.size) * .5) < 300 or pit.reading, "The pilot looks at step %d: %s" % [step + 1, bank.center(step)])
		key(KEY_1 + step)
		var lent := false
		for i in 90:
			game.move_camera(.05)
			lent = lent or scope.page == Scope.SCAN
		check(lent == (step == 2), "The only display is lent to the engines alone, step %d" % (step + 1))
	check(not bank.cold and pit.panel.powered, "Ready to go")
	check(scope.page == Scope.SEEKER, "And has its page again")
