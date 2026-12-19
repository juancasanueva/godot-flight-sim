extends SceneTree

const MODEL := "res://models/local/mirage.glb"
const AXLES := {
	"Nose": Vector3(0, -1.811, -3.173),
	"Port": Vector3(-1.669, -1.632, 1.805),
	"Starboard": Vector3(1.669, -1.632, 1.805),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_airframe(jet: Node3D) -> void:
	var vertices := 0
	for part in jet.get_children():
		if part.name.begins_with("Mirage"):
			vertices += part.mesh.get_faces().size()
	check(vertices == 21826 * 3, "All donor faces including empty pylons, no stores")
	for suffix in ["Body", "Deck", "Frame", "Canopy", "Windscreen", "Closed"]:
		var part := jet.get_node_or_null("Mirage" + suffix) as MeshInstance3D
		check(part and part.transform.is_equal_approx(Transform3D.IDENTITY), "Mirage " + suffix)
		if not part:
			continue
		var box := part.get_aabb()
		match suffix:
			"Body":
				check(absf(box.size.x - 9.118) < .01 and absf(box.size.z - 14.367) < .01,
					"Original wingspan and length")
				var paint := part.mesh.surface_get_material(0) as StandardMaterial3D
				check(paint and paint.albedo_texture and paint.normal_texture
					and paint.metallic_texture and paint.roughness_texture, "Original PBR paint")
				check_rails(part.mesh.get_faces())
			"Frame", "Canopy":
				check(box.position.z < -3.53 and box.end.z > -2.34 and box.end.y > .99,
					"Moving " + suffix)
			"Windscreen":
				check(box.position.z < -4.49 and box.end.z < -3.43, "Fixed windshield")
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var head := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot and head and not jet.has_node("RearPilot")
		and pilot.position.distance_to(Vector3(0, .475, -3.095)) < .001
		and (head.position - pilot.position).distance_to(Vector3(0, .243, -.03)) < .001,
		"Single pilot and neck pivot")


func check_rails(vertices: PackedVector3Array) -> void:
	for side in [-1, 1]:
		for foot: Vector3 in [Vector3(.722, -.696, -1.857), Vector3(.822, -.682, 2.361),
				Vector3(2.342, -.725, 3.588), Vector3(3.325, -.743, 1.462)]:
			foot.x *= side
			var found := false
			for point in vertices:
				if point.distance_to(foot) < .07:
					found = true
					break
			check(found, "Original pylon at " + str(foot))


func check_controls(jet: Node3D) -> void:
	var pivots := {"Rudder": Vector3(0, 1.175, 5.737),
		"PortElevon": Vector3(-.87, -.215, 4.147), "StarboardElevon": Vector3(.87, -.215, 4.147)}
	for name in pivots:
		var part := jet.get_node_or_null("Mirage" + name) as MeshInstance3D
		check(part and part.position.distance_to(pivots[name]) < .001
			and part.get_aabb().size.z > .9, name + " control surface and hinge")
		if name == "Rudder" and part:
			check((part.transform * part.get_aabb()).end.y < 2.64, "Fixed fin cap stays on body")


func check_gear(jet: Node3D) -> void:
	var vertices := 0
	for leg in AXLES:
		for suffix in ["Gear", "Wheel", "Door"]:
			var part := jet.get_node_or_null(leg + suffix) as MeshInstance3D
			check(part != null, leg + suffix)
			if not part:
				continue
			vertices += part.mesh.get_faces().size()
			var box := part.transform * part.get_aabb()
			if suffix == "Wheel":
				check(part.position.distance_to(AXLES[leg]) < .003
					and absf(box.position.y + 2.0) < .001, leg + " grounded tire and axle")
			if suffix == "Gear":
				check(box.position.y < AXLES[leg].y and box.end.y > -.5, leg + " strut")
	var lamps := jet.get_node_or_null("NoseGear/NoseLamp") as MeshInstance3D
	check(lamps and lamps.mesh.get_faces().size() == 16 * 3, "Twin landing lights")
	check(vertices == 9152 * 3, "All deployed gear faces")


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(false, "Missing Mirage model")
	else:
		var jet := (load(MODEL) as PackedScene).instantiate()
		check_airframe(jet)
		check_controls(jet)
		check_gear(jet)
		jet.free()
	quit(1 if failed else 0)
