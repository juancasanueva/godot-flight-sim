extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Pack := preload("res://flight/airframe/warthog_stores.gd")
const MODEL := "res://models/local/warthog.glb"
const PARTS := Pack.KIT.parts


func test() -> void:
	screen.size = Vector2i(1280, 720)
	root.add_child(screen)
	var installed := ResourceLoader.exists(MODEL)
	check(Aircraft.PATHS.get("Warthog") == MODEL and Aircraft.LABELS.get("Warthog") == "A-10"
		and Aircraft.NAMES.get("Warthog") == "Thunderbolt II", "Register the A-10 Thunderbolt II")
	var choices := Aircraft.available()
	check(choices.front() == "Falcon" and choices.has("Warthog") == installed,
		"Offer the A-10 only when installed and keep the default")
	if not installed:
		check(OS.get_environment("BAY_REQUIRE_WARTHOG") != "1", "Install the local A-10")
		print("A-10 registry: ", "FAILED" if failed else "OK (optional model absent)")
		quit(1 if failed else 0)
		return

	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://warthog-flight-%d.json" % Time.get_ticks_usec()
	var profile := FileAccess.open(game.fleet.path, FileAccess.WRITE)
	profile.store_string('{"us_artwork":{"Warthog":64,"Barak":0}}')
	profile.close()
	var before := FileAccess.get_sha256(game.fleet.path)
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	for resolution in [Vector2i(1600, 900), Vector2i(1280, 720)]:
		screen.size = resolution
		await process_frame
		check_aircraft_selector(room)
		for i in room.choices.size():
			var slot: Rect2 = room._slot(i)
			var model: String = room.choices[i]
			var label: String = Aircraft.NAMES.Barak if model == "Barak" else room._aircraft_label(model)
			var px := 16 if slot.size.x < 92 else 18
			check(room.face.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x < slot.size.x,
				label + ": designation fits")
	click(room._slot(room.choices.find("Warthog")).get_center())
	if room.effects.trim.airframe != "Warthog":
		push_error("Mouse selects the installed A-10")
		quit(1)
		return
	var parked: Node3D = room.effects.get_parent()
	check(room.turbines.rotors.size() == 2 and not room.effects.trim.pilot.visible, "Two engines, empty seat")
	check(not parked.get_node("WarthogClosed").visible, "Open wheel wells")
	for leg in room.effects.trim.gear.get_children():
		var tire: AABB = leg.wheel.global_transform * leg.wheel.get_aabb()
		check(absf(tire.position.y + 2.0) < .002, leg.name + " touches the floor")
		if leg.name == "NoseGear":
			check(is_zero_approx(leg.position.x) and absf(tire.get_center().x - .328) < .002,
				"Nose leg folds forward despite its offset wheel")
	await shot("warthog-hangar")
	for code in [KEY_3, KEY_4, KEY_2]:
		key(code)
		room.advance(1.0)
		await shot("warthog-view-" + str(code - KEY_0))
	var deck: Node3D = parked.get_node("WarthogDeck")
	var fixed := deck.global_transform
	var glass: Node3D = room.hinge.get_node("WarthogCanopy")
	var frame: Node3D = room.hinge.get_node("WarthogFrame")
	var closed := glass.global_transform
	var joint := glass.global_transform.affine_inverse() * frame.global_transform
	key(KEY_O)
	room.advance(1.0)
	check(glass.global_transform != closed and deck.global_transform.is_equal_approx(fixed)
		and (glass.global_transform * joint).is_equal_approx(frame.global_transform),
		"Glass and frame lift together; windscreen stays fixed")
	await shot("warthog-open")
	key(KEY_O)
	room.advance(1.0)
	check(glass.global_transform.is_equal_approx(closed), "Canopy returns flush")

	var armed := Pack.available()
	check(room.loadout.available == armed, "Only offer stores with the A-10 collection")
	check(room.loadout.selected == Pack.from_legacy() and game.loadout.masks.Barak == 0,
		"Invalid A-10 mask falls back to full without changing Barak Clean")
	check(FileAccess.get_sha256(game.fleet.path) == before, "Preview leaves saved choices alone")
	if armed:
		key(KEY_5)
		room.advance(1.0)
		stores(parked, Pack.from_legacy())
		await shot("warthog-loadout")
		key(KEY_0)
		stores(parked, 0)
		var mixed := 0
		for i in 11:
			click(room.loadout.slot(room.size, 10 + i).get_center())
			check(room.loadout.station == i, "Click station %d" % (i + 1))
			var code := 1 if i in [0, 10] else 2 + i % 4
			key([KEY_S, KEY_Q, KEY_W, KEY_E, KEY_R, KEY_A][code])
			mixed |= code << (3 * i)
			stores(parked, mixed)
			key(KEY_W if i in [0, 10] else KEY_Q)
			click(room.loadout.slot(room.size, 5 if i in [0, 10] else 1).get_center())
			check(room.loadout.selected == mixed, "Blocked key and click preserve pylon %d" % (i + 1))
			stores(parked, mixed)
		key(KEY_BRACKETLEFT)
		check(room.loadout.station == 0, "Previous station wraps")
		key(KEY_BRACKETRIGHT)
		check(room.loadout.station == 10, "Next station wraps")
		key(KEY_D)
		stores(parked, Pack.from_legacy())
		click(room.loadout.slot(room.size, 0).get_center())
		stores(parked, Pack.from_legacy() & ~(7 << 30))
	key(KEY_SPACE)
	room.advance(2.2)
	await shot("warthog-start")
	key(KEY_SPACE)
	check(game.state == game.FLYING and game.jet.has_node("WarthogBody"), "Fly the A-10")
	if armed:
		stores(game.jet, Pack.from_legacy() & ~(7 << 30))
		for code in [1, 2, 3, 4, 5, 0]:
			key(KEY_TAB)
			key(KEY_5)
			key(KEY_0)
			click(room.loadout.slot(room.size, 20).get_center())
			click(room.loadout.slot(room.size, code).get_center())
			var mask: int = (1 << 30) if code == 1 else 0
			stores(parked, mask)
			key(KEY_SPACE)
			stores(game.jet, mask)
			var fresh := preload("res://flight/director/fleet.gd").new()
			fresh.path = game.fleet.path
			fresh.restore(game)
			var restored = fresh.loadout()
			restored.preview(game.jet)
			check(restored.selected == mask and restored.masks.Barak == 0,
				"Restore A-10 mask %d alongside Barak Clean" % mask)
	DirAccess.remove_absolute(game.fleet.path)

	var trim = game.effects.trim
	check(trim.pilot.is_visible_in_tree() and not game.jet.has_node("RearPilot"), "Single pilot in flight")
	check(not trim.gear.visible and game.jet.get_node("WarthogClosed").visible, "Gear stowed")
	trim.pose(.35, 1)
	check(trim.trail_tip.distance_to(Vector3(8.68,.83,1.48)) < .02 and trim.flash.get_child_count() == 4,
		"Fixed wingtips and twin fin beacons")
	var plume = game.effects.plume
	var outlet: Vector3 = plume.position - Vector3.BACK * plume.mesh.size.z * .5
	check(plume.get_child_count() == 2 and outlet.distance_to(Vector3(-1.446,1.31,4.82)) < .02
		and absf(plume.get_child(1).position.x - 2.892) < .02, "Twin exhausts at the nacelles")
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("warthog-flight")
	if armed:
		trim.on_deck = true
		trim.update(1, true, 0, false)
		trim.animate(game.plane, 1)
		var hull: Node3D = game.jet.get_node("WarthogBody")
		check(hull.position.y < -.05, "Hull settles on the suspension")
		for part in PARTS:
			var group = game.jet.get_node_or_null(part)
			check(group != null and is_equal_approx(group.position.y, hull.position.y),
				part + " stays attached under compression")
	print("A-10: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func stores(jet: Node3D, mask: int) -> void:
	for i in PARTS.size():
		var group := jet.get_node_or_null(PARTS[i])
		check(group != null and group.visible == (Pack.choice(mask, i) != 0), PARTS[i] + " mask %d" % mask)
