extends "res://tests/controls.gd"
## The MiG-21bis in the whole game: hangar, flight, gear, moving panels, weapons, and the war over every city.

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Sortie := preload("res://flight/campaign/sortie/sortie.gd")
const Jets := preload("res://flight/campaign/sortie/jets.gd")
const Task := Roster.Task
const PANELS := ["Rudder", "PortAileron", "StarboardAileron", "PortFlap", "StarboardFlap", "PortStabilator", "StarboardStabilator",
	"PortFrontBrake", "StarboardFrontBrake", "BellyBrake"]


func test() -> void:
	if "Fishbed" not in Aircraft.available():
		screen.free()
		push_error("Missing MiG-21bis")
		quit(1)
		return
	screen.size = Vector2i(1600, 900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://fishbed-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	check_aircraft_selector(room)
	click(room._slot(room.choices.find("Fishbed")).get_center())
	var parked: Node3D = room.effects.get_parent()
	check(parked.has_node("FishbedBody") and room.loadout.available and room.loadout.selected == room.loadout.kit.full, "It carries its own weapons")
	key(KEY_5)
	if room.view != room.loadout.VIEW:
		key(KEY_5)
	check(room.view == room.loadout.VIEW, "5 opens the loadout")
	room.advance(1)
	await shot("fishbed")
	await check_canopy(room, parked)
	check_gear(room.effects.trim, parked)
	key(KEY_3)
	room.advance(1)
	await shot("gear")
	key(KEY_4)
	game.set_process(false)
	key(KEY_SPACE)
	room.advance(2.2)
	check(room.turbines.rotors.size() == 1 and room.effects.trim.pilot.visible, "Startup of the one engine")
	await shot("engine")
	key(KEY_SPACE)
	game.set_process(true)
	check(game.state == game.FLYING and game.jet.has_node("FishbedBody"), "Fly the MiG-21")
	var trim = game.effects.trim
	check(not trim.twin and trim.helmet.is_visible_in_tree() and trim.tail_hook == null, "One pilot, one exhaust, no hook")
	check_panels(trim)
	check_weapons()
	await shot("flight")
	check_gear(trim, game.jet)
	check_timing(trim)
	check_other()
	check_escorts()
	DirAccess.remove_absolute(game.fleet.path)
	check_wars()
	print("Fishbed flight: ", "FAILED" if failed else "OK")
	quit(int(failed))


## One piece to starboard with its frame and the glass; the windscreen stays.
func check_canopy(room: Control, parked: Node3D) -> void:
	key(KEY_2)
	key(KEY_O)
	room.advance(1)
	check(room.hinge.has_node("FishbedCanopy") and room.hinge.has_node("FishbedFrame") and parked.has_node("FishbedWindscreen")
		and room.hinge.rotation.z < -.45 and room.hinge.position.x > .3, "Canopy hinged on the starboard sill")
	var glass: MeshInstance3D = room.hinge.get_node("FishbedCanopy")
	var middle := parked.global_transform.affine_inverse() * glass.global_transform * glass.get_aabb().get_center()
	check(middle.x > .2, "It opens to starboard: %s" % middle)
	await shot("canopy")
	key(KEY_O)
	room.advance(2)


static func bottom(part: MeshInstance3D, jet: Node3D) -> float:
	var place := jet.global_transform.affine_inverse() * part.global_transform
	var low := INF
	for p in part.mesh.get_faces():
		low = minf(low, (place * p).y)
	return low


## The doors and the plates on the legs are the skin of the closed bays: they stay, the rest goes.
func check_gear(trim: Node3D, jet: Node3D) -> void:
	var before: float = trim.extension
	var wells: Node3D = jet.get_node("FishbedWells")
	trim.extension = 0.0
	trim.update(0, false, 0, false)
	check(trim.gear.visible and trim.gear.get_child_count() == 3 and not wells.visible, "Closed bays")
	for leg in trim.gear.get_children():
		check(not leg.wheel.visible and leg.strut.is_visible_in_tree() and leg.door.is_visible_in_tree(), "%s: wheel gone, skin closed" % leg.name)
	trim.extension = 1.0
	trim.update(0, true, 0, false)
	check(wells.visible, "Open wells")
	for leg in trim.gear.get_children():
		var low: float = bottom(leg.wheel, jet) + trim.squat
		check(leg.wheel.is_visible_in_tree() and absf(low + 2.0) < .01, "%s: tyre at %.3f" % [leg.name, low])
	check(trim.main_wheels > 1.0 and trim.main_wheels < 1.6, "It turns about its main wheels at %.2f" % trim.main_wheels)
	trim.extension = before
	trim.update(0, before > 0, 0, false)


## Slower than the gear of the other jets, as in the pictures.
func check_timing(trim: Node3D) -> void:
	trim.extension = 0.0
	var time := 0.0
	while trim.extension < 1.0 and time < 5:
		trim.update(.05, true, 0, false)
		time += .05
	check(time > 2.3 and time < 2.8, "Down in %.2f s" % time)
	trim.extension = 0.0
	trim.update(0, false, 0, false)


func check_panels(trim: Node3D) -> void:
	var body := game.jet.get_node("FishbedBody") as MeshInstance3D
	var tank: Node3D = game.jet.get_node("FishbedPylon3")
	tank.hide()
	trim.extension = 0.0
	trim.pose(.35, .7, 220, 0)
	for part: String in PANELS:
		var panel := body.get_node_or_null(part) as MeshInstance3D
		check(panel != null, "Panel: " + part)
		if panel and not part.ends_with("Flap"):
			check(not panel.basis.is_equal_approx(Basis.IDENTITY), "It moves: " + part)
		if panel and part.ends_with("Brake"):
			check(_rear(panel).y < _rear(panel, true).y - .1, part + " swings its rear edge down")
	tank.show()
	trim.pose(.35, .7, 220, 0)
	check(body.get_node("BellyBrake").basis.is_equal_approx(Basis.IDENTITY) and not body.get_node("PortFrontBrake").basis.is_equal_approx(Basis.IDENTITY),
		"The brake above the tank stays shut")
	trim.extension = 1.0
	trim.pose(0, 0, 75, .5)
	for side in ["Port", "Starboard"]:
		var flap: MeshInstance3D = body.get_node(side + "Flap")
		check(rad_to_deg(flap.basis.get_rotation_quaternion().get_angle()) > 35 and _rear(flap).y < _rear(flap, true).y - .2, side + " flap down to land")
	trim.extension = 0.0
	trim.pose(0, 0, 220, .8)
	for part: String in PANELS:
		check(body.get_node(part).transform.is_equal_approx(Transform3D.IDENTITY), "Neutral: " + part)
	for paint in trim.paints:
		check(paint.get_shader_parameter("rigid_tail") and paint.get_shader_parameter("flap_span") == Vector4.ZERO, "The skin does not bend as well")
	check(trim.paints.size() == body.mesh.get_surface_count(), "Every surface painted")


# The middle of the edge that lies farthest aft, in the frame of the body.
func _rear(panel: MeshInstance3D, closed := false) -> Vector3:
	var far := Vector3(0, 0, -INF)
	for p in panel.mesh.get_faces():
		if p.z > far.z:
			far = p
	return far if closed else panel.transform * far


func check_weapons() -> void:
	var gun = game.cannon
	check(Aircraft.missiles("Fishbed") == ["R-60M", "R-3R"], "Its missiles")
	var seen := []
	for i in 6:
		key(KEY_Z)
		if gun.profile(gun.mode) and gun.fitted():
			seen.append(gun.profile(gun.mode).name)
	check("R-60M" in seen and "R-3R" in seen, "Both can be chosen: %s" % [seen])
	for i in gun.Weapon.size():
		if gun.mode != gun.Weapon.GUN:
			key(KEY_Z)
	var full: int = gun.rounds.ammo
	check(gun.rounds.PROFILES.Fishbed[2] == 200 and full % 200 == 0, "200 rounds: %d" % full)
	key(KEY_SPACE)
	check(gun.armed, "Armed in flight")
	for n in 6:
		game._physics_process(.016)
		game._process(.016)
	check(gun.rounds.count > 0 and gun.rounds.ammo == full - gun.rounds.count, "The gun fires")
	game.plane.throttle = 1.0


## Missions keep their weapon while the aircraft changes, and the others fly as before.
func check_other() -> void:
	var gun = game.cannon
	select_model("Falcon")
	game.missions.launch(0)
	var mode: int = gun.mode
	select_model("Fishbed")
	check(game.missions.id == 0 and gun.mode == mode and gun.fitted(), "It takes over the mission with its weapon")
	restart()
	check(game.missions.id == 0 and gun.mode == mode, "And has it again after a retry")
	gun.missiles.reset()
	for kind in [gun.Weapon.SHORT, gun.Weapon.LONG]:
		gun.mode = kind
		gun.armed = true
		gun.sight.targets.locked = kind - gun.Weapon.SHORT
		gun.sight.targets.shoot = true
		gun.sight.show()
		gun.trigger(true)
		gun.trigger(false)
	check(gun.missiles.shots.size() == 2, "Both missiles away: %d" % gun.missiles.shots.size())
	select_model("Falcon")
	check(game.effects.trim.gear_rate == 1.45 and not game.effects.trim.own_legs, "The F-16 keeps its gear")
	game.start(game.RANGE, game.FLYING)


## The doors of the gear are the skin of the closed bays, also on the jets of others, which hide their wheels in flight.
func check_escorts() -> void:
	var jets := Jets.new()
	screen.add_child(jets)
	var sheets := PackedVector3Array()
	var ground := 0.0
	for row: Array in jets.look(game, "Fishbed").parts:
		if row[4]:
			ground = minf(ground, (row[2] * (row[0] as Mesh).get_aabb()).position.y)
		else:
			sheets.append_array(row[2] * (row[0] as Mesh).get_faces())
	jets.free()
	var skin := TriangleMesh.new()
	skin.create_from_faces(sheets)
	check(ground < -1.85 and ground > -2.05, "On the ground he stands on his wheels: %.2f" % ground)
	for spot: Vector3 in [Vector3(.06, -.8, -4.2), Vector3(.46, -.6, .26), Vector3(1.16, -.35, .79)]: # Lowest place of each door.
		var hit := skin.intersect_ray(Vector3(spot.x, -4, spot.z), Vector3.UP)
		check(not hit.is_empty() and hit.position.y < spot.y, "A wingman closes his bay at %s: %s" % [spot, hit.get("position")])


func select_model(model: String) -> void:
	key(KEY_TAB)
	var room = game.hangar
	click(room._slot(room.choices.find(model)).get_center())
	key(KEY_TAB)
	check(game.effects.trim.airframe == model, "Fly " + model)


## The player's jet in the war over every city, for all but the hunt for radars.
func check_wars() -> void:
	for city: String in Theatre.CITIES:
		Theatre.use(city)
		var war := War.new()
		war.begin(1, "Fishbed", 6)
		var mine: Array = war.flights.filter(func(f): return war.squadron(f.squadron).own)
		check(not mine.is_empty() and mine.all(func(f): return f.task != Task.SEAD and not f.stores.is_empty()), city + ": work for the squadron")
	check(Roster.fitness("Fishbed", Task.SEAD) == 0, "No missile against radars")
	for task in [Task.CAP, Task.SWEEP, Task.ESCORT, Task.INTERCEPT, Task.STRIKE, Task.OCA, Task.CAS, Task.INTERDICT, Task.SHIPS, Task.RECON]:
		var worth := Roster.fitness("Fishbed", task)
		check(worth > 0 and worth < Roster.fitness("Falcon", task), "%s: %.2f, below the F-16" % [Roster.TASKS[task], worth])
		for row in Roster.stores("Fishbed", task, Theatre.BLUE).slice(2):
			check(row[0] == "Camera pod" or Sortie.STORES.has(row[0]), "A weapon for it: " + row[0])
