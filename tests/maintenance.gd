extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Mirage := preload("res://flight/airframe/mirage_stores.gd")
const Rafale := preload("res://flight/airframe/rafale_stores.gd")
const Fishbed := preload("res://flight/airframe/fishbed_stores.gd")
var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	_test.call_deferred()


## Doors, struts and stores stay out of his head and back.
func _room(station: Node3D, jet: Node3D, model: String) -> void:
	var person: Node3D = station.person
	var zone := AABB(station.worker.global_position + Vector3(-1.1, .2, -.4), Vector3(1.6, 1.3, .8))
	var things: Array[MeshInstance3D] = []
	var shapes: Array[TriangleMesh] = []
	for mesh: MeshInstance3D in jet.find_children("*", "MeshInstance3D", true, false):
		if mesh.mesh and mesh.is_visible_in_tree() and (mesh.global_transform*mesh.get_aabb()).intersects(zone):
			var shape := mesh.mesh.generate_triangle_mesh()
			if shape:
				things.append(mesh)
				shapes.append(shape)
	for i in 8:
		station.advance(.6, 1)
		var place: Transform3D = person.skeleton.global_transform
		for bone in [["Head", Vector3(0, .09, .01), .10], ["Spine2", Vector3(0, .05, -.02), .09]]:
			var pose: Transform3D = person.skeleton.get_bone_global_pose(person.bones[bone[0]])
			var facing: Basis = pose.basis*person.rest[bone[0]].basis.inverse()
			var middle: Vector3 = place*(pose.origin + facing*bone[1])
			for way: Vector3 in [Vector3.UP, Vector3.LEFT, Vector3.RIGHT, Vector3.BACK, Vector3.FORWARD, Vector3(0, 1, 1).normalized(), Vector3(0, 1, -1).normalized()]:
				var end: Vector3 = middle + place.basis*(facing*way)*bone[2]
				for k in things.size():
					var inside := things[k].global_transform.affine_inverse()
					check(shapes[k].intersect_segment(inside*middle, inside*end).is_empty(),
						"%s: %s meets %s" % [model, things[k].name, bone[0]])


## Both hands stay on the wrench during the strokes and the look at the socket.
func _hold(station: Node3D, model: String) -> void:
	var person: Node3D = station.person
	var right := 0.0
	var left := 0.0
	var clear := INF
	for i in 48:
		station.advance(.1, 1)
		right = maxf(right, person.to_global(person.at("R").origin).distance_to(station.grip.global_position))
		left = maxf(left, person.at("L").origin.distance_to(person.wrench * person.BAR))
		# The toes, the knees and the head stay on this side of the wheel.
		for bone in ["L Toe0", "R Toe0", "L Calf", "R Calf", "Head"]:
			clear = minf(clear, station.axle.z - person.skeleton.get_bone_global_pose(person.bones[bone]).origin.z)
	check(right < .02, "%s: right hand %.3f m off the handle" % [model, right])
	check(left < .03, "%s: left hand %.3f m off the bar" % [model, left])
	check(clear > .10, "%s: only %.3f m between the mechanic and the wheel" % [model, clear])


## Whatever the player hangs above the wheel of the Mirage: he works below it, or waits beside it.
func _loads(station: Node3D, jet: Node3D) -> void:
	var full: int = Mirage.kit_for(jet).full
	var place: float = station.worker.global_position.x
	for outer in [Mirage.MAGIC, Mirage.GBU12, Mirage.JDAM_S]:
		for inner in Mirage.INNER + [0]:
			Mirage.apply(jet, full & ~(0xff << 28) | (inner << 28) | (outer << 32))
			for i in 20: # He takes his time to roll.
				station.advance(.1, 1)
			_room(station, jet, "Mirage with %s" % Mirage.KIT.labels[inner])
			var aside: float = station.worker.global_position.x - place
			check(aside > 1.4 and not station.lamp.visible if inner in [Mirage.JDAM_L, Mirage.GBU24] else is_zero_approx(aside) and station.lamp.visible,
				"Below %s he is %.2f m aside" % [Mirage.KIT.labels[inner], aside])
	Mirage.apply(jet, full)


