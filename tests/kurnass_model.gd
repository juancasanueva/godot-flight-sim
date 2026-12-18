extends SceneTree

const MODEL := "res://models/local/kurnass.glb"
const AXLES := {
	"Nose": Vector3(0, -1.785, -6.221),
	"Port": Vector3(-2.528, -1.651, .862),
	"Starboard": Vector3(2.528, -1.651, .862),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_pair(part: MeshInstance3D, triangles: int, station: float) -> void:
	# Count both sides separately so a duplicated left store can't pass as a pair.
	var vertices := part.mesh.get_faces()
	for side in [-1, 1]:
		var count := 0
		var inside := INF
		var outside := -INF
		for v in vertices:
			if side * v.x > 0:
				count += 1
				inside = minf(inside, side * v.x)
				outside = maxf(outside, side * v.x)
		check(count == 3 * triangles and absf((inside + outside) * .5 - station) < .01,
			"%s: complete geometry under station %.2f" % [part.name, station * side])


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(OS.get_environment("BAY_REQUIRE_KURNASS") != "1", "Install the local Kurnass")
		quit(1 if failed else 0)
		return
	var jet := (load(MODEL) as PackedScene).instantiate()
	for suffix in ["Body", "Deck", "Frame", "RearFrame", "Windscreen", "Canopy", "RearCanopy",
			"Closed", "GBU15", "GBU24", "Walleye", "OuterWalleye", "OuterPylons"]:
		var part := jet.get_node_or_null("Kurnass" + suffix) as MeshInstance3D
		check(part and part.transform.is_equal_approx(Transform3D.IDENTITY), "Aligned " + suffix)
		if not part:
			continue
		match suffix:
			"Body":
				check(absf(part.get_aabb().size.x - 11.83) < .01, "F-4E wingspan")
				check(part.mesh.get_surface_count() == 1, "Single painted skin for the flight rig")
				var paint := part.mesh.surface_get_material(0) as StandardMaterial3D
				check(paint.albedo_texture != null, "Original Kurnass paint")
			"Canopy", "RearCanopy":
				var count := 606 if suffix == "Canopy" else 304
				check(part.mesh.get_faces().size() == 3 * count, suffix + " glazing only")
			"GBU15":
				check_pair(part, 7169, 2.04)
			"GBU24":
				check_pair(part, 9186, 2.04)
			"Walleye":
				check_pair(part, 9518, 2.04)
			"OuterWalleye":
				check_pair(part, 9518, 3.436)
			"OuterPylons":
				check_pair(part, 3633, 3.464)  # Asymmetric rack hardware in the original.
	for prefix in ["", "Rear"]:
		var pilot := jet.get_node_or_null(prefix + "Pilot") as MeshInstance3D
		var helmet := jet.get_node_or_null(prefix + "Helmet") as MeshInstance3D
		var seat := Vector3(0, 1.0, -5.44) if prefix == "" else Vector3(0, 1.19, -4.02)
		check(pilot and helmet and pilot.position.distance_to(seat) < .001
			and (helmet.position - seat).distance_to(Vector3(0, .243, -.03)) < .001,
			prefix + " pilot and neck pivot")
	for leg in AXLES:
		var wheel := jet.get_node_or_null(leg + "Wheel") as MeshInstance3D
		var faces := 952 if leg == "Nose" else 556
		check(jet.has_node(leg + "Gear") and jet.has_node(leg + "Door") and wheel
			and wheel.mesh.get_faces().size() == 3 * faces
			and wheel.position.distance_to(AXLES[leg]) < .002
			and absf((wheel.transform * wheel.get_aabb()).position.y + 2.0) < .002,
			leg + " donor gear, independent door and grounded wheel")
	# The nose well slopes up toward the tail. Both ends of the deployed
	# donor door must meet the Kurnass skin, not just its pivot.
	var door := jet.get_node("NoseDoor") as MeshInstance3D
	var edge := door.transform * door.mesh.get_faces()
	for rim in [Vector2(-5.99, -.25), Vector2(-4.25, -.23)]:
		var top := -INF
		for v in edge:
			if absf(v.z - rim.x) < .02:
				top = maxf(top, v.y)
		check(top >= rim.y and top <= rim.y + .025, "Nose door meets well at %.2f" % rim.x)
	check(door.position.distance_to(Vector3(.23, -.235, -5.12)) < .01, "Nose hinge on well rim")
	jet.free()
	quit(1 if failed else 0)
