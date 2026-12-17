extends SceneTree

var failed := false

func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true

func _initialize() -> void:
	var pack = load("res://flight/airframe/us_pack.gd")
	if not pack or not pack.can_instantiate():
		quit(1)
		return
	if not ResourceLoader.exists(pack.PATH):
		check(not pack.available() and OS.get_environment("BAY_REQUIRE_US") != "1", "Optional US pack")
	else:
		check(pack.available(), "Recognise the supplied US artwork")
		for code in ["AIM9X", "AIM120", "AIM7", "AGM65", "AGM88", "GBU24"]:
			var part: MeshInstance3D = pack.item(code)
			var bounds := part.transform * part.get_aabb()
			check(bounds.size.z > 2.4 and bounds.size.z < 4.5 and part.basis.x.normalized().is_equal_approx(Vector3.FORWARD), "Model orientation and scale: " + code)
			check(part.mesh.surface_get_material(0).albedo_texture != null, "Keep texture: " + code)
			var glass: bool = code in ["AIM9X", "AGM65", "GBU24"]
			check(part.has_node("Glass") == glass, "Separate seeker glass: " + code)
			part.free()
	quit(1 if failed else 0)
