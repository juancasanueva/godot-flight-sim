extends SceneTree
## The building of Hangar 07: baked light on every part, doors, moods, and the shade of the aircraft.

const Stage := preload("res://flight/director/stage.gd")

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	_test.call_deferred()


func _test() -> void:
	var stage := Stage.new()
	root.add_child(stage)
	_surfaces(stage)
	_doors(stage)
	_moods(stage)
	_sides(stage)
	_staff(stage)
	await _shade(stage)
	print("Hangar hall: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


## Every surface is dressed, and knows how much light reaches it.
func _surfaces(stage: Node3D) -> void:
	var parts := stage.find_children("*", "MeshInstance3D", true, false).filter(
		func(part): return part.layers & (Stage.BUILDING | Stage.GROUND) and part.mesh is ArrayMesh)
	check(parts.size() >= 18, "The building came with %d parts" % parts.size())
	for part: MeshInstance3D in parts:
		for i in part.mesh.get_surface_count():
			var made := part.get_surface_override_material(i) as ShaderMaterial
			if not made or not made.shader:
				check(false, "%s has a bare surface: %s" % [part.name, part.mesh.surface_get_material(i).resource_name])
				continue
			var format: int = part.mesh.surface_get_format(i)
			if part.name in ["Floor", "Shell"]:
				check(format & Mesh.ARRAY_FORMAT_TEX_UV2 and made.get_shader_parameter("sheet"), part.name + " has no sheet of light")
			elif part.name not in ["Glass", "Lenses", "Apron"]:
				check(format & Mesh.ARRAY_FORMAT_COLOR, part.name + " has no light at its corners")
	var ground: AABB = stage.find_child("Floor", true, false).get_aabb()
	check(is_equal_approx(ground.end.y, -2) and ground.size.x > 39 and ground.size.z > 46, "The floor lies at -2 m from wall to wall")


func _doors(stage: Node3D) -> void:
	stage.reveal(1.7)
	check(is_zero_approx(stage.doors[0].position.x) and is_zero_approx(stage.doors[1].position.x), "The doors start closed")
	var closed: Projection = stage.floor_mat.get_shader_parameter("glow")
	stage.reveal(5.1)
	check(is_equal_approx(stage.doors[0].position.x, -9.7) and is_equal_approx(stage.doors[1].position.x, 9.7), "The doors slide apart")
	var open: Projection = stage.floor_mat.get_shader_parameter("glow")
	check(closed.w.length() == 0 and open.w.length() > 0, "Light of the open doors comes in with them")
	check(closed.x == open.x and closed.y == open.y, "Lamps and windows stay as they are")
	stage.reveal(0)
	var dark: Projection = stage.floor_mat.get_shader_parameter("glow")
	check(dark.x.length() < open.x.length() * .05, "The lamps start dark")
	stage.reveal(1.7)


func _moods(stage: Node3D) -> void:
	var seen := []
	for i in 3:
		check(stage.LIGHTING[stage.lighting] == ["Studio", "Sunset", "Blue hour"][i], "Moods in their order")
		var glow: Projection = stage.floor_mat.get_shader_parameter("glow")
		check(not seen.has(glow), "Each mood mixes the light in its own way")
		seen.append(glow)
		var low_sun: bool = i == 1
		check((glow.z.length() > 0) == low_sun, "The sun shines in at sunset only")
		# Light that comes through the windows must be stopped by the walls; the lamps hang below the roof.
		check(bool(stage.key.shadow_caster_mask & Stage.BUILDING) == low_sun, "The walls stop the low sun, not the lamps")
		check(stage.key.light_cull_mask & Stage.GROUND, "The floor takes the shadows of the key light")
		stage.cycle_lighting()
	check(stage.lighting == 0, "Three moods and round again")


## Whatever stands before a wall fades together with its gallery, and the other side stays.
func _sides(stage: Node3D) -> void:
	for side in [-1, 1]:
		stage.clear_orbit(side * 18.0)
		for part: MeshInstance3D in stage.find_children("*", "MeshInstance3D", true, false):
			if not part.mesh is ArrayMesh or stage.service.is_ancestor_of(part):
				continue
			var box: AABB = part.global_transform * part.get_aabb()
			if box.size.x > 8 or absf(box.get_center().x) < 14:
				continue
			var gone: bool = not part.is_visible_in_tree()
			check(gone == (box.get_center().x * side > 0), "%s with the camera at %d" % [part.name, side * 18])
	stage.clear_orbit(0)


func _shade(stage: Node3D) -> void:
	stage.shade(root.find_world_3d())
	var finished := [false]
	stage.contact.changed.connect(func(): finished[0] = true)
	for lit: ShaderMaterial in [stage.floor_mat, stage._sky]:
		check(lit.get_shader_parameter("covered") == null, "Nothing reads the sheet while it is empty")
	for i in 40:
		stage.advance(.016)
		await process_frame
	check(finished[0], "The shade of the aircraft is worked out within 40 frames")
	check(stage.floor_mat.get_shader_parameter("covered") == stage.contact.sheet and stage.contact.sheet, "The floor reads it")
	check(stage._sky.get_shader_parameter("covered") == stage.contact.sheet, "The light on the belly of the aircraft reads it")


## The people of the crew stand at their posts, the driver in the seat and the fitter at the bench.
func _staff(stage: Node3D) -> void:
	var staff: Dictionary = stage.service.staff
	check(staff.size() == 4 and staff.has_all(["marshaller", "inspector", "driver", "fitter"]), "Four people besides the mechanic")
	check(stage.find_children("SignalArm", "", true, false).is_empty(), "The plain figures have left")
	for role: String in staff:
		var person: Node3D = staff[role]
		check(person.is_inside_tree() and person.role == role, "%s is at work" % role)
		if role != "driver":
			check(is_equal_approx(person.global_position.y, -2.0), "%s stands on the floor" % role)
		for part: VisualInstance3D in person.find_children("*", "VisualInstance3D", true, false):
			check(part is Light3D or part.layers & Stage.MOVING and not part.layers & (1 | Stage.BUILDING), "%s is lit as what moves: %s" % [role, part.name])
			check(role == "driver" or person.find_children("*", "MeshInstance3D", true, false).all(func(part): return part.layers & Stage.STANDING), "%s shades the floor" % role)
	var seat: Node3D = stage.service.tug.find_child("Seat", true, false)
	stage.service.clock = 0
	stage.advance(3.0)
	check(staff.driver.global_transform.is_equal_approx(seat.global_transform), "The driver rides on the seat")
	# Turned to the bench, near enough to work on it.
	check((staff.fitter.global_basis * Vector3.BACK).x > .99 and absf(staff.fitter.global_position.x - 17.5) < .05, "The fitter faces the bench")
	check(stage.galleries[1].is_ancestor_of(staff.fitter), "The fitter fades with the bench")
	var skeleton: Skeleton3D = staff.marshaller.skeleton
	var before: Array[Transform3D] = []
	for i in skeleton.get_bone_count():
		before.append(skeleton.get_bone_global_pose(i))
	stage.advance(.7)
	check(not before.all(func(pose): return pose.is_equal_approx(skeleton.get_bone_global_pose(before.find(pose)))), "The marshaller signals")
	# Nobody can be walked through; the driver is out of reach, in the tractor.
	for role in ["marshaller", "inspector"]:
		var at := Vector2(staff[role].global_position.x, staff[role].global_position.z)
		check(stage.service.footprints().any(func(area): return area.has_point(at)), "%s takes up room on the floor" % role)
