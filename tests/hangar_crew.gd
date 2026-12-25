extends SceneTree
## The ground crew: size, feet on the floor, movement without jumps, hands on what they hold.

const CREW := preload("res://flight/director/crew.gd")
const STEP := 1.0/20

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	for role: String in CREW.ROLES:
		var person: Node3D = CREW.person(role)
		root.add_child(person)
		check(person.role == role and person.is_visible_in_tree(), role + ": exists")
		_size(person)
		_movement(person)
		person.free()
	_marshaller()
	_inspector()
	_driver()
	_fitter()
	_lights()
	_surfaces()
	print("Hangar crew: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


## Lowest and highest point of the clothed body, posed or as it was modelled.
func _span(person: Node3D, posed: bool) -> Vector2:
	var skeleton: Skeleton3D = person.skeleton
	var span := Vector2(INF, -INF)
	for mesh: MeshInstance3D in skeleton.find_children("*", "MeshInstance3D", true, false):
		if not mesh.skin:
			continue
		var moves: Array[Transform3D] = []
		for i in mesh.skin.get_bind_count():
			var bone := mesh.skin.get_bind_bone(i)
			if bone < 0:
				bone = skeleton.find_bone(mesh.skin.get_bind_name(i))
			var pose := skeleton.get_bone_global_pose(bone) if posed else skeleton.get_bone_global_rest(bone)
			moves.append(pose*mesh.skin.get_bind_pose(i))
		for surface in mesh.mesh.get_surface_count():
			var arrays := mesh.mesh.surface_get_arrays(surface)
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var joints: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
			var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
			var each := joints.size()/points.size()
			for p in points.size():
				var y := 0.0
				for k in each:
					if weights[p*each + k] > 0:
						y += (moves[joints[p*each + k]]*points[p]).y*weights[p*each + k]
				span = Vector2(minf(span.x, y), maxf(span.y, y))
	return span


func _size(person: Node3D) -> void:
	var role: String = person.role
	var tall := _span(person, false)
	check(tall.y - tall.x > 1.6 and tall.y - tall.x < 1.95, "%s: %.2f m tall" % [role, tall.y - tall.x])
	# The driver has the origin on the seat and the pedals .36 below it.
	var floor_ := -.36 if role == "driver" else 0.0
	for part in 3:
		person.advance(person.period*.31)
		var low := _span(person, true).x
		check(absf(low - floor_) < (.03 if role == "driver" else .01), "%s: soles at %.3f m" % [role, low])


func _pose(person: Node3D) -> PackedVector3Array:
	var pose := PackedVector3Array()
	for bone in ["Head", "Spine2", "L Hand", "R Hand", "L Forearm", "R Forearm", "L Foot", "R Foot"]:
		pose.append(person.skeleton.get_bone_global_pose(person.bones[bone]).origin)
	return pose


func _gap(a: PackedVector3Array, b: PackedVector3Array) -> float:
	var gap := 0.0
	for i in a.size():
		gap = maxf(gap, a[i].distance_to(b[i]))
	return gap


func _movement(person: Node3D) -> void:
	var role: String = person.role
	person.advance(-person.clock)
	var start := _pose(person)
	var last := start
	var travel := 0.0
	var fastest := 0.0
	var short := 0.0
	var steps := ceili(person.period/STEP)
	for i in steps:
		person.advance(person.period/steps)
		var now := _pose(person)
		travel = maxf(travel, _gap(now, start))
		fastest = maxf(fastest, _gap(now, last)/(person.period/steps))
		short = maxf(short, person.short)
		last = now
	check(short < .005, "%s: a limb misses its place by %.3f m" % [role, short])
	check(travel > .01, role + ": the body moves")
	check(fastest < 3.0, "%s: a jump of %.1f m/s" % [role, fastest])
	check(_gap(last, start) < .001, "%s: the loop ends %.3f m from its start" % [role, _gap(last, start)])


## Largest distance of a hand from its place during the whole loop.
func _worst(person: Node3D, side: String, distance: Callable) -> float:
	var worst := 0.0
	for i in 60:
		person.advance(person.period/60)
		worst = maxf(worst, distance.call(person.at(side)))
	return worst


func _marshaller() -> void:
	var person: Node3D = CREW.person("marshaller")
	root.add_child(person)
	var high := 0.0
	for side: String in ["L", "R"]:
		var wand: MeshInstance3D = person.held["Wand" + side]
		check(_worst(person, side, func(hand): return hand.origin.distance_to(wand.position)) < .02,
			"marshaller: a wand in the closed hand " + side)
	for i in 60:
		person.advance(person.period/60)
		high = maxf(high, person.at("L").origin.y)
	check(high > 1.45, "marshaller: raises the wands to signal")
	person.free()


func _inspector() -> void:
	var person: Node3D = CREW.person("inspector")
	root.add_child(person)
	var board: MeshInstance3D = person.held["Board"]
	var box := board.get_aabb()
	var off := func(hand: Transform3D) -> float:
		var p: Vector3 = board.transform.affine_inverse()*hand.origin
		return p.distance_to(p.clamp(box.position, box.end))
	check(_worst(person, "L", off) < .03, "inspector: the left hand holds the board")
	var up := -1.0
	var down := 1.0
	for i in 60:
		person.advance(person.period/60)
		var head: Basis = person.skeleton.get_bone_global_pose(person.bones["Head"]).basis*person.rest["Head"].basis.inverse()
		up = maxf(up, head.z.normalized().y)
		down = minf(down, head.z.normalized().y)
	check(up > .1 and down < -.3, "inspector: reads the board and looks up (%.2f to %.2f)" % [down, up])
	person.free()


func _driver() -> void:
	var person: Node3D = CREW.person("driver")
	root.add_child(person)
	check(CREW.WHEEL.is_equal_approx(Vector3(0, .21, .42)) and is_equal_approx(CREW.WHEEL_RADIUS, .19),
		"driver: agreed place of the steering wheel")
	# The rim is tilted towards the driver: its near edge is the lower one.
	var plane := Basis(Vector3.RIGHT, -deg_to_rad(35))
	for side: String in ["L", "R"]:
		var worst := _worst(person, side, func(hand: Transform3D) -> float:
			var p: Vector3 = plane.inverse()*(hand.origin - CREW.WHEEL)
			return Vector2(Vector2(p.x, p.z).length() - CREW.WHEEL_RADIUS, p.y).length())
		check(worst < .02, "driver: hand %s %.3f m off the steering wheel" % [side, worst])
		var foot: Vector3 = person.skeleton.get_bone_global_pose(person.bones[side + " Foot"]).origin
		check(foot.z > .5 and foot.y < -.2, "driver: foot %s on the pedals" % side)
	person.free()


func _fitter() -> void:
	var person: Node3D = CREW.person("fitter")
	root.add_child(person)
	for item in [["L", "Valve"], ["R", "Screwdriver"]]:
		var thing: MeshInstance3D = person.held[item[1]]
		var worst := _worst(person, item[0], func(hand): return hand.origin.distance_to(thing.position))
		check(worst < .03, "fitter: holds the " + item[1])
		check(thing.position.y > .95 and thing.position.y < 1.35, "fitter: works above the bench")
	person.free()


func _lights() -> void:
	for role in ["marshaller", "mechanic"]:
		var person: Node3D = CREW.person(role)
		root.add_child(person)
		check(not person.glow.is_empty() and person.glow[0].emission_energy_multiplier > 0, role + ": lit")
		person.light(false)
		check(person.glow.all(func(m): return m.emission_energy_multiplier == 0), role + ": lights out")
		check(role != "mechanic" or not person.lamp.visible, "mechanic: head lamp off")
		person.free()


func _surfaces() -> void:
	var count := 0
	for file in ResourceLoader.list_directory(CREW.FOLDER):
		if not file.ends_with(".webp"):
			continue
		var texture: Texture2D = load(CREW.FOLDER + file)
		var image := texture.get_image()
		check(image != null and image.has_mipmaps() and image.is_compressed(), file + ": compressed, with mipmaps")
		check(maxi(texture.get_width(), texture.get_height()) <= 2048, file + ": no larger than 2048")
		count += 1
	check(count > 40, "all textures are present")
	for role: String in CREW.ROLES:
		for part in ["body", "head"]:
			for kind in ["", "_normal", "_orm"]:
				check(ResourceLoader.exists("%s%s_%s%s.webp" % [CREW.FOLDER, role, part, kind]), "%s: %s%s" % [role, part, kind])
