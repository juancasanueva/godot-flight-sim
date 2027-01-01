extends "res://tests/cockpit_systems.gd"
## The MiG-21bis cockpit: radar scope, gunsight with its net, dials, lamps for the stores, warning
## receiver, switches, a round bow, and a closed shell. It has no mirrors.
const Systems := preload("res://flight/cockpit/fishbed_systems.gd")
const Faces := preload("res://flight/cockpit/fishbed_faces.gd")
const Scope := preload("res://flight/cockpit/fishbed_page.gd")
const Search := preload("res://flight/cockpit/fishbed_pages/search.gd")
const Station := preload("res://flight/cockpit/fishbed.gd")
const Stores := preload("res://flight/airframe/fishbed_stores.gd")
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
	game.effects.trim.airframe = "Fishbed" # The model of the jet itself is optional.
	game.runway.rolling = false # In the air.
	game.effects.gear_down = false
	game.move_camera(0)
	game.move_camera(0) # With the lens of this cockpit.
	var pit = game.panel
	var dash = pit.dashboard
	if not dash is Station:
		push_error("The MiG-21bis needs its modelled cockpit")
		quit(1)
		return
	check(not pit.switches.visible and not pit.lights.is_visible_in_tree(), "No arcade overlays")
	for part in ["RadarScope", "Attitude", "CombinerHUD"]:
		check(dash.get_node(part).is_visible_in_tree(), "Mounted: " + part)
	check_framing(dash)
	check_mirrors(pit)
	check_closed(dash)
	check_planes(dash)
	check_bow(dash)
	check_corners(dash)
	check_stall_lamps(dash)
	check_wall(dash)
	check_glasses(dash)
	check_sight(dash)
	check_scope(dash)
	check_radar(dash)
	check_gun(dash)
	check_fuel(dash)
	check_receiver(dash)
	check_stores(dash)
	check_lights(dash)
	check_runway(dash)
	check_levers(dash)
	check_dials(dash)
	check_next(pit)
	check_start(pit)
	print("MiG-21bis cockpit: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Degrees clockwise of a needle from where the model has it.
func angle(dash: Node3D, title: String) -> float:
	var turn: Basis = dash._rest[title].basis.inverse() * dash.moving[title].transform.basis
	return fposmod(-rad_to_deg(turn.get_euler().y), 360)


func reads(dash: Node3D, title: String, degrees: float) -> void:
	var off := absf(wrapf(angle(dash, title) - degrees, -180, 180))
	check(off < .6, "%s stands at %.1f degrees, not %.1f" % [title, angle(dash, title), fposmod(degrees, 360)])


# The view ahead, as the pilot who flies it chose it: the whole round of the bow, and the sight and the
# upper dials large enough to read.
func check_framing(dash: Node3D) -> void:
	var middle := Vector2(screen.size) * .5
	var spots := {-1: [], 1: []}
	for part: MeshInstance3D in dash.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count() if part.mesh else 0:
			if part.get_active_material(i) in dash.lamps["STALL"]:
				for point: Vector3 in part.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
					var spot: Vector3 = part.global_transform * point
					spots[signi(roundi((dash.global_transform.affine_inverse() * spot).x * 1000))].append(game.camera.unproject_position(spot))
	for side: int in spots:
		var place: Vector2 = spots[side].reduce(func(sum: Vector2, at: Vector2) -> Vector2: return sum + at, Vector2.ZERO) / spots[side].size() - middle
		place /= screen.size.y
		check(absf(place.x * side - .221) < .006 and absf(place.y + .051) < .01, "The stall lamp at side %d stands at %s of the height" % [side, place])
	check(game.camera.is_position_in_frustum(dash.get_node("CombinerHUD").global_position), "The sight is in view")


# No mirror anywhere, and nothing but sky through the roof of the hood.
func check_mirrors(pit: Node3D) -> void:
	for part in ["Left", "Right", "Crown"]:
		check(not pit.optics.get_node(part).is_visible_in_tree(), "No mirror: " + part)
	check(not pit.optics.mirrors_enabled, "No picture of what is behind")
	var shell := drawn_from(pit.dashboard, Vector3.ZERO, 1000)
	for across in range(-25, 26, 5):
		for up in range(36, 75, 3):
			var hit := shell.intersect_ray(Vector3.ZERO, Vector3(across, up, -100).normalized())
			check(hit.is_empty(), "The roof is clear at %d, %d: %s" % [across, up, hit.get("position")])


# The bow is a true circle: its inner edge keeps one distance from the middle, and no sky shows between
# its bands, out to the rubber of the hood.
func check_bow(dash: Node3D) -> void:
	const HUB := Vector3(0, -225, -433) # As in fishbed_shape.py, seen from the eyes: the middle of its inner edge, mm,
	const REACH := 300 # which has this radius.
	const EDGE := 345 # Inside the rubber.
	for eye: Vector3 in [Vector3.ZERO, Vector3(-50, 30, -20), Vector3(50, 30, -20)]:
		var shell := drawn_from(dash, eye * .001, 1000)
		for i in range(-88, 89, 4):
			var way := Vector3(sin(deg_to_rad(i)), cos(deg_to_rad(i)), 0)
			var first := 0
			for mm in range(REACH - 12, EDGE):
				var spot := HUB + way * mm
				var hit := shell.intersect_ray(eye, (spot - eye).normalized())
				if first and hit.is_empty():
					check(false, "The sky shows through the bow at %d degrees, %d mm" % [i, mm])
				if first == 0 and not hit.is_empty() and hit.position.distance_to(spot) < 4:
					first = mm
			if eye == Vector3.ZERO and absi(i) >= 12: # The catch of the hood covers the crown.
				# The rubber of the quarter windows reaches a little past it.
				check(first > REACH - 10 and first < REACH + 5, "Its inner edge is a circle: %d mm at %d degrees" % [first, i])


# The side windows turn with a round corner outside the upper boards and go on behind them: the frame
# leaves all of both boards free.
func check_corners(dash: Node3D) -> void:
	const NEAREST := 610 # What belongs to a board reaches no nearer to the eyes, mm ahead.
	var shell := drawn_from(dash, Vector3.ZERO, 1000)
	for side: int in [-1, 1]:
		for x in range(140, 334, 12):
			for y in range(206, 274, 12):
				var hit := shell.intersect_ray(Vector3.ZERO, Vector3(x * side, -y, -680).normalized())
				check(not hit.is_empty() and -hit.position.z > NEAREST, "The upper board is free at %d, %d mm: %s" % [x * side, y, hit.get("position")])
		for spot: Array in [[.55, .35, false], [.56, .30, false], [.60, .376, true], [.545, .40, true], [.63, .35, true]]:
			var hit := shell.intersect_ray(Vector3.ZERO, Vector3(spot[0] * side, -spot[1], -1).normalized())
			check(hit.is_empty() != spot[2], "%s at the corner of the side window: %.3f, %.3f" % ["Frame" if spot[2] else "Sky", spot[0] * side, spot[1]])


# The red lamps of the angle of attack stand on the frame at both sides of the windscreen: nothing covers
# any part of their glass, wherever the head is.
func check_stall_lamps(dash: Node3D) -> void:
	var glasses := {-1: PackedVector3Array(), 1: PackedVector3Array()}
	for part: MeshInstance3D in dash.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count() if part.mesh else 0:
			if not part.get_active_material(i) in dash.lamps["STALL"]:
				continue
			var sheet := part.mesh.surface_get_arrays(i)
			var points: PackedVector3Array = sheet[Mesh.ARRAY_VERTEX]
			for index: int in sheet[Mesh.ARRAY_INDEX]:
				var spot: Vector3 = dash.global_transform.affine_inverse() * part.global_transform * points[index]
				glasses[signi(roundi(spot.x * 1000))].append(spot)
	for side: int in glasses:
		var glass: PackedVector3Array = glasses[side]
		check(glass.size() > 0, "A red lamp beside the windscreen, side %d" % side)
		for eye: Vector3 in [Vector3.ZERO, Vector3(-.1, .03, -.05), Vector3(.1, .03, -.05), Vector3(0, -.05, .05)]:
			var shell := drawn_from(dash, eye, 1000)
			var seen := 0
			var hidden := 0
			for i in range(0, glass.size(), 3):
				var face := (glass[i + 2] - glass[i]).cross(glass[i + 1] - glass[i])
				if face.normalized().dot((eye - glass[i]).normalized()) < .5: # Its sides.
					continue
				for a in range(1, 8):
					for b in range(1, 8 - a):
						var spot := glass[i] + (glass[i + 1] - glass[i]) * a / 8.0 + (glass[i + 2] - glass[i]) * b / 8.0
						var hit := shell.intersect_ray(eye * 1000, (spot - eye).normalized())
						var free: bool = not hit.is_empty() and (hit.position - eye * 1000).length() > (spot - eye).length() * 1000 - 1
						seen += int(free)
						hidden += int(not free)
			check(seen > 0 and hidden == 0, "The lamp at side %d is free seen from %s: %d of %d spots hidden" % [side, eye, hidden, seen + hidden])
	var jet: Systems = dash.picture.systems
	var before := [jet.alpha, jet.carried, jet.faults.duplicate(), dash.picture.now]
	for angle in [20.0, 27.0]: # Degrees at which the wing flies and at which it is about to stall.
		jet.alpha = angle
		jet.carried = false
		jet.faults.clear()
		dash.picture.now = 0.0
		if jet._states()["STALL"]:
			jet.faults["STALL"] = 0.0
		dash._lights(true, 1)
		for bulb: StandardMaterial3D in dash.lamps["STALL"]:
			check((bulb.emission_energy_multiplier > 5) == (angle > 25), "The lamps at %d degrees: %.2f" % [angle, bulb.emission_energy_multiplier])
	jet.alpha = before[0]
	jet.carried = before[1]
	jet.faults = before[2]
	dash.picture.now = before[3]


# A solid wall closes the arch behind the seat, wherever the head looks from.
func check_wall(dash: Node3D) -> void:
	const RING := 325 # Inside the arch of fishbed_shape.py, mm,
	const AXIS := -.205 # and the height of its middle.
	for eye: Vector3 in [Vector3.ZERO, Vector3(-.12, .05, -.05), Vector3(.12, .05, -.05)]:
		var shell := drawn_from(dash, eye, 1000)
		var open := []
		for i in range(-90, 91, 5):
			for mm in range(0, RING, 14):
				var spot := Vector3(sin(deg_to_rad(i)) * mm * .001, AXIS + cos(deg_to_rad(i)) * mm * .001, .500)
				if shell.intersect_ray(eye * 1000, (spot - eye).normalized()).is_empty():
					open.append(spot)
		for down in range(205, 300, 6): # And below its middle down to the sills.
			for across in range(-325, 326, 13):
				var spot := Vector3(across, -down, 500) * .001
				if shell.intersect_ray(eye * 1000, (spot - eye).normalized()).is_empty():
					open.append(spot)
		check(open.is_empty(), "A wall closes the arch behind the seat: open at %d places seen from %s, as at %s" % [open.size(), eye, open[0] if open else null])


# The live pictures lie on the glass of the model: what is around them must not cover a part of them.
func check_glasses(dash: Node3D) -> void:
	var shell := drawn_from(dash, Vector3.ZERO)
	for title in ["RadarScope", "Distance"]: # A round mask lies over the tape of the horizon.
		var glass: MeshInstance3D = dash.get_node(title)
		var half: Vector2 = (glass.mesh as QuadMesh).size * .5
		var hidden := 0
		for i in 9:
			for j in 9:
				var at := Vector2(i - 4, j - 4) / 4.0
				if title == "RadarScope" and at.length() > .9: # Its tube is round.
					continue
				var spot := glass.transform * Vector3(at.x * half.x * .9, at.y * half.y * .84, 0)
				var hit := shell.intersect_ray(Vector3.ZERO, spot.normalized())
				hidden += int(hit.is_empty() or hit.position.length() < spot.length() - .012)
		check(hidden == 0, "Nothing covers %s: %d spots" % [title, hidden])
	# The tape stands in front of the black plate of its instrument; needles hang some millimetres before it.
	var tape: MeshInstance3D = dash.get_node("Attitude")
	for down in [-.024, -.012, .012, .024]:
		for across in [-.012, .012]:
			var spot := tape.transform * Vector3(across, down, 0)
			var hit := shell.intersect_ray(spot.normalized() * (spot.length() - .0025), spot.normalized())
			check(hit.is_empty() or hit.position.length() > spot.length() - .0004,
				"The plate covers the tape of the horizon at %s: %s" % [spot, hit.get("position")])


# Where the figures of fishbed_front.py are printed.
func check_dials(dash: Node3D) -> void:
	var see = dash.picture
	var panel = dash.faces.panel
	var jet: Systems = see.systems
	see.speed = 900 / 3.6
	see.indicated = see.speed
	see.position.y = 2750
	panel.climb = 50.0
	panel.clearance_ft = 200 / .3048
	panel.bank = .3
	jet.mach = 1.8
	jet.load = 4.0
	jet.alpha = 10.0
	jet.fan = 80.0
	jet.rpm = 100.0
	jet.ftit = 600.0
	jet.fuel = 2000.0
	jet.outside = 0.0
	jet.oil = 3.0
	jet.hydraulic = [210.0, 150.0]
	jet.braked = true
	jet.carried = true
	dash._dials(true)
	for item in [["SPEED", 324], ["ALTITUDE", 270], ["KILOMETRES", 33], ["CLIMB", 358], ["RADIO", 410], ["BUG", 338], ["MACH", 180], ["GFORCE", 443],
			["ALPHA", 262], ["RPM 1", 290], ["RPM 2", 352], ["HEAT", 338], ["FUEL", 305], ["HYDRAULIC 1", 117], ["HYDRAULIC 2", 315], ["OIL", 328],
			["CONE", 337.1], ["GEARING", 420], ["BUS", 411.6], ["BRAKE L", 274.6], ["BRAKE R", 85.4], ["BRAKES", 60], ["OXYGEN", 63.4], ["AIR", -41],
			["RESERVE", 47], ["FEED", -86], ["SUIT", -13.5]]:
		reads(dash, item[0], item[1])
	var wings: Basis = dash._rest["BANK"].basis.inverse() * dash.moving["BANK"].transform.basis
	check(is_equal_approx(wings.get_euler().y, .3), "The aircraft on the horizon leans with the jet: %s" % wings.get_euler())
	jet.braked = false
	panel.climb = -50.0
	dash._dials(false)
	reads(dash, "CLIMB", 182)
	reads(dash, "FUEL", 205)
	reads(dash, "BUS", 238)
	reads(dash, "BRAKE L", 190)
	reads(dash, "TURN", 0)
	reads(dash, "BRAKES", -120)
	panel.bank = 0.0
	see.heading = PI / 2
	dash._steer(true)
	var card: Basis = dash._rest["CARD"].basis.inverse() * dash.moving["CARD"].transform.basis
	check((card * Vector3.RIGHT).is_equal_approx(Vector3.FORWARD), "The card shows east when flying east")
	var goal: Vector2 = Faces.Sight.Page.goal(see)
	var line := goal - Vector2(see.position.x, see.position.z)
	if goal != Vector2.INF:
		reads(dash, "ROUTE", rad_to_deg(atan2(line.x, -line.y)) - 90)
	# The bar hangs from above: a destination at the right puts its lower end at the right.
	var way: Vector2 = Faces.Sight.steer(see)
	if way != Vector2.INF and absf(way.x) > 1:
		var tip: Vector3 = dash.moving["COURSE"].transform * Vector3(0, 0, .09) - dash._rest["COURSE"] * Vector3(0, 0, .09)
		check(signf(tip.x) == signf(way.x), "The bar shows which way to turn: %s for %s" % [tip, way])
	for title in ["SLIP", "BALL", "HOUR", "MINUTE", "SECOND", "PEAK", "CABIN", "AMPERE", "DISTANCE", "SIGHT"]:
		check(dash.moving.has(title), "Needle " + title)


func check_fuel(dash: Node3D) -> void:
	game.plane.speed = 150.0
	game.plane.throttle = .7
	for i in 60:
		game.move_camera(.05)
	var jet: Systems = dash.picture.systems
	check(jet.fuel <= jet.INTERNAL and jet.fuel > jet.INTERNAL - 300, "Fuel in litres: %s" % jet.fuel)
	check(jet.hydraulic[0] > 190 and jet.hydraulic[0] < 215, "Hydraulic pressure: %s" % jet.hydraulic[0])
	var before := [jet.fuel, jet.hung, jet.outside]
	jet.fuel = 1500.0
	jet.hang(0)
	jet.step(game.plane, null, jet._clock + 1, 1)
	check(jet.fuel < 1500, "The engine drinks from the tanks inside")
	var left := jet.fuel
	jet.hang(490)
	check(jet.outside == 490 and not dash._lit("EXTERNAL"), "A tank hangs below, full")
	jet.step(game.plane, null, jet._clock + 1, 1)
	check(jet.outside < 490 and is_equal_approx(jet.fuel, left), "And is used first")
	jet.outside = 0.0
	check(dash._lit("EXTERNAL"), "Until its lamp says that it is empty")
	jet.fuel = jet.INTERNAL * .5
	check(dash._lit("GROUP 1") and not dash._lit("GROUP 3"), "The first group of tanks runs dry first")
	jet.fuel = 440.0
	check(jet._states()["FUEL LOW"] and dash._lit("GROUP 3"), "The last 450 litres")
	jet.fuel = before[0]
	jet.hung = before[1]
	jet.outside = before[2]
	check(not jet._states()["FUEL LOW"], "Enough fuel")


func check_sight(dash: Node3D) -> void:
	var see = dash.picture
	var before := [see.nav.armed, see.weapon, see.target]
	for item in [[true, "AIM-120", 0], [true, "GUN", 0], [true, "AGM-65", Faces.GROUND_ANGLE], [false, "AGM-65", 0]]:
		see.nav.armed = item[0]
		see.weapon = item[1]
		check(Faces.depression(see) == item[2], "The dot for %s lies %d thousandths low" % [item[1], Faces.depression(see)])
	see.weapon = "GUN"
	see.target = see.Contact.new()
	see.target.distance = 600.0
	check(is_equal_approx(Faces.ring(see), 10) and Faces.ring(see) < Faces.RING, "The ring fits a fighter at 600 m: %s" % Faces.ring(see))
	see.target.distance = 200.0
	check(is_equal_approx(Faces.ring(see), 30), "And grows as it comes near")
	see.nav.armed = before[0]
	see.weapon = before[1]
	see.target = before[2]
	# The whole net stays on the glass when the pilot looks along the nose.
	var room := Faces.SIGHT.size * .5
	var at: Vector2 = dash.faces._on_glass(Vector3.FORWARD)
	for spot: Vector2 in [Vector2(0, -38), Vector2(0, 100), Vector2(-63, 0), Vector2(63, 0), Vector2(-79, 79), Vector2(79, 79)]:
		var pixel := at + spot * Faces.MIL
		check(absf(pixel.x) < room.x and absf(pixel.y) < room.y, "The net fits on the plate: %s" % spot)
	# And the sight itself does not cover it.
	var shell := drawn_from(dash, Vector3.ZERO)
	var covered := 0
	for down in range(-30, 100, 5):
		var hit := shell.intersect_ray(Vector3.ZERO, Vector3(0, -down * .001, -1).normalized())
		covered += int(not hit.is_empty() and hit.position.length() < .55)
	check(covered == 0, "Nothing stands before the net: %d spots" % covered)
	# A pixel of the plate covers the direction it was made for.
	var glass: Node3D = dash.get_node("CombinerHUD")
	for way: Vector3 in [Vector3(0, -.03, -1), Vector3(.04, .03, -1)]:
		var mark: Vector2 = dash.faces._on_glass(way.normalized()) / FINE
		var spot: Vector3 = glass.transform * Vector3(mark.x, -mark.y, 0)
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
	check(dash.picture.weapon == "GUN" and dash._lit("GUN") and not dash._lit("LAUNCH"), "The gun is selected")
	dash.operate([true, true, true, false, true, false, false, false], 1, -1, 0)
	reads(dash, "Switch WEAPON", Station.CHOICES["GUN"])
	var dot: Vector2 = game.camera.unproject_position(game.plane.position + game.plane.attitude() * dash.faces.lead * 1000)
	check(dash.faces.lead.angle_to(Vector3.FORWARD) > .02, "The dot lags behind the nose: %s" % dash.faces.lead)
	check(dot.distance_to(cannon.sight.aim) < 2, "Both sights agree: %s and %s" % [dot, cannon.sight.aim])
	cannon.mode = cannon.Weapon.LONG
	game.move_camera(1 / 60.0)
	check(dash.faces.lead == Vector3.FORWARD, "For missiles it stands still")
	dash.operate([true, true, true, false, true, false, false, false], 1, -1, 0)
	reads(dash, "Switch WEAPON", Station.CHOICES["AIM-120"])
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
	check(game.camera.fov <= dash.wide, "Leaning in does not make the dials smaller: %s" % game.camera.fov)
	for part in ["RadarScope", "Attitude", "Distance"]:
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
	var middle := field.get_center()
	check(Search.plot(0, 0, 30000) == Vector2(middle.x, field.end.y) and Search.plot(0, 30000, 30000) == Vector2(middle.x, field.position.y), "Range upward")
	check(Search.plot(Search.SCAN, 15000, 30000).is_equal_approx(Vector2(field.end.x, middle.y)), "Bearing across")
	check(Search.plot(PI / 4, 5000, 30000) == Vector2.INF and Search.plot(0, 31000, 30000) == Vector2.INF, "Only what the radar scans")
	check(Search.side(1000) == 1 and Search.side(-1000) == -1 and Search.side(100) == 0, "The tick of an echo tells who flies higher")
	check(Search.reach(5) == 15 and Search.reach(10) == 15 and Search.reach(20) == 30, "Two scales")
	var see = dash.picture
	var before := [see.target, see.nav.radar, see.now]
	var pen := Search.Stroke.new()
	Search.scale(pen)
	check(pen._lines.size() > 20 and Array(pen._lines).all(func(at: Vector2) -> bool: return at.distance_to(Vector2(256, 256)) < 240), "The scale lies on the tube")
	# With nothing behind the beam there is nothing to draw, which must not fail.
	for now in [0.0, Search.Older.PERIOD * .999, Search.Older.PERIOD, Search.Older.PERIOD * 1.3]:
		see.now = now
		dash.displays.screens[0].refresh()
	var foe = see.Contact.new()
	foe.place = see.position + see.frame * Vector3(300, 200, -3000)
	foe.distance = 3000
	foe.bearing = .1
	see.target = foe
	see.nav.radar = true
	var off: Vector2 = Search.off_nose(see)
	check(absf(off.x - rad_to_deg(.0997)) < .1 and absf(off.y - 3.8) < .1, "A held target stands right of the nose and above it: %s" % off)
	dash.displays.screens[0].refresh()
	check(dash._lit("CAPTURE"), "The green lamp says that a target is held")
	see.target = null
	check(not dash._lit("CAPTURE"), "And goes out without one")
	see.target = before[0]
	see.nav.radar = before[1]
	see.now = before[2]


func check_receiver(dash: Node3D) -> void:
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


# The pedestal tells what hangs from the five pylons, and the sides of its words are those of the jet.
func check_stores(dash: Node3D) -> void:
	var see = dash.picture
	var before: PackedInt32Array = see.stations
	see.stations = PackedInt32Array([Stores.UB16, Stores.FAB500, Stores.TANK800, Stores.EMPTY, Stores.TANK])
	check([1, 2, 3, 4].map(func(i: int) -> bool: return dash._lit("PYLON %d" % i)) == [true, false, true, true], "What hangs inside and outside")
	check([1, 2, 3, 4].map(func(i: int) -> bool: return dash._lit("POD %d" % i)) == [false, false, true, false], "The rockets hang outside at the left")
	check(dash._lit("BELLY TANK") and dash._litres(2) == 800 and dash._litres(4) == 490 and dash._litres(1) == 0, "A bomb inside is no tank")
	see.stations = before


func check_lights(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	game.move_camera(0)
	for title in ["FIRE", "FUEL LOW", "GROUP 1", "GROUP 3", "EXTERNAL", "TANK DROP", "HYDRAULIC", "BOOSTER", "GEN DC", "GEN AC", "IGNITION", "AFTERBURNER",
			"SECOND BURNER", "NOZZLE", "OIL", "STALL", "MARKER", "CONE OUT", "TAIL", "TRIM", "LOW", "GUN", "CAPTURE", "BREAK", "LAUNCH", "STORE 1", "PYLON 4",
			"POD 1", "BELLY TANK", "GEAR NOSE", "GEAR LEFT", "GEAR RIGHT", "FLAPS", "AIRBRAKE", "SPO FL", "SPO RR"]:
		check(dash.lamps.has(title), "Lamp in the model: " + title)
	if not dash.lamps.has("FIRE"):
		return
	var fire: StandardMaterial3D = dash.lamps["FIRE"][0]
	jet.faults.clear()
	dash.picture.now = 0.0
	dash._lights(true, 1)
	check(fire.emission_energy_multiplier < .1, "Dark at rest")
	jet.faults["FIRE"] = 0.0
	dash._lights(true, 1)
	check(fire.emission_energy_multiplier > 5, "The fire light burns")
	jet.faults.clear()
	var before := [jet.burning, jet.hydraulic.duplicate(), jet.rpm]
	jet.burning = true
	jet.hydraulic[1] = 100.0
	var states := jet._states()
	check(states["FIRE"] and states["BOOSTER"] and not states["HYDRAULIC"], "A wounded jet")
	jet.burning = before[0]
	jet.hydraulic.assign(before[1])
	states = jet._states()
	for title: String in states:
		check(not states[title], "A sound jet: no " + title)
	jet.rpm = 95.0
	check(jet.reheat(1.0) and not jet.reheat(.7) and jet.second(1.0, 1000) and not jet.second(1.0, 6000) and not jet.second(.9, 1000), "Two stages of the afterburner")
	jet.rpm = before[2]


# On its wheels the jet meets the air as its nose points, and a sound jet shows no alarm.
func check_runway(dash: Node3D) -> void:
	var jet: Systems = dash.picture.systems
	var before := [game.plane.position, game.plane.speed, game.plane.yaw, game.effects.gear_down]
	game.runway.start(game.plane, false)
	game.effects.gear_down = true
	for i in 80:
		game.move_camera(.05)
	check(jet.carried and jet.wheels == 1 and dash._lit("GEAR NOSE"), "The wheels hold the jet up")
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
	check(dash.wheels == 0 and not dash._lit("GEAR LEFT"), "Clean")
	game.effects.gear_down = true
	for i in 100:
		dash.fly(game, .05, 1, 1)
	check(dash.wheels == 1 and dash._lit("GEAR LEFT"), "Three green lamps for the approach")
	check(not dash.moving["Handle GEAR"].transform.is_equal_approx(handle), "The gear handle moves")
	var arm: AABB = dash.moving["Handle GEAR"].mesh.get_aabb()
	var tip := Vector3(arm.get_center().x, arm.get_center().y, arm.end.z)
	check((dash.moving["Handle GEAR"].transform * tip).y < (handle * tip).y, "Down is down")
	game.effects.gear_down = false
	for i in 100:
		dash.fly(game, .05, 1, 1)
	var states := [true, true, false, true, true, true, true, true]
	dash.operate(states, 1, -1, 1)
	check(jet.braked, "The lever of the nosewheel brake holds the jet")
	var held := {}
	for title in ["Switch RADAR", "Switch LAMPS", "Switch BRAKE", "Switch BATTERY", "Switch GENERATOR"]:
		held[title] = dash.moving[title].transform
	for i in [0, 1, 3, 4, 7]:
		states[i] = false
	dash.operate(states, 1, -1, 1)
	for title in held:
		check(not dash.moving[title].transform.is_equal_approx(held[title]), title + " moves")
	check(not jet.braked, "And lets go")
	check(game.panel.switches.parts.size() == 8 and game.panel.switches.parts.all(func(part) -> bool: return is_instance_valid(part)), "Eight working controls")
	var range_: int = game.panel.switches.km
	game.panel.switches.use(game.camera, game.camera.unproject_position(dash.global_transform * dash.rocker))
	check(game.panel.switches.km != range_, "The toggle on the sight changes the range")


# The next jet has its mirrors.
func check_next(pit: Node3D) -> void:
	pit.select_aircraft("Plain") # No model of its own: the common cockpit.
	var glass: MeshInstance3D = pit.optics.get_node("Left/Glass")
	check((glass.mesh as QuadMesh).size.is_equal_approx(pit.optics.GLASS) and pit.optics.get_node("Left").is_visible_in_tree()
		and glass.material_override.get_shader_parameter("cut") == 1.0, "The shared mirrors come back whole")


func check_start(pit: Node3D) -> void:
	pit.select_aircraft("Fishbed")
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
		check(lent == (step == 2), "The only display is lent to the engine alone, step %d" % (step + 1))
	check(not bank.cold and pit.panel.powered, "Ready to go")
	check(scope.page == Scope.SEEKER, "And has its page again")
