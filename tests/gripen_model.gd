extends SceneTree

const MODEL := "res://models/local/gripen.glb"
const AXLES := {
	"Nose": Vector3(0, -1.804, -3.203),
	"Port": Vector3(-1.352, -1.681, 2.002),
	"Starboard": Vector3(1.352, -1.681, 2.002),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_airframe(jet: Node3D) -> void:
	var triangles := 0
	for suffix in ["Body", "Deck", "Frame", "Windscreen", "Canopy", "Closed"]:
		var part := jet.get_node_or_null("Gripen" + suffix) as MeshInstance3D
		check(part and part.transform.is_equal_approx(Transform3D.IDENTITY), "Gripen " + suffix)
		if not part:
			continue
		triangles += part.mesh.get_faces().size() / 3
		var box := part.get_aabb()
		match suffix:
			"Body":
				check(box.size.distance_to(Vector3(8.586, 3.714, 15.225)) < .01
					and absf(box.position.z + 7.612) < .002, "Full span, pylons and pitot")
				var paint := part.mesh.surface_get_material(0) as StandardMaterial3D
				check(part.mesh.get_surface_count() == 1 and paint and paint.albedo_texture
					and paint.normal_texture and paint.metallic_texture and paint.roughness_texture,
					"Original Gripen paint and nozzle share one PBR surface")
			"Frame", "Canopy":
				check(box.position.z < -3.56 and box.position.z > -3.64 and box.end.z > -1.89
					and box.end.y > .80, "Moving canopy, including crown strip: " + suffix)
			"Windscreen":
				check(box.position.z < -4.67 and box.end.z < -3.4, "Fixed windshield")
	check(triangles == 19739, "All airframe, cockpit, HUD, glass and closed cover faces")
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var head := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot and head and not jet.has_node("RearPilot")
		and pilot.position.distance_to(Vector3(0, .255, -3.015)) < .001
		and (head.position - pilot.position).distance_to(Vector3(0, .243, -.03)) < .001,
		"Single pilot and neck pivot")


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
				check(box.position.y < AXLES[leg].y and box.end.y > -.5,
					leg + " strut reaches the axle")
		var lamp := jet.get_node_or_null(leg + "Gear/" + leg + "Lamp") as MeshInstance3D
		check(lamp and lamp.mesh.get_faces().size() == 30, leg + " landing lamp")
	check(vertices == 9766 * 3, "All deployed gear faces")


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(false, "Missing Gripen model")
	else:
		var jet := (load(MODEL) as PackedScene).instantiate()
		check_airframe(jet)
		check_gear(jet)
		jet.free()
	quit(1 if failed else 0)
