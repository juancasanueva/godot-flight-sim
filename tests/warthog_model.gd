extends SceneTree

const MODEL := "res://models/local/warthog.glb"
const AXLES := {
	"Nose": Vector3(.328, -1.678, -5.087),
	"Port": Vector3(-2.593, -1.548, .316),
	"Starboard": Vector3(2.593, -1.548, .316),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_airframe(jet: Node3D) -> void:
	var triangles := {"Body": 28000, "Canopy": 312, "Frame": 662, "Deck": 1755, "Closed": 3211}
	for suffix in triangles:
		var part := jet.get_node_or_null("Warthog" + suffix) as MeshInstance3D
		check(part and part.transform.is_equal_approx(Transform3D.IDENTITY)
			and part.mesh.get_faces().size() == 3 * triangles[suffix], "A-10 geometry: " + suffix)
		if not part:
			continue
		var box := part.get_aabb()
		match suffix:
			"Body":
				check(absf(box.size.x - 17.53) < .01 and absf(box.position.z + 8.067) < .01
					and absf(box.end.z - 8.067) < .01, "Centered, full-span A-10 with pylons")
				var paint := part.mesh.surface_get_material(0) as StandardMaterial3D
				check(paint and paint.albedo_texture and paint.normal_texture
					and paint.metallic_texture and paint.roughness_texture, "Airframe PBR maps")
			"Canopy", "Frame":
				check(box.position.z > -5.46 and box.end.z < -3.38 and box.size.z > 2.0,
					"Only the bubble and its trim move: " + suffix)
			"Deck":
				check(part.mesh.get_surface_count() == 3, "Fixed cockpit, glass and HUD")
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var helmet := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot and helmet and not jet.has_node("RearPilot")
		and pilot.position.distance_to(Vector3(0, 1.55, -4.88)) < .001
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
	check(vertices == 13988 * 3, "Complete deployed undercarriage")
	var lamps := jet.get_node_or_null("NoseGear/NoseLamp") as MeshInstance3D
	check(lamps and lamps.mesh.get_faces().size() == 16 * 3, "Both lamps ride on the nose strut")


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(OS.get_environment("BAY_REQUIRE_WARTHOG") != "1", "Install the local A-10")
	else:
		var scene := load(MODEL) as PackedScene
		var jet := scene.instantiate()
		check_airframe(jet)
		check_gear(jet)
		jet.free()
	quit(1 if failed else 0)
