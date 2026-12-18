extends SceneTree

const MODEL := "res://models/local/lightning.glb"
const AXLES := {
	"Nose": Vector3(0, -1.722, -3.781),
	"Port": Vector3(-2.172, -1.564, 2.077),
	"Starboard": Vector3(2.172, -1.564, 2.069),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_airframe(jet: Node3D) -> void:
	var triangles := {"Body": 18220, "Canopy": 622, "Frame": 985, "Deck": 2493, "Closed": 458}
	for suffix in triangles:
		var part := jet.get_node_or_null("Lightning" + suffix) as MeshInstance3D
		check(part and part.transform.is_equal_approx(Transform3D.IDENTITY)
			and part.mesh.get_faces().size() == 3 * triangles[suffix], "F-35 geometry: " + suffix)
		if not part:
			continue
		var box := part.get_aabb()
		match suffix:
			"Body":
				check(absf(box.size.x - 13.159) < .01 and absf(box.position.z + 7.865) < .01
					and absf(box.end.z - 7.865) < .01, "Centered, full-span Lightning")
				var paint := part.mesh.surface_get_material(0) as StandardMaterial3D
				check(part.mesh.get_surface_count() == 1 and paint and paint.albedo_texture
					and paint.normal_texture and paint.metallic_texture and paint.roughness_texture,
					"Original F-35 finish and PBR maps")
			"Canopy", "Frame":
				check(box.position.z < -6.03 and absf(box.end.z + 3.111) < .01
					and box.size.y > .74 and absf(box.size.x - 1.121) < .01,
					"Full forward-opening canopy: " + suffix)
			"Deck":
				check(box.size.x > 13 and box.position.z < -6.67 and box.end.y > 1.57,
					"Fixed wing lenses, nose sensor and headrest")
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var helmet := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot and helmet and not jet.has_node("RearPilot")
		and pilot.position.distance_to(Vector3(0, 1.10, -4.47)) < .001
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
			vertices += part.mesh.get_faces().size()
			if suffix == "Wheel":
				check(part.position.distance_to(AXLES[leg]) < .002
					and absf((part.transform * part.get_aabb()).position.y + 2.0) < .001,
					leg + " tire centered on axle and grounded")
				check(part.get_aabb().size.x > (.63 if leg == "Nose" else .25),
					leg + " tire width including both nose wheels")
			elif suffix == "Gear":
				check(is_zero_approx(part.position.x) == (leg == "Nose")
					and (part.transform * part.get_aabb()).position.y < AXLES[leg].y,
					leg + " strut reaches the axle")
	check(vertices == 14041 * 3, "Complete deployed undercarriage")
	var lamp := jet.get_node_or_null("NoseGear/NoseLamp") as MeshInstance3D
	check(lamp and lamp.mesh.get_faces().size() == 6, "Landing light rides on the nose strut")


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(OS.get_environment("BAY_REQUIRE_LIGHTNING") != "1", "Install the local F-35")
	else:
		var scene := load(MODEL) as PackedScene
		var jet := scene.instantiate()
		check_airframe(jet)
		check_gear(jet)
		jet.free()
	quit(1 if failed else 0)
