extends SceneTree

const MODEL := "res://models/local/felon.glb"
const AXLES := {
	"Nose": Vector3(0, -1.697, -3.519),
	"Port": Vector3(-2.527, -1.512, 2.571),
	"Starboard": Vector3(2.527, -1.512, 2.571),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_airframe(jet: Node3D) -> void:
	var triangles := {
		"Body": 16780, "Canopy": 326, "Windscreen": 286, "Frame": 965, "Deck": 2468, "TailLens": 76, "Closed": 376
	}
	for suffix in triangles:
		var part := jet.get_node_or_null("Felon" + suffix) as MeshInstance3D
		check(part and part.transform.is_equal_approx(Transform3D.IDENTITY)
			and part.mesh.get_faces().size() == 3 * triangles[suffix], "Su-57 geometry: " + suffix)
		if not part:
			continue
		var box := part.get_aabb()
		match suffix:
			"Body":
				check(absf(box.size.x - 14.170) < .01 and absf(box.position.z + 9.795) < .01
					and absf(box.end.z - 9.795) < .01, "Centered, full-span Su-57")
				var paint := part.mesh.surface_get_material(0) as StandardMaterial3D
				check(part.mesh.get_surface_count() == 1 and paint and paint.albedo_texture
					and paint.normal_texture and paint.metallic_texture and paint.roughness_texture,
					"Original Su-57 finish and PBR maps")
			"Canopy", "Frame":
				check(box.position.z > -6 and box.end.z > -4.9 and box.size.x > 1,
					"Rear bubble only: " + suffix)
			"Windscreen":
				check(box.position.z < -7.2 and box.end.z < -5.8, "Fixed front glass")
			"Deck":
				check(part.mesh.get_surface_count() == 3 and box.position.z < -7.5,
					"Fixed cockpit, HUD and lenses")
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var helmet := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot and helmet and not jet.has_node("RearPilot")
		and pilot.position.distance_to(Vector3(0, 1.18, -5.51)) < .001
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
			var box := part.transform * part.get_aabb()
			if suffix == "Wheel":
				check(part.position.distance_to(AXLES[leg]) < .002 and absf(box.position.y + 2) < .002,
					leg + " wheel centered and grounded")
			elif suffix == "Gear":
				check(box.position.y < AXLES[leg].y and box.end.y > 0
					and is_zero_approx(part.position.x) == (leg == "Nose"),
					leg + " strut reaches from bay to axle")
	check(vertices == 10620 * 3, "Complete deployed undercarriage")
	var lamps := jet.get_node_or_null("NoseGear/NoseLamp") as MeshInstance3D
	check(lamps and lamps.mesh.get_faces().size() == 32 * 3, "Both lamps ride on the nose strut")


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(OS.get_environment("BAY_REQUIRE_FELON") != "1", "Install the local Su-57")
	else:
		var scene := load(MODEL) as PackedScene
		var jet := scene.instantiate()
		check_airframe(jet)
		check_gear(jet)
		jet.free()
	quit(1 if failed else 0)
