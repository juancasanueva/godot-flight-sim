extends SceneTree

const MODEL := "res://models/local/fulcrum.glb"
const AXLES := {
	"Nose": Vector3(0, -1.722, -1.475),
	"Port": Vector3(-1.648, -1.624, 2.189),
	"Starboard": Vector3(1.648, -1.624, 2.189),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_pair(part: MeshInstance3D, span: float, bottom: float, front: float, aft: float) -> void:
	# Only the outer pair belongs to the body, not the donor's rails mesh.
	var vertices := part.mesh.get_faces()
	for side in [-1, 1]:
		var lowest := INF
		for v in vertices:
			if absf(v.x - span * side) < .055 and v.z >= front and v.z <= aft:
				lowest = minf(lowest, v.y)
		check(absf(lowest - bottom) < .005, "Original pylon at x = " + str(span * side))


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(OS.get_environment("BAY_REQUIRE_FULCRUM") != "1", "Install the local MiG-29")
		quit(1 if failed else 0)
		return
	var scene := load(MODEL) as PackedScene
	var jet := scene.instantiate()
	for suffix in ["Body", "Deck", "Rails", "Hud", "Canopy", "Closed", "Lenses"]:
		var part := jet.get_node_or_null("Fulcrum" + suffix) as MeshInstance3D
		check(part != null and part.transform.is_equal_approx(Transform3D.IDENTITY),
			"Aligned MiG-29 mesh: " + suffix)
		if not part:
			continue
		var material := part.mesh.surface_get_material(0) as StandardMaterial3D
		if suffix in ["Body", "Rails"]:
			check(material.albedo_texture != null and material.roughness_texture != null
				and material.normal_texture != null, "Keep source PBR maps: " + suffix)
		if suffix == "Body":
			var arrays := part.mesh.surface_get_arrays(0)
			for channel in range(Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM3 + 1):
				check(arrays[channel] == null, "No custom UV channels in rebuilt wing panels")
			var bounds := part.get_aabb()
			check(absf(bounds.position.z + 8.836) < .01 and absf(bounds.end.z - 8.836) < .01
				and absf(bounds.size.x - 11.358) < .01, "Centered MiG-29 in game metres")
			check_pair(part, 3.836, -.542, 2.05, 4.17)
		elif suffix == "Rails":
			check_pair(part, 3.162, -.431, 1.52, 4.00)
			check_pair(part, 2.412, -.406, .85, 3.33)
		elif suffix in ["Canopy", "Lenses", "Hud"]:
			check(material.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED,
				"Transparent glazing: " + suffix)
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var helmet := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot != null and helmet != null and not jet.has_node("RearPilot")
		and pilot.position.distance_to(Vector3(0, .75, -3.25)) < .001
		and (helmet.position - pilot.position).distance_to(Vector3(0, .243, -.03)) < .001
		and (helmet.transform * helmet.get_aabb()).end.y < 1.247, "Single seat and neck pivot")
	for leg in AXLES:
		var mount := "Gear" if leg == "Nose" else "Door"
		check(jet.has_node(leg + mount + "/" + leg + "Lamp"), leg + " landing lamp follows its mount")
		var door := jet.get_node_or_null(leg + "Door") as MeshInstance3D
		check(door != null and (door.transform * door.get_aabb()).position.y > -1.2,
			leg + " door moves independently of the wheel assembly")
		var wheel := jet.get_node_or_null(leg + "Wheel") as MeshInstance3D
		check(jet.has_node(leg + "Gear") and wheel != null
			and wheel.position.distance_to(AXLES[leg]) < .002
			and absf((wheel.transform * wheel.get_aabb()).position.y + 2.0) < .002,
			leg + " wheel spins around its axle and reaches the floor")
	jet.free()
	quit(1 if failed else 0)
