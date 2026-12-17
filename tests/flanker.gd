extends "res://tests/controls.gd"

const MODEL := "res://models/local/flanker.glb"


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	if not ResourceLoader.exists(MODEL):
		check(not room.choices.has("Flanker") and OS.get_environment("BAY_REQUIRE_FLANKER") != "1",
			"Install the local Su-35")
		quit(1 if failed else 0)
		return
	for i in room.choices.size() - room.choices.find("Flanker"):
		key(KEY_LEFT)
	if room.effects.trim.airframe != "Flanker":
		push_error("Cycle left to the installed Su-35")
		quit(1)
		return
	var model: Node3D = room.effects.get_parent()
	var body: MeshInstance3D = model.get_node("FlankerBody")
	var bounds := body.get_aabb()
	check(absf(bounds.size.z - 21.88) < .1 and absf(bounds.size.x - 14.79) < .1, "Su-35 scale")
	var paint := body.mesh.surface_get_material(0) as StandardMaterial3D
	check(paint.albedo_texture != null and paint.normal_texture != null and paint.roughness_texture != null,
		"Retain the source PBR maps")
	check(not room.effects.trim.pilot.is_visible_in_tree() and not room.effects.plume.visible, "Empty studio")
	for leg in room.effects.trim.gear.get_children():
		var wheel: MeshInstance3D = leg.wheel
		var tires := wheel.global_transform * wheel.get_aabb()
		check(absf(tires.position.y + 2.0) < .002, leg.name + " touches the floor")
	await shot("flanker")
	for code in [KEY_2, KEY_3, KEY_4]:
		key(code)
		room.advance(1.0)
		await shot("flanker-view-" + str(code - KEY_0))
	for i in room.choices.size() - room.choices.find("Flanker"):
		key(KEY_RIGHT)
	check(room.effects.trim.airframe == "Falcon", "Right wraps to Falcon")
	click(room._slot(room.choices.find("Flanker")).get_center())
	key(KEY_SPACE)
	key(KEY_SPACE)
	check(game.state == game.FLYING and game.jet.has_node("FlankerBody"), "Fly the Su-35")
	check(game.effects.trim.pilot.is_visible_in_tree() and not game.jet.has_node("RearPilot"), "Single pilot")
	check(not game.effects.trim.gear.visible and game.jet.get_node("FlankerClosed").visible, "Gear stowed")
	var plume = game.effects.plume
	var outlet: Vector3 = plume.position - Vector3.BACK * plume.mesh.size.z * .5
	check(plume.get_child_count() == 2 and outlet.distance_to(Vector3(-1.19,.27,8.96)) < .05
		and absf(plume.get_child(1).position.x - 2.38) < .05, "Twin exhausts")
	check(game.effects.trim.trail_tip.distance_to(Vector3(7.29,.66,6.1)) < .1, "Wingtip trails")
	game.effects.trim.pose(0, 1.36)
	check(absf(game.effects.trim.trail_tip.y - .66) < .01 and absf(game.effects.trim.port.position.y - .745) < .01,
		"Lights and trails stay on the rigid aft rails in a bank")
	game.effects.trim.pose(0, 0)
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("flanker-flight")
	print("Su-35: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