## The Rafale has a tank or bombs on the wing and a missile at the fuselage, one on each side of him.
func _between(station: Node3D, jet: Node3D) -> void:
	var full: int = Rafale.kit_for(jet).full
	var place: float = station.worker.global_position.x
	for aft in Rafale.AFT:
		for inner in Rafale.INNER + [0]:
			Rafale.apply(jet, full & ~(0xff << 24) | (aft << 24) | (inner << 28))
			for i in 20:
				station.advance(.1, 1)
			_room(station, jet, "Rafale with %s and %s" % [Rafale.KIT.labels[aft], Rafale.KIT.labels[inner]])
			var aside: float = station.worker.global_position.x - place
			check(is_zero_approx(aside) and station.lamp.visible, "Below %s he works on" % Rafale.KIT.labels[inner])
	Rafale.apply(jet, full)


## The stores of the MiG-21 hang right above the wheel: he bends below all but the large rocket pod.
func _below(station: Node3D, jet: Node3D) -> void:
	var full: int = Fishbed.kit_for(jet).full
	var place: float = station.worker.global_position.x
	for i in Fishbed.INNER.size():
		var inner: int = Fishbed.INNER[i]
		Fishbed.apply(jet, full & 0xfff | (inner << 12) | (Fishbed.OUTER[i] << 16))
		for n in 20:
			station.advance(.1, 1)
		_room(station, jet, "MiG-21 with %s" % Fishbed.label_of(3, inner))
		var aside: float = station.worker.global_position.x - place
		check(aside > 1.4 and not station.lamp.visible if inner == Fishbed.UB32 else is_zero_approx(aside) and station.lamp.visible,
			"Below %s he works on, beside the large pod he waits: %.2f" % [Fishbed.label_of(3, inner), aside])
	Fishbed.apply(jet, full)


func _test() -> void:
	var station := preload("res://flight/director/maintenance.gd").new()
	root.add_child(station)
	var person: Node3D = station.person
	var choices := Aircraft.available()
	choices.append("Bundled")
	for model in choices:
		var jet := preload("res://models/jet.glb").instantiate() if model == "Bundled" else Aircraft.create(model)
		root.add_child(jet)
		var effects := preload("res://flight/effects.gd").new()
		jet.add_child(effects)
		var trim := effects.trim
		trim.extension = 1.0
		trim.update(1, true, 0, false)
		if trim.airframe == "Eagle":
			jet.position.y += .32
			trim.gear.position.y -= .32
		var wheel: MeshInstance3D = trim.gear.get_node("StarboardGear/Wheel")
		var hub := wheel.to_global(Vector3.RIGHT * wheel.get_aabb().end.x)
		station.fit(trim)
		var start: Vector3 = station.worker.global_position
		var grip: Vector3 = station.grip.global_position
		check(person.is_visible_in_tree() and station.lamp.is_visible_in_tree()
			and is_equal_approx(start.y, -2.0) and start.x > hub.x,
			model + ": mechanic working on the outboard side")
		var hand: Vector3 = person.to_global(person.at("R").origin)
		station.advance(.33, 1)
		check(hand.distance_to(person.to_global(person.at("R").origin)) > .08 and grip.distance_to(station.grip.global_position) > .08,
			model + ": visible wrench stroke")
		check(station.socket.global_position.distance_to(hub) < .02,
			model + ": socket stays on the axle")
		_hold(station, model)
		_room(station, jet, model)
		if model == "Mirage":
			_loads(station, jet)
		if model == "Rafale":
			_between(station, jet)
		if model == "Fishbed":
			_below(station, jet)
		station.fit(trim)
		station.advance(.33, 1)
		station.advance(3.2, 1)
		check(station.socket.global_position.x > hub.x + .08,
			model + ": pulls the socket away to inspect the wheel")
		station.advance(.8, .5)
		check(station.worker.global_position.x > start.x + .5, model + ": rolling clear")
		station.advance(.85, 0)
		check(station.worker.global_position.x > start.x + 2 and
			station.socket.global_position.x > hub.x + 2 and not station.lamp.visible,
			model + ": equipment clear and lamp off before ignition")
		jet.free()
	print("Hangar maintenance: ", choices, " FAILED" if failed else " OK")
	quit(1 if failed else 0)
