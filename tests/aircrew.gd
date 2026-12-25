extends SceneTree
## The pilots: their materials, the hose that stays plugged in, and how they sit in every aircraft.
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Fighter := preload("res://flight/missions/fighter.gd")
const Escape := preload("res://flight/ejection/escape.gd")
const LOOKS := {"FlightSuit": ["Suit", "Gear"], "FlightHelmet": ["Face", "Gear", "Visor"],
	"Seated": ["Suit", "Gear", "Face", "Visor"], "Hanging": ["Suit", "Gear", "Face", "Visor"]}

var failed := false


func check(result: bool, label: String) -> void:
	if not result:
		push_error(label)
		failed = true


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	_materials()
	_hose()
	_soles()
	for model: String in Aircraft.available() + (["Bundled"] as Array[String]):
		_seats(model)
	print("Aircrew: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func _mesh(file: String, part: String) -> Mesh:
	var scene: Node = load("res://models/%s.glb" % file).instantiate()
	var mesh: Mesh = scene.get_node(part).mesh
	scene.free()
	return mesh


func _materials() -> void:
	for part: String in LOOKS:
		var mesh := _mesh("aircrew" if part.begins_with("Flight") else "ejection", part)
		var used := []
		for i in mesh.get_surface_count():
			used.append(mesh.surface_get_material(i).resource_path)
		for look: String in LOOKS[part]:
			check("res://models/pilot/%s.tres" % look.to_lower() in used, "%s wears %s: %s" % [part, look, used])


# The far end of the hose moves with the body: turning the head must not pull it off the chest.
func _hose() -> void:
	var suit := _mesh("aircrew", "FlightSuit").get_faces()
	var mesh := _mesh("aircrew", "FlightHelmet")
	var plug := PackedVector3Array()
	var free := 0
	for i in mesh.get_surface_count():
		if not mesh.surface_get_material(i).resource_path.ends_with("gear.tres"):
			continue
		var data := mesh.surface_get_arrays(i)
		for k in data[Mesh.ARRAY_VERTEX].size():
			var hold: float = data[Mesh.ARRAY_TEX_UV2][k].x
			if hold > .99:
				plug.append(data[Mesh.ARRAY_VERTEX][k])
			elif hold < .01:
				free += 1
	check(plug.size() > 30 and free > 1000, "The hose is held at one end only: %d, %d" % [plug.size(), free])
	var jet := Aircraft.create("Falcon")
	root.add_child(jet)
	var effects := preload("res://flight/effects.gd").new()
	jet.add_child(effects)
	var trim := effects.trim
	var neck: Vector3 = trim.helmet.position
	var end := AABB(plug[0] + neck, Vector3.ZERO)
	for p in plug:
		end = end.expand(p + neck)
	var touching := 0
	for q in suit:
		touching += int(end.has_point(q))
	check(touching > 0, "It ends at the harness: %s" % end)
	var plane := preload("res://flight/motion.gd").new()
	plane.position.y = 900
	plane.roll = 1
	trim.animate(plane, 1)
	var turn: Vector2 = trim.helmet.get_instance_shader_parameter("turn")
	check(absf(trim.helmet.rotation.y) > .15 and turn.is_equal_approx(Vector2(trim.helmet.rotation.x, trim.helmet.rotation.y)),
		"The hose knows how the head turned")
	jet.free()


func _soles() -> void:
	check(absf(_mesh("ejection", "Hanging").get_aabb().position.y + Escape.LEGS) < .05, "The soles reach the ground")


# Metres from a point to the first surface in a direction.
func _reach(solids: Array, from: Vector3, way: Vector3) -> float:
	var best := INF
	for solid in solids:
		var stop: Dictionary = solid[0].intersect_ray(solid[1] * from, (solid[1].basis * way).normalized())
		if stop:
			best = minf(best, (solid[1].affine_inverse() * stop.position).distance_to(from))
	return best


# Enemy aircraft are one baked mesh each, with the same person in the same place.
func _enemy(model: String, trim: Node) -> void:
	var enemy := Fighter.pilot(model)
	check(enemy != null and enemy.mesh == trim.pilot.mesh and enemy.get_node("Helmet").mesh == trim.helmet.mesh,
		"The enemy %s has a pilot" % model)
	if enemy:
		check(enemy.transform.is_equal_approx(trim.pilot.transform) and enemy.get_node("Helmet").transform.is_equal_approx(trim.helmet.transform),
			"In the seat of the %s" % model)
		enemy.free()
	var skin := Fighter.mesh(model)
	for i in skin.get_surface_count() if ResourceLoader.exists(Aircraft.PATHS[model]) else 0:
		var paint := skin.surface_get_material(i)
		check(not paint is BaseMaterial3D or paint.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED,
			"One can see the pilot of the %s" % model)


# The back on the backrest, nothing of the seat in front of the chest, nothing of the jet in the helmet.
func _seats(model: String) -> void:
	var jet: Node3D = Aircraft.create(model) if model != "Bundled" else load("res://models/jet.glb").instantiate()
	root.add_child(jet)
	var necks := {}
	for part in ["Helmet", "RearHelmet"]:
		if jet.has_node(part):
			necks[part] = jet.get_node(part).global_position.y
	var effects := preload("res://flight/effects.gd").new()
	jet.add_child(effects)
	var trim := effects.trim
	if model in Fighter.PARTS:
		_enemy(model, trim)
	var plane := preload("res://flight/motion.gd").new()
	plane.position.y = 900
	for i in 20:
		trim.animate(plane, .1)
	var crew := [[trim.pilot, trim.helmet]]
	if trim.pilot.has_node("RearPilot"):
		crew.append([trim.pilot.get_node("RearPilot"), trim.pilot.get_node("RearPilot/RearHelmet")])
	var solids := []
	for part: MeshInstance3D in jet.find_children("*", "MeshInstance3D", true, false):
		if part.mesh and part.is_visible_in_tree() and part != trim.pilot and not trim.pilot.is_ancestor_of(part):
			var shape := part.mesh.generate_triangle_mesh()
			if shape:
				solids.append([shape, part.global_transform.affine_inverse()])
	for person in crew:
		var body: MeshInstance3D = person[0]
		var head: MeshInstance3D = person[1]
		var who := "%s %s" % [model, body.name]
		check(absf(head.global_basis.get_euler().x) < .12, who + " looks ahead, however far the seat leans")
		var own := body.mesh.generate_triangle_mesh()
		var ahead := -body.global_basis.z
		var buried := 0
		for x: float in [-.10, -.05, .05, .10]:
			for y: float in [-.15, -.05, .05, .15]:
				var from := body.global_transform * Vector3(x, y, -.4)
				var hit := own.intersect_ray(Vector3(x, y, -.4), Vector3.BACK)
				var chest: Vector3 = body.global_transform * hit.position
				for solid in solids:
					var stop: Dictionary = solid[0].intersect_ray(solid[1] * chest, (solid[1].basis * ahead).normalized())
					if stop and (solid[1].affine_inverse() * stop.position).distance_to(chest) < from.distance_to(chest) * .6:
						buried += 1
						break
		check(buried <= 1, "%s sits in front of the backrest: %d of 16 points are not" % [who, buried])
		var crown := head.global_position + Vector3.UP * .10
		var room := INF
		for solid in solids:
			var stop: Dictionary = solid[0].intersect_ray(solid[1] * crown, (solid[1].basis * Vector3.UP).normalized())
			if stop:
				room = minf(room, (solid[1].affine_inverse() * stop.position).distance_to(crown) + .10)
		check(room > .255, "%s has room above the helmet: %.3f m" % [who, room])
		check(absf(head.global_position.y - necks[head.name]) < .07, "%s looks out from the height of the exported seat" % who)
		_backrest(who, body, own, solids, model != "Bundled")
		_glass(who, head, solids)
	jet.free()


# Air between the back and the seat at five heights; a cushion gives way a little.
func _backrest(who: String, body: MeshInstance3D, own: TriangleMesh, solids: Array, straight: bool) -> void:
	var gaps := []
	for y: float in [-.25, -.15, -.05, .05, .15]:
		for x: float in [-.06, .06]:
			var chest: Vector3 = body.global_transform * own.intersect_ray(Vector3(x, y, -.6), Vector3.BACK).position
			var back: Vector3 = body.global_transform * own.intersect_ray(Vector3(x, y, .6), Vector3.FORWARD).position
			gaps.append(_reach(solids, chest, body.global_basis.z.normalized()) - chest.distance_to(back))
	var lean: float = (gaps[2] + gaps[3] - gaps[6] - gaps[7]) * .5
	check(not straight or absf(lean) < .06, "%s leans like the backrest: %.3f m" % [who, lean])
	gaps.sort()
	check(gaps[5] > -.075 and gaps[4] < .08, "%s has the back on the backrest: %.3f m" % [who, gaps[5]])


# Looking ahead and to both sides.
func _glass(who: String, head: MeshInstance3D, solids: Array) -> void:
	var skin := head.mesh.get_faces()
	var rest := head.rotation
	var deep := 0.0
	for turn: float in [0, .6, -.6]:
		head.rotation.y = rest.y + turn
		var middle := head.global_transform * Vector3(0, .13, 0)
		for i in range(0, skin.size(), 101):
			var out := head.global_transform * skin[i] - middle
			deep = maxf(deep, out.length() - _reach(solids, middle, out.normalized()))
	head.rotation = rest
	check(deep < .008, "%s touches nothing with the helmet: %.3f m" % [who, deep])
