extends "res://tests/controls.gd"

func test() -> void:
	screen.size = Vector2i(1600,900)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	key(KEY_O)
	room.advance(1.0)
	if not room.get("canopy_open"):
		push_error("O raises the display canopy")
		quit(1)
		return
	check(room.hinge.rotation.x > .4, "Raised glass")
	check(not room.effects.trim.pilot.visible, "No display pilot")
	key(KEY_U)
	check(room.effects.trim.helmet.is_visible_in_tree(), "U reveals the seated pilot with the canopy open")
	if room.choices.size() > 1:
		key(KEY_RIGHT)
		var crew = room.effects.trim.pilot
		check(crew.is_visible_in_tree(), "Crew setting follows the selected aircraft")
		if crew.has_node("RearPilot"):
			check(crew.get_node("RearPilot/RearHelmet").is_visible_in_tree(), "Rear crew follows the pilot")
		key(KEY_LEFT)
	key(KEY_F)
	key(KEY_U)
	check(not room.effects.trim.helmet.is_visible_in_tree() and room.photo,
		"U hides the pilot without leaving photo mode")
	key(KEY_F)
	check(game.effects.trim.pilot.visible, "Inspection never hides the flight pilot")
	var deck = room.stage.service
	check(deck.tug is MeshInstance3D and deck.platform is MeshInstance3D, "Hangar animates the imported tractor and basket meshes")
	check(deck.rollers.size() == 4 and deck.rollers[0] is MeshInstance3D, "Four independent tractor wheels")
	var axle: Transform3D = deck.rollers[0].transform
	var height: float = deck.platform.global_position.y
	var signals: Skeleton3D = deck.staff.marshaller.skeleton
	var hand: int = deck.staff.marshaller.bones["R Hand"]
	var arm := signals.get_bone_global_pose(hand)
	var tug: Transform3D = deck.tug.transform
	var energy: float = room.stage.key.light_energy
	key(KEY_T)
	room.advance(1.0)
	check(room.stage.key.light_energy != energy, "Lighting changes on T")
	check(signals.get_bone_global_pose(hand) != arm and deck.tug.transform != tug, "Crew and vehicle move")
	check(deck.rollers[0].transform != axle and deck.platform.global_position.y != height,
		"Tractor wheels turn and the lift travels")
	check_lift(deck)
	await shot("studio-sunset")
	key(KEY_F)
	check(room.photo, "Enter clean photo mode")
	await shot("studio-clean")
	if DisplayServer.get_name() != "headless":
		key(KEY_J)
		check(FileAccess.file_exists(room.last_photo), "Photo saved from private viewport")
	key(KEY_ESCAPE)
	check(room.visible and not room.photo, "Esc exits photo without leaving the hangar")
	key(KEY_T)
	key(KEY_2)
	room.advance(1.0)
	await shot("studio-night")
	key(KEY_O)
	room.advance(1.0)
	check(is_zero_approx(room.hinge.rotation.x), "Close canopy")
	var cameras := []
	for i in room.choices.size():
		check(not room.effects.trim.pilot.visible, "Each hangar visit starts with an empty cockpit")
		key(KEY_U)
		key(KEY_O)
		room.advance(1.0)
		key(KEY_SPACE)
		room.advance(1.25)
		check(is_zero_approx(room.hinge.rotation.x), "Startup closes glass")
		check(not cameras.has(room.camera.position), "Unique departure shot")
		cameras.append(room.camera.position)
		key(KEY_ESCAPE)
		key(KEY_TAB)
		key(KEY_RIGHT)
	quit(1 if failed else 0)


func check_lift(deck: Node3D) -> void:
	var base: MeshInstance3D = deck.platform.get_parent()
	var wheels := base.find_children("Drive*", "MeshInstance3D", false)
	check(wheels.size() == 4, "Lift has four wheels")
	for wheel in wheels:
		var bounds: AABB = wheel.transform * wheel.get_aabb()
		check(absf(bounds.position.y) < .003 and bounds.intersects(base.get_aabb()),
			"Lift wheel touches the floor and chassis")
	var saved: float = deck.clock
	for phase in [-PI/2, PI/2]:
		deck.clock = phase/.32
		deck.advance(0)
		for i in 2:
			var pin := Vector3.BACK * (.86 if i == 0 else -.86)
			var bottom: Transform3D = deck.lower[i].transform
			var top: Transform3D = deck.upper[1-i].transform
			check((bottom * pin).is_equal_approx(top * pin), "Scissor stages meet at the hinge")
			check(absf((bottom * -pin).y - .514) < .001 and
				absf((top * -pin).y - deck.platform.position.y + .086) < .001,
				"Scissor pins stay in the base and basket tracks")
	deck.clock = saved
	deck.advance(0)
