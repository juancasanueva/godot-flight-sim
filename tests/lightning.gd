extends "res://tests/controls.gd"

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const MODEL := "res://models/local/lightning.glb"


func test() -> void:
	screen.size = Vector2i(1280, 720)
	root.add_child(screen)
	var installed := ResourceLoader.exists(MODEL)
	var choices := Aircraft.available()
	check(Aircraft.PATHS.get("Lightning") == MODEL and Aircraft.LABELS.get("Lightning") == "F-35"
		and Aircraft.NAMES.get("Lightning") == "Lightning II", "Register the F-35 Lightning II")
	check(choices.front() == "Falcon" and choices.has("Lightning") == installed,
		"Keep the default and only offer the installed Lightning")
	if not installed:
		check(OS.get_environment("BAY_REQUIRE_LIGHTNING") != "1", "Install the local F-35")
		print("F-35 registry: ", "FAILED" if failed else "OK (optional model absent)")
		quit(1 if failed else 0)
		return

	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	game = load("res://flight.tscn").instantiate()
	game.fleet.path = "user://lightning-flight-%d.json" % Time.get_ticks_usec()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	check_aircraft_selector(room)
	click(room._slot(room.choices.find("Lightning")).get_center())
	if room.effects.trim.airframe != "Lightning":
		push_error("Mouse selects the installed F-35")
		quit(1)
		return
	var parked: Node3D = room.effects.get_parent()
	key(KEY_5)
	check(room.view == 0 and not room.loadout.available, "Clean Lightning has no loadout view")
	check(not room.effects.trim.pilot.visible and not parked.get_node("LightningClosed").visible,
		"Empty cockpit and open wheel wells")
	for leg in room.effects.trim.gear.get_children():
		var tire: AABB = leg.wheel.global_transform * leg.wheel.get_aabb()
		check(absf(tire.position.y + 2.0) < .002, leg.name + " touches the floor")
	await shot("lightning-hangar")
	key(KEY_3)
	room.advance(1.0)
	await shot("lightning-gear")
	key(KEY_4)
	room.advance(1.0)
	await shot("lightning-exhaust")
	key(KEY_2)
	var bubble := room.hinge.get_node("LightningCanopy") as MeshInstance3D
	var rear := bubble.get_aabb().end
	var closed := bubble.to_global(rear)
	key(KEY_O)
	room.advance(1.0)
	check(room.hinge.has_node("LightningFrame") and parked.has_node("LightningDeck")
		and bubble.to_global(rear).y > closed.y + 1.0, "Front hinge lifts the rear glass and frame off the deck")
	await shot("lightning-open")
	key(KEY_U)
	key(KEY_G)
	room.advance(2.0)
	check(room.effects.trim.helmet.is_visible_in_tree(), "Seat the pilot")
	await shot("lightning-seat")
	# Hold the ignition shot even if rendering the first frame takes several seconds.
	game.set_process(false)
	key(KEY_SPACE)
	room.advance(2.2)
	check(room.turbines.rotors.size() == 1 and bubble.to_global(rear).is_equal_approx(closed),
		"Close the canopy and start the single engine")
	await shot("lightning-start")
	key(KEY_SPACE)
	game.set_process(true)
	check(game.state == game.FLYING and game.jet.has_node("LightningBody"), "Fly the F-35")
	var trim = game.effects.trim
	check(trim.pilot.is_visible_in_tree() and not trim.pilot.has_node("RearPilot"), "Single pilot in flight")
	check(not trim.gear.visible and game.jet.get_node("LightningClosed").visible, "Gear stowed")
	check(trim.trail_tip.distance_to(Vector3(6.58,.521,3.97)) < .02 and trim.flash.get_child_count() == 4,
		"Fixed wingtips and twin fin beacons")
	var plume = game.effects.plume
	var outlet: Vector3 = plume.position - Vector3.BACK * plume.mesh.size.z * .5
	check(not trim.twin and plume.get_child_count() == 1 and outlet.distance_to(Vector3(0,.398,6.21)) < .02
		and plume.mesh.size.x == plume.mesh.size.y, "One round plume at the central exhaust lip")
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("lightning-flight")
	key(KEY_H)
	key(KEY_I)
	check(game.panel.dashboard.name == "Lightning" and game.panel.dashboard.has_node("Panel"), "F-35 cockpit of its own")
	await shot("lightning-cockpit")
	key(KEY_I)
	_return_to_falcon(room)
	_check_resume(room)
	DirAccess.remove_absolute(game.fleet.path)
	print("F-35: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func _return_to_falcon(room: Control) -> void:
	key(KEY_TAB)
	for i in room.choices.size() - room.choices.find("Lightning"):
		key(KEY_RIGHT)
	key(KEY_ENTER)
	check(game.effects.trim.airframe == "Falcon" and not game.jet.has_node("LightningBody"),
		"Return to the default jet")


func _check_resume(room: Control) -> void:
	var falcon_paint: int = game.effects.livery
	var paint: int = (falcon_paint + 1) % game.effects.LIVERIES.size()
	check(game.fleet.remember_paint("Lightning", paint), "Save a distinct F-35 paint")
	game.fleet.restore(game)
	screen.size = Vector2i(960, 540)
	key(KEY_TAB)
	check_aircraft_selector(room)
	for i in room.choices.size():
		key(KEY_LEFT)
		if room.effects.trim.airframe == "Lightning":
			break
	if room.effects.trim.airframe != "Lightning":
		check(false, "Wrap from the Falcon to the Lightning")
		return
	check(room.effects.livery == paint, "Restore the F-35 paint in the hangar")
	key(KEY_O)
	room.advance(1.0)
	var glass = room.hinge.get_node("LightningCanopy")
	var parked = room.effects.get_parent()
	key(KEY_ENTER)
	check(game.state == game.FLYING and game.effects.livery == paint, "Resume with the previewed paint")
	var live = game.jet.get_node("LightningCanopy")
	check(live != glass and live.rotation.is_zero_approx() and not is_zero_approx(room.hinge.rotation.x),
		"An open hangar canopy must not open the flying jet")
	check(parked.get_node("LightningBody").get_aabb().is_equal_approx(game.jet.get_node("LightningBody").get_aabb()),
		"The same exterior flies and parks")
	_return_to_falcon(room)
	check(game.effects.livery == falcon_paint, "Do not propagate F-35 paint to the Falcon")
