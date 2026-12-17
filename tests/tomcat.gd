extends "res://tests/controls.gd"

const TOMCAT := "res://models/local/tomcat.glb"
const PARTS := ["BodyArt", "WingArt", "RailArt", "Tanks"]
const KEYS := [KEY_B, KEY_W, KEY_R, KEY_K]


func art(model: Node3D, mask: int) -> void:
	for i in PARTS.size():
		check(model.get_node(PARTS[i]).visible == bool(mask & (1 << i)), PARTS[i] + " state")


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.fleet.path = "user://tomcat-%s.json" % Time.get_ticks_usec()
	game.fleet.restore(game)
	key(KEY_TAB)
	var room = game.hangar
	if not ResourceLoader.exists(TOMCAT):
		check(not room.choices.has("Tomcat") and OS.get_environment("BAY_REQUIRE_TOMCAT") != "1",
			"Install the local F-14 Tomcat")
		quit(1 if failed else 0)
		return
	click(room._slot(room.choices.find("Tomcat")).get_center())
	if room.effects.trim.airframe != "Tomcat":
		push_error("Select the installed F-14")
		quit(1)
		return
	var model: Node3D = room.effects.get_parent()
	var bounds: AABB = model.get_node("TomcatBody").get_aabb()
	check(absf(bounds.size.z - 19.45) < .15 and absf(bounds.size.x - 20.16) < .15, "Tomcat scale")
	check(not room.effects.trim.pilot.is_visible_in_tree() and not room.effects.plume.visible, "Empty studio")
	for leg in room.effects.trim.gear.get_children():
		var wheel: MeshInstance3D = leg.wheel
		var tires := wheel.global_transform * wheel.get_aabb()
		check(absf(tires.position.y + 2.0) < .002, leg.name + " touches floor")
	await shot("tomcat")
	for code in [KEY_2, KEY_3, KEY_4, KEY_5]:
		key(code)
		room.advance(1.0)
		await shot("tomcat-view-" + str(code - KEY_0))
	check(room.view == 4, "Loadout opens")
	art(model, 0)
	for i in KEYS.size():
		key(KEYS[i])
		art(model, 1 << i)
		key(KEY_0)
		art(model, 0)
	for code in KEYS:
		key(code)
	art(model, 15)
	await shot("tomcat-full")
	key(KEY_SPACE)
	key(KEY_SPACE)
	check(game.jet.has_node("TomcatBody") and game.state == game.FLYING, "Launch the Tomcat")
	check(game.effects.trim.pilot.get_node("RearPilot").is_visible_in_tree(), "Crew in flight")
	check(not game.effects.trim.gear.visible, "Retracted wheels")
	var plume = game.effects.plume
	var outlet: Vector3 = plume.position - Vector3.BACK * plume.mesh.size.z * .5
	check(plume.get_child_count() == 2 and outlet.distance_to(Vector3(-1.45,-.02,9.12)) < .05
		and is_equal_approx(plume.get_child(1).position.x, 2.90), "Both nozzle centers")
	check(game.effects.trim.trail_tip.distance_to(Vector3(10.08,.56,4.10)) < .05, "Wingtip trails")
	art(game.jet, 15)
	game.plane.throttle = 1.0
	key(KEY_H)
	await shot("tomcat-flight")
	key(KEY_TAB)
	key(KEY_5)
	key(KEY_0)
	art(game.jet, 15)
	key(KEY_ESCAPE)
	art(game.jet, 0)
	key(KEY_TAB)
	for i in room.choices.size() - room.choices.find("Tomcat"):
		key(KEY_RIGHT)
	check(room.effects.trim.airframe == "Falcon", "Wrap to Falcon")
	DirAccess.remove_absolute(game.fleet.path)
	print("Tomcat: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
