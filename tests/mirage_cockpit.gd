extends "res://tests/cockpit_systems.gd"
## The Mirage 2000 cockpit: radar display, warning scope, head-up display, dials, green words,
## captions, lights, switches, one mirror on a round bow, and a closed frame.
const Systems := preload("res://flight/cockpit/mirage_systems.gd")
const Page := preload("res://flight/cockpit/mirage_page.gd")
const Scan := preload("res://flight/cockpit/mirage_pages/scan.gd")
const Air := preload("res://flight/cockpit/mirage_pages/air.gd")
const Serval := preload("res://flight/cockpit/mirage_pages/serval.gd")
const Faces := preload("res://flight/cockpit/mirage_faces.gd")
const Station := preload("res://flight/cockpit/mirage.gd")


func test() -> void:
	ahead = 56 # Its shield falls away to both sides.
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_6)
	key(KEY_ENTER)
	key(KEY_I)
	game.effects.trim.airframe = "Mirage" # The model of the jet itself is optional.
	game.runway.rolling = false # In the air.
	game.effects.gear_down = false
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The Mirage 2000 needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["RadarDisplay", "WarningScope", "Attitude", "Standby", "Freq", "Altitude", "Flow", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check(game.camera.is_position_in_frustum(pit.optics.get_node("Crown").global_position), "The mirror on the crown is in view")
	check_closed(dash)
	check_planes(dash)
	check_bow(dash)
	check_wall(dash)
	check_glasses(dash)
	check_dials(dash)
	check_fuel(dash)
	check_sight(dash)
	check_weapons(dash)
	check_pages(dash)
	check_radar(dash)
	check_lights(dash)
	check_captions(dash)
	check_runway(dash)
	check_levers(dash)
	check_mirrors(pit)
	check_start(pit)
	print("Mirage 2000 cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Degrees clockwise of a needle from where the model has it.
func angle(dash: Node3D, title: String) -> float:
	var turn: Basis = dash._rest[title].basis.inverse() * dash.moving[title].transform.basis
	return fposmod(rad_to_deg(-turn.get_euler().y), 360)


func near(a: float, b: float) -> bool:
	return absf(wrapf(a - b, -180, 180)) < 1


# The bow is a true circle: seen square to its plane, its inner edge keeps one distance from the middle, and
# no sky shows between its bands.
func check_bow(dash: Node3D) -> void:
	const LEAN_ := .14 # As in mirage_canopy.py: the bow leans forward by this much,
	const HUB := Vector3(0, -.3678, -.3611) # and this is the middle of its inner ring,
	const INNER := 422 # of this radius, mm.
	var up := Vector3(0, 1, -LEAN_).normalized()
	var shell := drawn_from(dash, Vector3.ZERO, 1000)
	for i in range(-70, 71, 2):
		var way := Vector3.RIGHT * sin(deg_to_rad(i)) + up * cos(deg_to_rad(i))
		var first := 0
		for mm in range(412, 500):
			var spot := HUB + way * mm * .001
			if shell.intersect_ray(Vector3.ZERO, spot.normalized()).is_empty():
				check(first == 0, "The sky shows through the bow at %d degrees, %d mm" % [i, mm])
			elif first == 0:
				first = mm
		if absi(i) >= 24 and (i < 20 or i > 46): # The mirror and the jack of the canopy hang over the rest.
			check(absi(first - INNER) < 4, "Its inner edge is a circle: %d mm at %d degrees" % [first, i])


# A solid wall closes the whole arch behind the seat, wherever the head looks from.
func check_wall(dash: Node3D) -> void:
	const RING := 449 # Inner edge of the rear ring as in mirage_seat.py, mm,
	const AXIS := -.356 # and the height of its middle.
	for eye: Vector3 in [Vector3.ZERO, Vector3(-.12, .1, -.05), Vector3(.12, .1, -.05)]:
		var shell := drawn_from(dash, eye, 1000)
		var open := 0
		for i in range(-90, 91, 5):
			for mm in range(0, RING, 16):
				var spot := Vector3(sin(deg_to_rad(i)) * mm * .001, AXIS + cos(deg_to_rad(i)) * mm * .001, .456)
				open += int(shell.intersect_ray(eye * 1000, (spot - eye).normalized()).is_empty())
		check(open == 0, "A wall closes the arch behind the seat: open at %d places seen from %s" % [open, eye])


# The live pictures lie on the glass of the model: what is around them must not cover a part of them.
func check_glasses(dash: Node3D) -> void:
	var shell := drawn_from(dash, Vector3.ZERO)
	for title in ["RadarDisplay", "Pca 1", "Pca 2", "Freq", "Flow", "Contents", "Tape G", "Tape D", "Altitude", "Distance"]:
		var glass: MeshInstance3D = dash.get_node(title)
		var half: Vector2 = (glass.mesh as QuadMesh).size * .5
		var hidden := 0
		for i in 9:
			for j in 9:
				var spot := glass.transform * Vector3((i - 4) / 4.0 * half.x * .9, (j - 4) / 4.0 * half.y * .86, 0)
				var hit := shell.intersect_ray(Vector3.ZERO, spot.normalized())
				hidden += int(hit.is_empty() or hit.position.length() < spot.length() - .012)
		check(hidden == 0, "Nothing covers %s: %d spots" % [title, hidden])


func check_dials(dash: Node3D) -> void:
	for item in [[Station.KNOTS, 100, 50], [Station.KNOTS, 400, 232], [Station.CLIMB, 0, 270], [Station.CLIMB, -4, 134]]:
		check(is_equal_approx(Faces.read(item[0], item[1]), item[2]), "Printed scale at %s" % [item[1]])
	game.plane.speed = 150.0
	game.plane.throttle = .7
	game.plane.yaw = -PI / 2 # East.
	for i in 80:
		game.move_camera(.05)
	var jet: Systems = dash.picture.systems
	var panel = game.panel.panel
	check(near(angle(dash, "SPEED"), Faces.read(Station.KNOTS, panel.speed_kt)), "The airspeed needle follows the jet")
	check(near(angle(dash, "SPEED") - angle(dash, "MACH"), Faces.read(Station.KNOTS, jet.mach * Station.SONIC)), "The Mach number stands under the needle")
	check(near(angle(dash, "ALTITUDE"), fposmod(panel.altitude_ft, 1000) * .36), "One turn per 1000 feet")
	check(near(angle(dash, "RPM"), 227 + jet.rpm * 2.42) and jet.rpm > 80 and jet.rpm < 100, "Engine speed: %s" % jet.rpm)
	check(near(angle(dash, "EGT"), 273 + jet.ftit * .192) and jet.ftit > 600 and jet.ftit < 900, "Turbine temperature: %s" % jet.ftit)
	check(near(angle(dash, "LOAD"), 210 + jet.load * 24), "Load")
	check(near(angle(dash, "HYDRAULIC 1"), 214 + 280 * .352) and near(angle(dash, "HYDRAULIC 2"), 146 - 280 * .352), "Both hydraulic circuits")
	var climbed: Vector3 = dash._rest["ALPHA"].affine_inverse() * dash.moving["ALPHA"].transform.origin
	check(climbed.is_equal_approx(Vector3(0, 0, -jet.alpha * Station.ALPHA_STEP)) and jet.alpha > 2 and jet.alpha < 8, "The mark of the angle of attack climbs: %s" % jet.alpha)
	var card: Basis = dash._rest["CARD"].basis.inverse() * dash.moving["CARD"].transform.basis
	check((card * Vector3.RIGHT).is_equal_approx(Vector3.FORWARD), "The compass card shows east when flying east")
	var home: Vector2 = dash.faces.station()
	var line: Vector2 = home - Vector2(dash.picture.position.x, dash.picture.position.z)
	check(home != Vector2.INF and near(angle(dash, "TACAN"), rad_to_deg(atan2(line.x, -line.y) - dash.picture.heading)), "The broad needle points at the runway")
	check(not dash.moving["FLAG"].visible, "No red flag while the beacon is heard")
	dash._dials(false)
	check(dash.moving["FLAG"].visible, "The red flag shows without power")
	# Acceleration drives the arrows of the head-up display.
	jet._seen = Vector2(10, 150)
	jet.pace = 0
	for i in 40:
		game.plane.speed += .3
		jet.step(game.plane, null, 10 + (i + 1) * .05, .05)
	check(absf(jet.pace - 6) < .4, "Six metres per second squared: %s" % jet.pace)
	game.plane.speed = 150.0


func check_fuel(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var held := jet.fuel
	check(held <= jet.INTERNAL and held > jet.INTERNAL - 200, "Fuel in kilograms: %s" % held)
	check(jet.side() == jet.SIDE_TANK and not jet.empty("RL") and not jet.empty("AV"), "Full tanks")
	jet.fuel = 1500.0
	check(jet.empty("RL") and jet.empty("V") and not jet.empty("AV") and jet.side() == 700, "The wings and the belly run dry first")
	jet.fuel = 900.0
	check(jet.empty("AV") and jet.side() == 450 and not jet._states()["BINGO"], "Then the nose; the tapes go down at the end")
	jet.fuel = 400.0
	check(jet._states()["BINGO"] and jet._states()["NIVEAU"], "Little fuel left")
	jet.fuel = held


func check_sight(dash: Node3D) -> void:
	var see = dash.picture
	var sheet: Faces = dash.faces
	# Level flight: the horizon and the marker lie on the glass, below the figures.
	var room := Faces.SIGHT.size * .5
	var nose: Vector2 = sheet._on_glass(Vector3.FORWARD)
	check(absf(nose.y - Faces.TOP) < 12, "The figures stand at the height of the nose: %s" % nose)
	var path: Vector2 = sheet._on_glass(see.path)
	check(absf(path.x) < 40 and path.y > Faces.TOP and path.y < room.y * .6, "The marker is on the glass: %s" % path)
	# A pixel of the plate covers the direction it was made for.
	var glass: Node3D = dash.get_node("CombinerHUD")
	for way: Vector3 in [Vector3(0, -.05, -1), Vector3(.06, -.12, -1)]:
		var at: Vector2 = sheet._on_glass(way.normalized()) / Faces.SCALE
		var spot: Vector3 = glass.transform * Vector3(at.x, -at.y, 0)
		check((spot - see.eye).normalized().distance_to(way.normalized()) < .001, "The symbols lie on the world: %s" % way)
	var gear := [see.gear, (see.systems as Systems).carried]
	see.gear = false
	check(sheet.mode() == ("POL" if see.nav.route.is_empty() else "RD"), "Mode of the armament panel in flight: %s" % sheet.mode())
	see.gear = true
	see.systems.carried = false
	check(sheet.mode() == "APP" and dash._lit("PCA S3") and not dash._lit("PCA S1"), "The key APP burns on the approach")
	see.systems.carried = true
	check(sheet.mode() != "APP", "And not on the runway")
	see.gear = gear[0]
	see.systems.carried = gear[1]


# The armament panel names what the jet carries; the key below the chosen one is lit.
func check_weapons(dash: Node3D) -> void:
	var cannon = game.cannon
	var sheet: Faces = dash.faces
	cannon.reset("Mirage", true)
	for row in [[cannon.Weapon.SAFE, "", "00"], [cannon.Weapon.GUN, "CAN", "00"], [cannon.Weapon.SHORT, "MAG", "--"], [cannon.Weapon.LONG, "MIC", "--"], [cannon.Weapon.MAVERICK, "AGM", "--"]]:
		cannon.mode = row[0]
		game.move_camera(.05)
		check(sheet.stores() == ["CAN", "MAG", "MIC", "AGM"], "Four words on the armament panel: %s" % [sheet.stores()])
		check(sheet.chosen() == row[1] and sheet.left() == row[2], "The sight names the weapon: %s, %s left" % [sheet.chosen(), sheet.left()])
		for i in 4:
			check(dash._lit("PCA P%d" % (i + 1)) == (row[1] == sheet.stores()[i]), "Only the key of %s is lit" % row[1])
		check(dash._lit("PPA MIS") == (row[0] > cannon.Weapon.GUN), "MIS burns with a missile")
	# In the campaign the jet runs out of them, and brings other bombs.
	cannon.stock = {cannon.Weapon.SHORT: 0, cannon.Weapon.LONG: 2, cannon.Weapon.MAVERICK: 4}
	cannon.carry(cannon.Missiles.Profile.new("GBU24", "GBU-24", 6, .15, []))
	game.move_camera(.05)
	check(sheet.stores() == ["CAN", "", "MIC", "GBU"] and sheet.chosen() == "GBU" and sheet.left() == "04", "What is left: %s" % [sheet.stores()])
	# In a duel it has nothing against the ground.
	cannon.stock = {cannon.Weapon.SHORT: 2, cannon.Weapon.LONG: 2}
	game.move_camera(.05)
	check(sheet.stores() == ["CAN", "MAG", "MIC", ""] and sheet.chosen() == "" and sheet.left() == "00", "Nothing to choose: %s %s" % [sheet.chosen(), sheet.left()])
	check(not dash._lit("PCA P4") and not dash._lit("PPA MIS"), "No key without a word")
	for title in ["PCA P1", "PCA P4", "PPA MIS"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	cannon.reset("Mirage", false)
	game.move_camera(.05)


func check_pages(dash: Node3D) -> void:
	var radar = dash.displays.screens[0]
	var scope = dash.displays.screens[1]
	check(radar.page == Page.RDR and scope.page == Serval.PRIORITY, "Radar and warning receiver")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for part in ["RadarDisplay", "WarningScope", "Pca 1", "Contents", "Freq"]:
		check(game.camera.is_position_in_frustum(dash.get_node(part).global_position), "J brings the whole panel into view: " + part)
	for side in 2:
		var glass: Node3D = dash.get_node(dash.monitors[side])
		var page = dash.displays.screens[side]
		var first: int = page.page
		for i in page.titles.size():
			check(game.panel.touch(game.camera, game.camera.unproject_position(glass.global_position)), "The glass takes clicks")
			check(page.page == (first + i + 1) % page.titles.size(), "Next page: %s" % page.titles[page.page])
			game.move_camera(0)
			if side == 0:
				check(page._fan.visible == (page.page == Page.SOL and dash.picture.nav.radar), "Echoes of the ground on their own page")
	key(KEY_J)
	key(KEY_MINUS)
	check(radar.page == Page.SIT, "- turns the radar display")
	key(KEY_EQUAL)
	check(scope.page == Serval.OPEN, "= turns the receiver")
	radar.page = Page.RDR
	scope.page = Serval.PRIORITY
	for side in 2:
		check(dash.outline(game.camera, side).size() == 5, "Outline of display %d" % side)


func check_radar(dash: Node3D) -> void:
	var see = dash.picture
	var here := Vector2(see.position.x, see.position.z)
	var ahead: Vector2 = Vector2.UP.rotated(see.heading) * see.nav.km * 500
	check(Scan.place(here + ahead, see).distance_to(Scan.APEX + Vector2(0, -Scan.RADIUS * .5)) < 1, "What lies ahead stands above the jet")
	check(Scan.place(here - ahead, see) == Vector2.INF and Scan.place(here + ahead * 2.1, see) == Vector2.INF, "Nothing from behind or beyond the range")
	check(Air.antenna(0) == -1 and is_equal_approx(Air.antenna(Air.PERIOD), 1) and is_equal_approx(Air.antenna(Air.PERIOD * 2), -1), "The antenna goes and comes back")
	check(Air.since(1, Air.PERIOD) < .001 and absf(Air.since(0, Air.PERIOD) - Air.PERIOD * .5) < .001, "Age of a return")
	var before: Array = see.contacts.duplicate()
	see.contacts.clear()
	check(Air.tracked(see) == null, "Nobody to follow")
	for item in [[see.TRAFFIC, .1], [see.HOSTILE, .6], [see.ALLY, .05], [see.HOSTILE, .4], [see.HOSTILE, 1.4]]:
		var contact = see.Contact.new()
		contact.kind = item[0]
		contact.distance = item[1] * see.nav.km * 1000
		contact.place = see.position + Vector3(sin(see.heading), 0, -cos(see.heading)) * contact.distance
		contact.speed = 200.0
		see.contacts.append(contact)
	check(Air.tracked(see) == see.contacts[3], "The cross follows the nearest fighter in range")
	see.contacts.resize(1)
	check(Air.tracked(see) == see.contacts[0], "Or other traffic")
	see.contacts.assign(before)
	see.nav.radar = false
	dash.displays.screens[0].page = Page.SOL
	dash.displays.screens[0].refresh()
	check(not dash.displays.screens[0]._fan.visible, "No echoes on standby")
	see.nav.radar = true
	dash.displays.screens[0].page = Page.RDR


func check_lights(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	game.move_camera(0)
	for title in ["PANNE", "PC", "DEMAR", "FEU SEC", "FEU PC", "AP PA", "AP ALT", "PCA S1", "PCA S5", "CM D2M", "TANK AV", "TANK RL", "TANK V", "LL IR", "ALPHA"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	check(dash.caution != null, "Master caution")
	var fire: StandardMaterial3D = dash.lamps["FEU SEC"][0]
	jet.faults.clear()
	dash.picture.now = 0.0
	dash._lights(true, 1)
	var dark := fire.emission_energy_multiplier
	check(dash.lamps["PANNE"][0].emission_energy_multiplier < 1, "No red light without a fault")
	jet.burning = true
	jet.faults["FEU"] = 0.0
	jet.faults["RPM"] = 0.0
	dash._lights(true, 1)
	check(fire.emission_energy_multiplier > dark * 20 and dash.caution.emission_energy_multiplier > 5, "The fire light burns and calls for attention")
	check(jet.grave() and dash.lamps["PANNE"][0].emission_energy_multiplier > 5, "The red half of the PANNE key as well")
	jet.burning = false
	jet.faults.clear()
	jet.faults["BINGO"] = 0.0
	check(not jet.grave(), "Amber captions leave it dark")
	jet.faults.clear()
	jet.rpm = 99.0
	check(jet.reheat(1.0) and not jet.reheat(.7), "PC burns with the reheat")
	jet.stick = Vector2(.5, 0)
	jet.held = 5.0
	jet.step(game.plane, null, dash.picture.now, .02)
	check(jet.held == 0 and not dash._lit("AP PA"), "The autopilot lets go when a hand moves the stick")
	jet.stick = Vector2.ZERO
	for i in 80:
		jet.step(game.plane, null, dash.picture.now, .02)
	check(dash._lit("AP PA"), "And holds the jet again after a while")


func check_captions(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var words := {}
	for column: Array in Faces.CAPTIONS:
		for caption: String in column:
			words[caption] = true
	var states := jet._states()
	for title: String in states:
		check(words.has(title) or title in ["FEU", "SINK"], "A caption for " + title)
	for title in jet.GRAVE:
		check(words.has(title) or title == "SINK", "Red glass for " + title)
	var lit := states.keys().filter(func(title: String) -> bool: return states[title])
	check(lit.is_empty(), "A sound jet in flight has no caption: %s" % [lit])
	jet.condition = .4
	states = jet._states()
	check(states["DOM"] and states["PA"] and states["CALC"] and not states["DSV"], "A wounded jet")
	jet.condition = 1.0
	jet.faults["DOM"] = 0.0
	check(dash.faces.alight("DOM") and not dash.faces.alight("CC"), "One caption at the knee")
	jet.faults.clear()
	dash.faces.testing = true
	check(dash.faces.alight("CC"), "All of them in the test")
	dash.faces.testing = false


# On its wheels the jet meets the air as its nose points, and a sound jet shows no alarm.
func check_runway(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var before := [game.plane.position, game.plane.speed, game.plane.yaw, game.effects.gear_down]
	game.runway.start(game.plane, false)
	game.effects.gear_down = true
	for i in 80:
		game.move_camera(.05)
	check(jet.carried and jet.wheels == 1, "The wheels hold the jet up")
	for speed in [0.0, 20.0, 55.0, 75.0]:
		game.plane.speed = speed
		for i in 40:
			game.move_camera(.05)
		check(absf(jet.alpha) < 4 and not jet.grave(), "No alarm on the take-off roll at %d m/s: %.1f, %s" % [speed, jet.alpha, jet.faults.keys()])
	game.runway.rolling = false
	game.plane.position = before[0]
	game.plane.speed = before[1]
	game.plane.yaw = before[2]
	game.effects.gear_down = before[3]
	for i in 40:
		game.move_camera(.05)


func check_levers(dash: Node3D) -> void:
	var held := {}
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	for title in ["Handle GEAR", "Switch LIGHTS"]:
		held[title] = dash.moving[title].transform
	check(dash.wheels == 0, "Clean")
	game.effects.gear_down = true
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1, "Gear down for the approach")
	for title in held:
		check(not dash.moving[title].transform.is_equal_approx(held[title]), title + " moves")
	var arm: AABB = dash.moving["Handle GEAR"].mesh.get_aabb()
	var tip := Vector3(arm.get_center().x, arm.get_center().y, arm.end.z)
	check((dash.moving["Handle GEAR"].transform * tip).y < (held["Handle GEAR"] * tip).y, "Down is down")
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var knob: Transform3D = dash.moving["Switch RADAR"].transform
	var states := [true, true, false, true, true, true, true, true]
	dash.operate(states, 1, -1, 1)
	knob = dash.moving["Switch RADAR"].transform
	var goggles: Transform3D = dash.moving["Switch NVG"].transform
	check((dash.picture.systems as Systems).braked, "The parking brake lights its caption")
	states[3] = false
	states[4] = false
	states[7] = false
	dash.operate(states, 1, -1, 1)
	check(not dash.moving["Switch RADAR"].transform.is_equal_approx(knob) and not dash.moving["Switch NVG"].transform.is_equal_approx(goggles),
		"Radar knob and night vision switch move")
	check(not (dash.picture.systems as Systems).braked, "And the brake lets go")
	check(game.panel.switches.parts.size() == 8 and game.panel.switches.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")
	var range_: int = game.panel.switches.km
	game.panel.switches.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(game.panel.switches.km != range_, "The toggle beside the display changes the range")


func check_mirrors(pit: Node3D) -> void:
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
	pit.select_aircraft("Mirage")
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
