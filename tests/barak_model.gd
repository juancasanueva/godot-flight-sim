extends SceneTree

const MODEL := "res://models/local/barak.glb"
# Donor bounds and material batches, including the seekers and mounts.
const STORES := {
	"BarakTip": [Vector3(-5.13, -.33, .27), Vector3(5.13, .20, 3.14), 2],
	"BarakOuter": [Vector3(-4.28, -.74, -.55), Vector3(4.28, -.07, 3.12), 3],
	"BarakTanks": [Vector3(-2.25, -1.23, -2.72), Vector3(2.25, -.10, 2.71), 2],
	"BarakCenter": [Vector3(-.46, -1.84, -1.31), Vector3(.46, -.95, 3.23), 2],
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(OS.get_environment("BAY_REQUIRE_BARAK") != "1", "Install the local Barak II")
		quit(1 if failed else 0)
		return
	var scene := load(MODEL) as PackedScene
	var jet := scene.instantiate()
	var fixed := ["BarakBody", "BarakCanopy", "BarakDeck", "BarakGlass", "BarakDetails"]
	for name in fixed + STORES.keys():
		var part := jet.get_node_or_null(name) as MeshInstance3D
		check(part != null and part.transform.is_equal_approx(Transform3D.IDENTITY),
			"Aligned root mesh: " + name)
		if not part:
			continue
		var bounds := part.get_aabb()
		var material := part.mesh.surface_get_material(0) as StandardMaterial3D
		if name in STORES:
			var spec: Array = STORES[name]
			check(bounds.position.distance_to(spec[0]) < .02 and bounds.end.distance_to(spec[1]) < .02,
				"Original store placement: " + name)
			check(part.mesh.get_surface_count() == spec[2] and material.albedo_texture != null,
				"Original store materials: " + name)
		elif name == "BarakBody":
			check(absf(bounds.position.z + 8.11) < .03 and absf(bounds.end.z - 7.06) < .03,
				"Barak nose and tail in game metres")
			check(part.mesh.get_surface_count() == 1 and material.albedo_texture != null
				and material.normal_texture != null, "Single textured airframe surface")
		elif name == "BarakGlass" or name == "BarakCanopy":
			check(material.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED,
				"Transparent glazing: " + name)
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var helmet := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot != null and helmet != null and
		(helmet.position - pilot.position).distance_to(Vector3(0, .243, -.03)) < .001 and
		(helmet.transform * helmet.get_aabb()).end.y < 1.05, "Neck pivot and canopy clearance")
	for leg in ["Nose", "Port", "Starboard"]:
		var wheel := jet.get_node_or_null(leg + "Wheel") as MeshInstance3D
		check(jet.has_node(leg + "Gear") and jet.has_node(leg + "Door") and wheel != null
			and absf((wheel.transform * wheel.get_aabb()).position.y + 2.0) < .002,
			leg + " landing assembly reaches the hangar floor")
	jet.free()
	quit(1 if failed else 0)
