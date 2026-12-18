extends SceneTree

const MODEL := "res://models/local/widow.glb"
const AXLES := {
	"Nose": Vector3(0, -1.747, -5.697),
	"Port": Vector3(-1.992, -1.651, 1.704),
	"Starboard": Vector3(1.992, -1.651, 1.704),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_airframe(jet: Node3D) -> void:
	var cockpit := 0
	for suffix in ["Body", "Canopy", "Windscreen", "Frame", "Deck", "Closed"]:
		var part := jet.get_node_or_null("Widow" + suffix) as MeshInstance3D
		check(part and part.transform.is_equal_approx(Transform3D.IDENTITY), "YF-23 " + suffix)
		if not part:
			continue
		var triangles := part.mesh.get_faces().size() / 3
		var box := part.get_aabb()
		match suffix:
			"Body":
				check(triangles == 10904 and absf(box.size.x - 13.269) < .01
					and absf(box.position.z + 10.275) < .01 and absf(box.end.z - 10.275) < .01,
					"Centered, full-span YF-23")
				var paint := part.mesh.surface_get_material(0) as StandardMaterial3D
				check(part.mesh.get_surface_count() == 1 and paint and paint.albedo_texture
					and paint.normal_texture and paint.metallic_texture and paint.roughness_texture,
					"Original paint and PBR maps")
			"Canopy":
				check(triangles == 292 and box.position.z > -6.49 and box.end.z > -4.58,
					"Moving rear glass")
			"Windscreen":
				check(triangles == 114 and box.position.z < -7.74 and box.end.z < -6.49,
					"Fixed windscreen")
			"Frame":
				cockpit += triangles
				check(box.position.z > -6.54 and box.end.z > -4.56
					and box.position.y > .85 and box.size.x > 1, "Moving bow and side rails only")
			"Deck":
				cockpit += triangles
				check(part.mesh.get_surface_count() == 3 and box.position.z < -7.7
					and box.end.y > 1.47, "Fixed cockpit, headrest, HUD and lenses")
			"Closed":
				check(triangles == 20, "Flush bay covers")
	check(cockpit == 4016 + 28 + 120, "Complete cockpit, HUD and lenses")
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var helmet := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot and helmet and not jet.has_node("RearPilot")
		and pilot.position.distance_to(Vector3(0, 1.05, -6.06)) < .001
		and (helmet.position - pilot.position).distance_to(Vector3(0, .243, -.03)) < .001,
		"Single pilot and neck pivot")


func check_gear(jet: Node3D) -> void:
	var vertices := 0
	for leg in AXLES:
		for suffix in ["Gear", "Wheel", "Door"]:
			var part := jet.get_node_or_null(leg + suffix) as MeshInstance3D
			check(part != null, leg + suffix)
			if not part:
				continue
			var count := part.mesh.get_faces().size()
			vertices += count
			var box := part.transform * part.get_aabb()
			match suffix:
				"Wheel":
					check(count == 476 * 3 and part.position.distance_to(AXLES[leg]) < .002
						and absf(box.position.y + 2) < .002, leg + " tire centered and grounded")
				"Gear":
					check(box.position.y < AXLES[leg].y and box.end.y > 0
						and is_zero_approx(part.position.x) == (leg == "Nose"),
						leg + " strut reaches from bay to axle")
				"Door":
					check(box.position.y > -.8 and box.size.z > 2, leg + " separate bay door")
	check(vertices == 11690 * 3, "Complete deployed undercarriage")


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(OS.get_environment("BAY_REQUIRE_WIDOW") != "1", "Install the local YF-23")
	else:
		var scene := load(MODEL) as PackedScene
		var jet := scene.instantiate()
		check_airframe(jet)
		check_gear(jet)
		jet.free()
	quit(1 if failed else 0)
