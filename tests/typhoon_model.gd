extends SceneTree

const MODEL := "res://models/local/typhoon.glb"
const AXLES := {
	"Nose": Vector3(0, -1.753, -2.607),
	"Port": Vector3(-1.983, -1.615, 1.571),
	"Starboard": Vector3(1.983, -1.615, 1.571),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_airframe(jet: Node3D) -> void:
	var faces := 0
	for part in jet.get_children():
		if part.name.begins_with("Typhoon"):
			faces += part.mesh.get_faces().size() / 3
	check(faces == 20579, "Complete donor airframe plus two matching rails, no stores")
	for suffix in ["Body", "Deck", "Frame", "Windscreen", "Canopy", "Closed"]:
		var part := jet.get_node_or_null("Typhoon" + suffix) as MeshInstance3D
		check(part and part.transform.is_equal_approx(Transform3D.IDENTITY), "Typhoon " + suffix)
		if not part:
			continue
		var box := part.get_aabb()
		match suffix:
			"Body":
				check(absf(box.size.x - 10.83) < .01 and absf(box.size.z - 15.977) < .01,
					"Full span and fuselage")
				var paint := part.mesh.surface_get_material(0) as StandardMaterial3D
				check(paint and paint.albedo_texture and paint.normal_texture
					and paint.metallic_texture and paint.roughness_texture, "Original PBR paint")
				check_rails(part.mesh.get_faces())
			"Frame", "Canopy":
				check(box.position.z < -4.38 and box.end.z > -1.91 and box.end.y > 1.73,
					"Moving cockpit " + suffix)
			"Windscreen":
				check(box.position.z < -5.69 and box.end.z < -4.20, "Fixed windshield")
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var head := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot and head and not jet.has_node("RearPilot")
		and pilot.position.distance_to(Vector3(0, 1.30, -3.895)) < .001
		and (head.position - pilot.position).distance_to(Vector3(0, .243, -.03)) < .001,
		"Single pilot and neck pivot")


func check_rails(vertices: PackedVector3Array) -> void:
	for side in [-1, 1]:
		for rail: Vector3 in [Vector3(1.634, -.498, -.04), Vector3(2.650, -.464, 1.30),
				Vector3(3.656, -.423, 2.46), Vector3(4.486, -.324, 3.16)]:
			var front := false
			var rear := false
			for point in vertices:
				if absf(point.x * side - rail.x) > .05:
					continue
				var dz := point.z - rail.z
				if absf(point.y - rail.y - .0875 * dz) < .005:
					front = front or dz < -.7
					rear = rear or dz > .7
			check(front and rear, "Five-degree rail at x = %.3f" % (rail.x * side))


func check_controls(jet: Node3D) -> void:
	var pivots := {"Brake": Vector3(0, 1.31, -1.648), "Rudder": Vector3(0, 1.235, 5.753)}
	for side in ["Port", "Starboard"]:
		var sign_x := -1 if side == "Port" else 1
		pivots[side + "Canard"] = Vector3(sign_x * .55, .50, -4.97)
		pivots[side + "Elevon"] = Vector3(sign_x * 1.216, .066, 4.286)
	for name in pivots:
		var part := jet.get_node_or_null("Typhoon" + name) as MeshInstance3D
		check(part and part.position.distance_to(pivots[name]) < .001
			and part.get_aabb().size.z > .8, name + " control surface and hinge")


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
				check(part.position.distance_to(AXLES[leg]) < .002
					and absf(box.position.y + 2.0) < .001, leg + " grounded tire and axle")
			if suffix == "Gear":
				check(box.position.y < AXLES[leg].y and box.end.y > -.5, leg + " strut")
		if leg != "Nose":
			var lamp := jet.get_node_or_null(leg + "Gear/" + leg + "Lamp") as MeshInstance3D
			check(lamp and lamp.mesh.get_faces().size() == 30, leg + " landing lamp")
	check(vertices == 8676 * 3, "All deployed gear faces")


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(false, "Missing Typhoon model")
	else:
		var jet := (load(MODEL) as PackedScene).instantiate()
		check_airframe(jet)
		check_controls(jet)
		check_gear(jet)
		jet.free()
	quit(1 if failed else 0)
