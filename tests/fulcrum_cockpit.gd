extends "res://tests/cockpit_systems.gd"
## The MiG-29 cockpit: round dials against their printed scales, the narrow sight and its
## repeater, the ЭКРАН, threat lights, annunciators, levers, three mirrors and a closed frame.
const Faces := preload("res://flight/cockpit/fulcrum_faces.gd")
const Station := preload("res://flight/cockpit/fulcrum.gd")
const Repeater := preload("res://flight/cockpit/fulcrum_pages/repeater.gd")
const Ekran := preload("res://flight/cockpit/fulcrum_pages/ekran.gd")
const Tubes := Station.Tubes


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
	game.effects.trim.airframe = "Fulcrum" # The model of the jet itself is optional.
	game.move_camera(0)
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The MiG-29 needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["Repeater", "Ekran", "Attitude", "Fuel", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree()
			and game.camera.is_position_in_frustum(dash.get_node(part).global_position), "In view: " + part)
	check(dash.moving.keys().all(func(title) -> bool: return not title.begins_with("Screen ")), "Every window of the model has its picture")
	check_dials(dash)
	check_fuel(dash)
	check_modes(dash)
	check_tubes(dash)
	check_ekran(dash)
	check_threats(dash)
	check_lights(dash)
	check_levers(dash)
	check_closed(dash)
	check_deck(dash)
	check_roll(dash)
	check_mirrors(pit)
	check_start(pit)
	check_frame()
	print("MiG-29 cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Degrees clockwise that a needle stands from the top of its dial.
func angle(dash: Node3D, title: String) -> float:
	var turned: Basis = dash._rest[title].basis.inverse() * dash.moving[title].transform.basis
	return fposmod(-rad_to_deg(turned.get_euler().y), 360)


func reads(dash: Node3D, title: String, degrees: float) -> void:
	var off := absf(wrapf(angle(dash, title) - degrees, -180, 180))
	check(off < .6, "%s stands at %.1f degrees, not %.1f" % [title, angle(dash, title), fposmod(degrees, 360)])


func check_dials(dash: Node3D) -> void:
	var see = dash.picture
	var panel = dash.faces.panel
	var jet: Station.Systems = see.systems
	see.speed = 1200 / 3.6
	see.indicated = see.speed
	see.position.y = 2750
	panel.climb = 50.0
	panel.clearance_ft = 60 / .3048
	panel.bank = 0.0
	jet.mach = 1.6
	jet.alpha = 15.0
	jet.load = 5.0
	jet.core = [70.0, 100.0]
	jet.egt = [400.0, 800.0]
	dash._dials(true)
	# Where the figures of fulcrum_front.py are printed.
	for item in [["SPEED", 55], ["ALTITUDE", 270], ["KILOMETRES", 33], ["CLIMB", 345], ["RADIO", 92], ["TRUE", 159], ["MACH", 92],
			["ALPHA", 276], ["LOAD", 86], ["RPM L", 267], ["RPM R", 360], ["HEAT L", 297.8], ["HEAT R", 403.4], ["TURN", 0], ["VOLTS", 41.7]]:
		reads(dash, item[0], item[1])
	panel.climb = -100.0
	dash._dials(false)
	reads(dash, "CLIMB", 165)
	reads(dash, "RADIO", -18)
	reads(dash, "VOLTS", -50)
	for title in ["SLIP", "HOUR", "MINUTE", "SECOND", "BRAKE L", "BRAKE R", "COMPASS"]:
		check(dash.moving.has(title), "Needle " + title)


func check_fuel(dash: Node3D) -> void:
	game.plane.speed = 150.0
	game.plane.throttle = .7
	for i in 60:
		game.move_camera(.05)
	var jet: Station.Systems = dash.picture.systems
	check(jet.fuel < jet.HELD and jet.fuel > jet.HELD - 200, "Fuel in kilograms: %s" % jet.fuel)
	check(jet.bars(0) > 270 and jet.bars(0) < 290, "Hydraulic pressure: %s" % jet.bars(0))
	check(jet.range_km() > 50 and jet.range_km() < 1990, "Range on this fuel: %s" % jet.range_km())
	var before := jet.fuel
	jet.fuel = jet.HELD * .7
	check(jet.empty("W") and not jet.empty("1"), "The wings run dry first")
	check(dash._lit("TANK W") and not dash._lit("TANK 1") and not dash._lit("TANK P"), "And their light burns")
	jet.fuel = 540.0
	check(jet._states()["FUEL LOW"] and jet.empty("3") and jet.range_km() == 0, "The last 550 kg")
	jet.fuel = before
	check(not jet._states()["FUEL LOW"], "Enough fuel")
	jet.wheels = 1.0
	jet.warn(true, false)
	check(not jet._states()["CRITICAL"], "The jet that stands on its wheels has no angle of attack to complain about")
	jet.wheels = 0.0
	check(jet._states()["CRITICAL"], "Low with the wheels up")
	jet.warn(false, false)
	jet.wheels = 1.0
	jet.speed = 0.0
	jet.rpm = 70.0
	check(jet.wedge() > 100, "The intakes are shut on the ground")
	jet.wheels = 0.0
	jet.speed = 300.0
	jet.mach = .9
	var slow := jet.wedge()
	jet.mach = 2.0
	check(slow < 10 and jet.wedge() > 60 and jet.wedge() < 100, "The wedges come down with the Mach number")


# The wheels carry the jet as it rolls, so it has the angle of its nose and nothing to warn of.
func check_roll(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	game.runway.start(game.plane, false)
	var most := 0.0
	var alarms := 0
	var steps := 0
	while game.runway.rolling and steps < 1200:
		game.runway.step(game.plane, 1 / 60.0, Vector3.UP if game.plane.speed > 72 else Vector3.ZERO, 1)
		game.move_camera(1 / 60.0)
		if game.runway.rolling:
			most = maxf(most, absf(jet.alpha - rad_to_deg(game.plane.pitch)))
			alarms += int(jet.lit("CRITICAL"))
		steps += 1
	check(steps < 1200 and game.plane.speed > 70, "The jet takes off")
	check(alarms == 0, "No alarm on the roll: %d frames" % alarms)
	check(most < 1, "The needle shows the angle of the nose, %.1f degrees off" % most)
	for i in 60:
		game.runway.step(game.plane, 1 / 60.0, Vector3.ZERO, 0)
		game.move_camera(1 / 60.0)
	check(jet.alpha > 5, "In the air the wings need their angle: %.1f" % jet.alpha)


func check_modes(dash: Node3D) -> void:
	var see = dash.picture
	var before := [see.nav.armed, see.weapon, see.gear, see.target]
	var foe = see.Contact.new()
	foe.place = see.position + Vector3(0, 0, -3000)
	foe.distance = 3000
	for item in [[true, "AIM-120", false, foe, "АТК", -58], [true, "AIM-9X", false, foe, "АТК", -20], [true, "AIM-120", false, null, "СНП", -58],
			[true, "AGM-65", false, foe, "ЗЕМЛЯ", -122], [false, "AIM-120", false, foe, "НАВ", -92], [false, "", true, null, "ПОС", -92]]:
		see.nav.armed = item[0]
		see.weapon = item[1]
		see.gear = item[2]
		see.target = item[3]
		check(Faces.Sight.mode(see) == item[4], "Mode of the sight " + item[4])
		dash.operate([true, true, true, false, true, false, false, false], 1, -1, 0)
		reads(dash, "Switch MODE", item[5])
		var pen := Station.Page.Look.Stroke.new()
		Faces.Sight.draw(pen, see, Vector2.ZERO, func(_way: Vector3) -> Vector2: return Vector2.ZERO)
		var room := Rect2(-230, -260, 460, 480)
		var out := 0
		for i in pen._lines.size():
			out += int(not room.has_point(pen._lines[i]))
		check(pen._lines.size() > 100 and out == 0, "%s: %d points of the symbols leave the glass" % [item[4], out])
	# The ring calls for the turn, and for a climb below the path.
	see.gear = true
	var goal := Faces.Sight.Page.goal(see)
	var place: Vector3 = see.position
	var climb = see.panel.climb
	see.panel.climb = 0.0
	see.heading = 0.0
	see.position = Vector3(goal.x - 200, 100, goal.y + 6000)
	var low := Faces.Sight.steer(see)
	see.position.y = 900
	var high := Faces.Sight.steer(see)
	check(low.x > 0 and low.x < 5 and low.y > high.y and high.y < -3, "Steering ring: %s, %s" % [low, high])
	see.position = place
	see.panel.climb = climb
	see.nav.armed = before[0]
	see.weapon = before[1]
	see.gear = before[2]
	see.target = before[3]
	var words: String = "".join(Ekran.FAULTS.map(func(fault) -> String: return "".join(fault[1])))
	for letter in "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ" + words.replace(" ", ""):
		check(Station.Page.Look.Stroke.GLYPHS.has(letter), "Letter " + letter)


func check_tubes(dash: Node3D) -> void:
	var screens: Array = dash.displays.screens
	check(screens.size() == 2 and screens[0].page == Repeater.MAP and screens[1].page == Ekran.STATE, "First pages")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	for side in 2:
		var face: Node3D = dash.get_node(dash.monitors[side])
		check(game.camera.is_position_in_frustum(face.global_position), "J brings it into view: " + dash.monitors[side])
		for page in screens[side].titles.size():
			check(screens[side].page == page, "Page %d" % page)
			game.move_camera(0)
			game.move_camera(0)
			check(screens[side]._video.visible == (side == 0 and page == Repeater.SIGHT), "Camera layer")
			check(screens[side]._chart.visible == (side == 0 and page == Repeater.MAP), "Map layer")
			check(game.panel.touch(game.camera, game.camera.unproject_position(face.global_position)), "It takes a click")
		check(screens[side].page == 0, "And comes round to the first page")
		check(dash.outline(game.camera, side).size() == 5, "Outline")
	key(KEY_J)
	for i in 30:
		game.move_camera(.05)
	screens[0].page = Repeater.SIGHT
	dash.displays._borrowed = Repeater.RADAR
	dash.displays.turn(0, 1)
	check(screens[0].page == Repeater.RADAR and dash.displays._borrowed == -1, "A click sends the seeker picture away")
	# The picture is as wide as the tube, but its symbols fit the height.
	screens[0].page = Repeater.SIGHT
	game.move_camera(0)
	var see = dash.picture
	var pod = dash.displays.pod
	var before = see.target
	var foe = see.Contact.new()
	for away in [900.0, 6000.0]:
		foe.place = see.position + see.frame * Vector3(0, 0, -away)
		see.target = foe
		pod.follow(see, func(_x: float, _z: float) -> float: return 0.0)
		var wide: float = 2 * pod.lens.position.distance_to(foe.place) * tan(deg_to_rad(pod.lens.fov) * .5)
		var jet: float = pod.SPAN / wide * screens[0]._video.size.x
		var box: float = pod.size_of_target() * screens[0].area.y
		check(is_equal_approx(jet, box), "The box has the size of a target %d m away: %.1f and %.1f" % [away, box, jet])
	see.target = before
	pod.suspend()
	screens[0].page = 0


func check_ekran(dash: Node3D) -> void:
	var ekran: Ekran = dash.displays.screens[1]
	var see = dash.picture
	var before := [see.warning, see.now]
	see.systems.faults.clear()
	see.warning = 0
	see.now = 0.0
	check(ekran.message() == ["ЭКРАН", "ГОДЕН"], "Nothing is wrong")
	see.systems.faults["FUEL LOW"] = 0.0
	check(ekran.message() == ["ОСТАЛОСЬ", "550 КГ"], "Little fuel")
	see.systems.faults["FIRE R"] = 0.0
	check(ekran.message() == ["ПОЖАР", "ПРАВ ДВИГ"], "Fire comes first")
	see.now = 1.7
	check(ekran.message() == ["ОСТАЛОСЬ", "550 КГ"], "The faults take turns")
	see.warning = 2
	check(ekran.message() == ["ПУСК", "РАКЕТЫ"], "A missile matters more")
	see.warning = before[0]
	see.now = before[1]
	see.systems.faults.clear()


func check_threats(dash: Node3D) -> void:
	var see = dash.picture
	var faces: Faces = dash.faces
	for item in [[5, 1], [-5, -1], [30, 2], [-50, -3], [90, 4], [170, 5], [-170, -5]]:
		check(Faces.sector(deg_to_rad(item[0])) == item[1], "Light for %d degrees" % item[0])
	var before: Array = see.contacts.duplicate()
	see.contacts.clear()
	for item in [[8000.0, true], [3000.0, false], [2000.0, false]]:
		var foe = see.Contact.new()
		foe.kind = see.HOSTILE
		foe.speed = 250.0
		foe.distance = item[0]
		foe.hunting = item[1]
		foe.bearing = 0.0
		foe.course = see.heading + (PI if item[0] > 2500 else 0.0) # The last one flies away.
		see.contacts.append(foe)
	var found := faces.hunters()
	check(found.size() == 2 and found[0].distance == 8000.0, "The fighter that hunts comes first, and one that leaves is quiet")
	see.contacts.assign(before)


func check_lights(dash: Node3D) -> void:
	var jet: Station.Systems = dash.picture.systems
	var faces: Faces = dash.faces
	game.move_camera(0)
	for title in ["ATTITUDE", "MARKER", "LOW", "TANK P", "TANK W", "TANK 3", "TANK 1", "REPEATER", "AP DAMPER", "AP LEVEL", "AP PATH", "WAYPOINT 1",
			"FIELD 1", "BEACON 1", "RETURN", "LANDING", "MODE 1", "APU", "INLET L", "INLET R", "NAV READY", "FLAPS UP", "FLAPS HALF", "FLAPS DOWN"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	check(dash.caution != null, "Master caution")
	var states := jet._states()
	for column in Faces.CAPTIONS:
		check(column.size() == 12, "Twelve rows of annunciators")
		for item in column:
			if item[1] == "R" and item[2] != "GEARBOX":
				check(states.has(item[2]), "Something lights " + item[0])
	jet.faults.clear()
	check(not faces.burns("FIRE R"), "No fire")
	jet.faults["FIRE R"] = 0.0
	dash.picture.now = 0.0
	dash._lights(true, 1)
	check(faces.burns("FIRE R") and not faces.burns("FIRE L") and dash.caution.emission_energy_multiplier > 5, "Fire calls for attention")
	jet.faults.clear()
	jet.condition = .2
	jet.burning = true
	states = jet._states()
	check(states["FIRE R"] and states["FCS"] and not states["FIRE L"] and faces.burns("DAMPER") and not dash._lit("AP DAMPER"), "A wounded jet")
	jet.condition = 1.0
	jet.burning = false
	jet.core = [95.0, 95.0]
	dash.picture.throttle = 1.0
	check(faces.burns("L WET") and faces.burns("R WET"), "Afterburner")
	dash.picture.throttle = .5
	check(not faces.burns("L WET"), "And without")
	jet.apu = 90.0
	jet.core = [0.0, 40.0]
	check(faces.burns("R START") and not faces.burns("L START") and dash._lit("APU"), "The right engine starts")
	jet.apu = 0.0
	dash.picture.nav.armed = true
	check(faces.burns("ARMED"), "Armed")
	dash.picture.nav.armed = false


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
	check(dash.wheels == 0 and jet.flaps == 0 and dash._lit("FLAPS UP"), "Clean")
	var lights: Transform3D = dash.moving["Switch LIGHTS"].transform
	game.effects.gear_down = true
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and jet.flaps == jet.FLAPS and dash._lit("FLAPS DOWN") and dash._lit("LANDING"), "Gear and flaps for the approach")
	check(not dash.moving["Switch LIGHTS"].transform.is_equal_approx(lights), "Landing lights with the gear")
	check(game.panel.switches.parts.size() == 8 and game.panel.switches.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")
	var range_: int = game.panel.switches.km
	game.panel.switches.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(game.panel.switches.km != range_, "The knob МСШТ works as a control")


func check_start(pit: Node3D) -> void:
	pit.select_aircraft("Fulcrum")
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
# Neither the rubber edge of the hood nor the inner corner on its right floats above the panel:
# what a pilot sees just below them is the cockpit. The points are those of fulcrum_front.py.
func check_deck(dash: Node3D) -> void:
	var edges := {
		"rubber edge": [[-430, 251, 625], [-359, 217, 631], [-293, 181, 637], [-246, 165, 640], [-208, 134, 645], [-173, 121, 647], [-126, 116, 648]],
		"inner corner": [[128, 122, 658], [125, 130, 748], [122, 150, 856]]}
	for title in edges:
		var line: Array = edges[title].map(func(p) -> Vector3: return Vector3(p[0], -p[1], -p[2]) * .001)
		var open := []
		for eye in [Vector3.ZERO, Vector3(-.04, .02, 0), Vector3(.04, .02, 0)]:
			var shell := drawn_from(dash, eye)
			for i in line.size() - 1:
				for step in 20:
					for drop in range(1, 25):
						var spot: Vector3 = line[i].lerp(line[i + 1], step / 20.0) + Vector3.DOWN * drop * .0005
						if shell.intersect_ray(eye, (spot - eye).normalized()).is_empty():
							open.append([eye, spot])
		check(open.is_empty(), "The world shows below the %s of the hood along %d lines, as from %s to %s" % ([title, open.size()] + (open[0] if open else [0, 0])))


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
		found.append_array(pose * mesh.mesh.get_faces())
	model.free()
	return found


func closed(faces: PackedVector3Array, way: Vector3) -> bool:
	for i in range(0, faces.size(), 3):
		# A face seen from behind is not drawn.
		if Plane(faces[i], faces[i + 1], faces[i + 2]).normal.dot(way) < 0 \
				and Geometry3D.ray_intersects_triangle(Vector3.ZERO, way, faces[i], faces[i + 1], faces[i + 2]) != null:
			return true
	return false


## Open air must not show at the feet of the bow, nor anywhere inside the edge of the panel.
func check_frame() -> void:
	var all := walls(preload("res://models/interior/fulcrum_canopy.glb").instantiate())
	all.append_array(walls(preload("res://models/interior/fulcrum_front.glb").instantiate()))
	all.append_array(walls(preload("res://models/interior/fulcrum_sides.glb").instantiate()))
	all.append_array(walls(preload("res://models/interior/fulcrum_seat.glb").instantiate())) # The floor is with it.
	var open: Array[Vector2] = []
	# Right and down, as seen from the eyes: below the hood, down to the floor, and out to the sills.
	for x in range(-100, 101, 5):
		for y in range(45, 125, 5):
			if y < 75 and absi(x) > 80:
				continue # The sills are there.
			if not closed(all, Vector3(x * .01, -y * .01, -1)):
				open.append(Vector2(x, y) * .01)
	check(open.is_empty(), "No gap below the hood: %d open spots, %s" % [open.size(), open.slice(0, 12)])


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
