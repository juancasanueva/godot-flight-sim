extends SceneTree

const MODEL := "res://models/local/raptor.glb"
const AXLES := {
	"Nose": Vector3(0, -1.723, -3.835),
	"Port": Vector3(-1.580, -1.565, 2.208),
	"Starboard": Vector3(1.580, -1.565, 2.208),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_airframe(jet: Node3D) -> void:
	var triangles := {"Body": 26604, "Canopy": 136, "Frame": 58, "Deck": 1522, "Closed": 376}
	for suffix in triangles:
		var part := jet.get_node_or_null("Raptor" + suffix) as MeshInstance3D
		check(part and part.transform.is_equal_approx(Transform3D.IDENTITY)
			and part.mesh.get_faces().size() == 3 * triangles[suffix], "F-22 geometry: " + suffix)
		if not part:
			continue
		var box := part.get_aabb()
		match suffix:
			"Body":
				check(absf(box.size.x - 13.506) < .01 and absf(box.position.z + 9.46) < .01
					and absf(box.end.z - 9.46) < .01, "Centered, full-span Raptor")
				var paint := part.mesh.surface_get_material(0) as StandardMaterial3D
				check(part.mesh.get_surface_count() == 1 and paint and paint.albedo_texture
					and paint.normal_texture and paint.metallic_texture and paint.roughness_texture,
					"Original F-22 finish and PBR maps")
			"Canopy", "Frame":
				check(absf(box.position.z + 6.938) < .01 and absf(box.end.z + 3.906) < .01
					and absf(box.size.x - .964) < .01, "Full moving bubble: " + suffix)
			"Deck":
				check(part.mesh.get_surface_count() == 3 and box.size.x > 12.7,
					"Fixed cockpit, HUD and wing lenses")
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var helmet := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot and helmet and not jet.has_node("RearPilot")
		and pilot.position.distance_to(Vector3(0, .88, -5.36)) < .001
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
					and absf((part.transform * part.get_aabb()).position.y + 2.0) < .002,
					leg + " tire centered on axle and grounded")
			elif suffix == "Gear":
				check(is_zero_approx(part.position.x) == (leg == "Nose"),
					leg + " folding pivot")
	check(vertices == 12356 * 3, "Complete deployed undercarriage")
	var lamps := jet.get_node_or_null("NoseGear/NoseLamp") as MeshInstance3D
	check(lamps and lamps.mesh.get_faces().size() == 20 * 3, "Both lamps ride on the nose strut")


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(OS.get_environment("BAY_REQUIRE_RAPTOR") != "1", "Install the local F-22")
	else:
		var scene := load(MODEL) as PackedScene
		var jet := scene.instantiate()
		check_airframe(jet)
		check_gear(jet)
		jet.free()
	quit(1 if failed else 0)
