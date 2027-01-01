extends SceneTree
## The landing gear of the MiG-21bis on its own: closed bays, the whole way down, and a loaded strut.

const MODEL := "res://models/local/fishbed.glb"
const Leg := preload("res://flight/airframe/fishbed_gear.gd")

var failed := false
var legs := {}


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func box(part: MeshInstance3D) -> AABB:
	var place := part.global_transform
	var faces := part.mesh.get_faces()
	var found := AABB(place * faces[0], Vector3.ZERO)
	for p in faces:
		found = found.expand(place * p)
	return found


func point(part: Node3D) -> Vector3:
	return part.global_position


func down() -> void:
	for label in legs:
		var leg: Node3D = legs[label]
		leg.deploy(1.0)
		leg.roll(0.0, 0.0, true, 0.0)
		check(absf(box(leg.wheel).position.y + 2.0) < .002, label + " tyre on the ground %.4f" % box(leg.wheel).position.y)
		check(leg.strut.basis.is_equal_approx(Basis.IDENTITY) and leg.door.basis.is_equal_approx(Basis.IDENTITY)
			and leg.parts.Ram.basis.is_equal_approx(Basis.IDENTITY), label + " parked as modelled")
	var main: Node3D = legs.Starboard
	check(absf(main.radius - .40) < .002 and absf(legs.Nose.radius - .25) < .002, "Tyres of 800 and 500 mm")
	check(absf(point(main.wheel).x - 1.3606) < .002 and absf(point(legs.Port.wheel).x + 1.3606) < .002, "Track")


func up() -> void:
	for label in legs:
		var leg: Node3D = legs[label]
		leg.deploy(0.0)
		check(not leg.wheel.visible and not leg.parts.Ram.visible and leg.strut.visible and leg.door.visible,
			label + ": only the closed skin shows")
		check(leg.door.transform.basis.get_euler().length() > 1.6, label + " door swung")
	check(not legs.Nose.wells.visible, "No wells behind closed doors")
	# Wheels upright between the intake and the skin, the nose wheel flat in its bay.
	var tyre := box(legs.Starboard.wheel)
	check(tyre.position.x > .29 and tyre.end.x < .53 and tyre.position.y > -.78 and tyre.end.y < .09
		and tyre.position.z > -.19 and tyre.end.z < .72, "Main wheel in the fuselage %s" % tyre)
	tyre = box(legs.Nose.wheel)
	check(tyre.position.y > -.91 and tyre.end.y < -.36 and tyre.position.z > -4.84 and tyre.end.z < -4.2,
		"Nose wheel in its bay %s" % tyre)
	var door := box(legs.Starboard.door)
	check(door.position.y > -.81 and door.end.y < -.37 and door.position.x > .28 and door.end.x < .67, "Wheel door closed %s" % door)
	var leaf := box(legs.Nose.door)
	check(leaf.position.x > -.01 and leaf.end.x < .20 and leaf.position.y > -.92, "Nose door closed %s" % leaf)
	var plate := box(legs.Starboard.strut)
	check(plate.position.y > -.44 and plate.end.y < .05, "Leg inside the wing %s" % plate)


func travel() -> void:
	var main: Node3D = legs.Starboard
	var before := {}
	for i in 201:
		var extension := i / 200.0
		for label in legs:
			var leg: Node3D = legs[label]
			leg.deploy(extension)
			check(leg.wheel.visible == (i > 0), label + " wheel shows on the way")
			for part in [leg.wheel, leg.door, leg.parts.Ram, leg.parts.Rod]:
				var at := point(part)
				if before.has(part):
					check(at.distance_to(before[part]) < .025, "%s jumps at %.3f" % [part.name, extension])
				before[part] = at
			check(point(leg.wheel).y - leg.radius > -2.02, label + " hardly reaches below its parked height")
			# Each ram points at its lug.
			var pin: Vector3 = leg.parts.Ram.position
			var aim: Vector3 = leg.parts.Ram.basis * (leg.rest.Rod - leg.rest.Ram)
			check(aim.normalized().dot(pin.direction_to(leg.parts.Rod.position)) > .99999, label + " ram")
		check(absf(main.wheel.basis.x.dot(Vector3.RIGHT)) > .9999, "Main wheel upright all the way")
		check((point(legs.Port.wheel) * Vector3(-1, 1, 1)).distance_to(point(main.wheel)) < .001
			and (point(legs.Port.parts.DoorRod) * Vector3(-1, 1, 1)).distance_to(point(main.parts.DoorRod)) < .001, "Both sides alike")
		check((point(main.parts.LowerLink) - point(main.parts.UpperLink)).length() < .402, "Torque links hold together")
	for leg: Node3D in legs.values():
		leg.deploy(.15)
		check(is_equal_approx(leg.folded, 1.0) and leg.door.rotation.length() < 1.2, leg.name + " waits for its doors")


func load_up() -> void:
	for leg: Node3D in legs.values():
		leg.deploy(1.0)
		var axle: Vector3 = leg.wheel.position
		var hub: Vector3 = leg.parts.Piston.position
		leg.roll(.1, 10.0, true, .10)
		check((leg.wheel.position - axle).is_equal_approx(Vector3.UP * .10)
			and (leg.parts.Piston.position - hub).is_equal_approx(Vector3.UP * .10), leg.name + " strut pressed in")
		check(absf(leg.wheel.rotation.x - wrapf(-1.0 / leg.radius, -PI, PI)) < .001, leg.name + " wheel rolls")
	# The knee goes out, and both links still end on it.
	for side in ["Port", "Starboard"]:
		var leg: Node3D = legs[side]
		var upper: Node3D = leg.parts.UpperLink
		var lower: Node3D = leg.parts.LowerLink
		var knee: Vector3 = Leg.KNEE * Vector3(leg.side, 1, 1)
		var a: Vector3 = upper.transform * (knee - leg.position - leg.rest.UpperLink)
		var b: Vector3 = lower.transform * (knee - leg.position - leg.rest.LowerLink)
		check(a.distance_to(b) < .001, side + " knee %s %s" % [a, b])
		check((a + leg.position - knee).length() > .05 and absf(a.x + leg.position.x) > absf(knee.x), side + " knee gives way outward")
	legs.Nose.deploy(0.0)
	check(legs.Nose.sink == 0.0, "No load in the bay")


func _initialize() -> void:
	var jet := (load(MODEL) as PackedScene).instantiate() as Node3D
	root.add_child(jet)
	var trim := Node3D.new()
	jet.add_child(trim)
	await process_frame
	for label in ["Nose", "Port", "Starboard"]:
		var leg := Leg.new()
		trim.add_child(leg)
		leg.attach(jet, trim, label)
		legs[label] = leg
	down()
	up()
	travel()
	load_up()
	print("Fishbed gear: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
