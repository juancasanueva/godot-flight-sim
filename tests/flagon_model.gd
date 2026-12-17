extends SceneTree

const MODEL := "res://models/local/flagon.glb"
const AXLES := {
	"Nose": Vector3(0, -1.698, -4.175),
	"Port": Vector3(-2.204, -1.590, 1.992),
	"Starboard": Vector3(2.226, -1.590, 1.991),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_stores(part: MeshInstance3D, triangles: int, front: float, aft: float) -> void:
	# Count each side separately, including the small parts on shared donor materials.
	var vertices := part.mesh.get_faces()
	for side in [-1, 1]:
		var count := 0
		var start := INF
		var end := -INF
		for v in vertices:
			if v.x * side > 0:
				count += 1
				start = minf(start, v.z)
				end = maxf(end, v.z)
		check(count == triangles * 3 and absf(start - front) < .01 and absf(end - aft) < .01,
			"%s: complete donor geometry on side %d" % [part.name, side])


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(OS.get_environment("BAY_REQUIRE_FLAGON") != "1", "Install the local Su-15TM")
		quit(1 if failed else 0)
		return
	var scene := load(MODEL) as PackedScene
	var jet := scene.instantiate()
	for suffix in ["Body", "Radome", "Deck", "Frame", "Canopy", "Closed", "Missiles", "GunPods"]:
		var part := jet.get_node_or_null("Flagon" + suffix) as MeshInstance3D
		check(part != null and part.transform.is_equal_approx(Transform3D.IDENTITY),
			"Aligned Su-15TM mesh: " + suffix)
		if not part:
			continue
		match suffix:
			"Body":
				check(absf(part.get_aabb().size.x - 9.34) < .01, "Su-15TM wingspan")
				check(part.mesh.get_surface_count() == 2, "Two painted airframe surfaces")
				for i in part.mesh.get_surface_count():
					var mat := part.mesh.surface_get_material(i) as StandardMaterial3D
					check(mat.albedo_texture and mat.roughness_texture and mat.normal_texture,
						"Original paint maps")
			"Canopy":
				check(part.mesh.get_faces().size() == 224 * 3 and part.get_aabb().position.z > -4.87,
					"Only the two hinged panes move")
			"Missiles":
				check_stores(part, 254, -2.356, 2.181)
			"GunPods":
				check_stores(part, 614, -.491, 2.682)
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var helmet := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot and helmet and not jet.has_node("RearPilot")
		and pilot.position.distance_to(Vector3(0, .66, -4.28)) < .001
		and (helmet.position - pilot.position).distance_to(Vector3(0, .243, -.03)) < .001,
		"Single pilot and neck pivot")
	for leg in AXLES:
		var wheel := jet.get_node_or_null(leg + "Wheel") as MeshInstance3D
		check(jet.has_node(leg + "Gear") and jet.has_node(leg + "Door") and wheel
			and wheel.position.distance_to(AXLES[leg]) < .002
			and absf((wheel.transform * wheel.get_aabb()).position.y + 2.0) < .002,
			leg + " gear, independent door and grounded wheel")
	jet.free()
	quit(1 if failed else 0)
