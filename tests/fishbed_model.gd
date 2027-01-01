extends SceneTree

const MODEL := "res://models/local/fishbed.glb"
const PANELS := {"Rudder": Vector3(0, .522, 5.585), "BellyBrake": Vector3(0, -.856, 1.27),
	"StarboardAileron": Vector3(1.992, -.365, 2.70), "StarboardFlap": Vector3(.64, -.323, 2.427),
	"StarboardStabilator": Vector3(.47, -.176, 5.85), "StarboardFrontBrake": Vector3(.271, -.771, -2.19)}
# What each leg carries, by parent.
const LEG := {"Gear": ["Piston", "UpperLink", "Rod"], "Gear/%sPiston": ["LowerLink", "Carrier"],
	"Gear/%sPiston/%sCarrier": ["Wheel"], "Door": ["DoorRod"]}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func box(jet: Node3D, name: String) -> AABB:
	var part := jet.get_node_or_null(name) as MeshInstance3D
	check(part != null, name)
	return part.transform * part.get_aabb() if part else AABB()


func check_airframe(jet: Node3D) -> void:
	var hull := box(jet, "FishbedBody")
	check(absf(hull.size.x - 7.154) < .01 and absf(hull.size.z - 15.375) < .03, "Span and length with the probe %s" % hull.size)
	check(absf(hull.get_center().z) < .02, "Middle of the fuselage at the origin")
	var body := jet.get_node("FishbedBody") as MeshInstance3D
	for i in body.mesh.get_surface_count():
		var paint := body.mesh.surface_get_material(i) as StandardMaterial3D
		check(paint and paint.albedo_texture and paint.normal_texture and paint.roughness_texture, "Original PBR paint %d" % i)
	var hood := box(jet, "FishbedCanopy")
	var head := box(jet, "Helmet")
	check(head.end.y < hood.end.y and head.end.z < hood.end.z + .1, "Head below the hood")
	check(box(jet, "FishbedFrame").end.y > .75 and box(jet, "FishbedWindscreen").end.z < hood.position.z + .05, "Hood behind the windscreen")
	check(not jet.has_node("RearPilot"), "One seat")
	for name in PANELS:
		var part := jet.get_node_or_null("Fishbed" + name) as MeshInstance3D
		check(part and part.position.distance_to(PANELS[name]) < .002, name + " and its hinge")
		if name.begins_with("Starboard"):
			var twin := jet.get_node_or_null("Fishbed" + name.replace("Starboard", "Port")) as MeshInstance3D
			check(twin and twin.position.is_equal_approx(part.position * Vector3(-1, 1, 1))
				and twin.mesh.get_faces().size() == part.mesh.get_faces().size(), name + " on both sides")


# The download calls its whole skin a mirror. Here lacquered aluminium is dull, paint and grime more so.
func check_finish(jet: Node3D) -> void:
	var seen := {}
	for part: MeshInstance3D in jet.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var paint := part.mesh.surface_get_material(i) as StandardMaterial3D
			if not paint or not paint.roughness_texture or seen.has(paint.roughness_texture) or paint.resource_name in ["FishbedGear", "FishbedWells"]:
				continue
			seen[paint.roughness_texture] = true
			var sheet := paint.roughness_texture.get_image()
			if sheet.is_compressed():
				sheet.decompress()
			sheet.resize(128, 128, Image.INTERPOLATE_LANCZOS)
			var rough := [0.0, 0.0]
			var count := [0, 0]
			for y in 128:
				for x in 128:
					var spot := sheet.get_pixel(x, y)
					var kind := int(spot.b > .5)
					rough[kind] += spot.g * paint.roughness
					count[kind] += 1
			for kind in 2:
				var mean: float = rough[kind] / maxi(count[kind], 1)
				if count[kind] > 200:
					check(mean > [.45, .30][kind] and mean < [.75, .60][kind], "%s of %s is neither a mirror nor chalk: %.2f" % [["Paint", "Metal"][kind], part.name, mean])
	check(seen.size() == 8, "Every sheet of the skin: %d" % seen.size())


func check_gear(jet: Node3D) -> void:
	for side in ["Port", "Starboard"]:
		for root_name: String in LEG:
			var at: String = side + root_name.replace("%s", side)
			for part: String in LEG[root_name]:
				check(jet.get_node_or_null(at + "/" + side + part) is MeshInstance3D, side + part + " on " + at)
		for part in ["Ram", "DoorRam"]:
			check(jet.get_node_or_null(side + part) is MeshInstance3D, side + part)
	check(jet.get_node_or_null("NoseGear/NosePiston/NoseWheel") is MeshInstance3D and jet.get_node_or_null("NoseGear/NoseRod") is MeshInstance3D
		and jet.get_node_or_null("NoseRam") is MeshInstance3D and jet.get_node_or_null("NoseDoorPort") is MeshInstance3D, "Nose leg")
	var wells := jet.get_node_or_null("FishbedWells") as MeshInstance3D
	check(wells and wells.mesh.get_faces().size() > 120000, "Furnished wells")
	for part: MeshInstance3D in [wells, jet.get_node("StarboardGear")]:
		var paint := part.mesh.surface_get_material(0) as StandardMaterial3D
		check(paint.albedo_texture and paint.normal_texture and paint.ao_enabled and paint.metallic_texture, part.name + " paint")
	# Stores stand at a point of their own.
	check(box(jet, "FishbedTank").get_center().length() < .03 and absf(box(jet, "FishbedTank").size.z - 5.207) < .01, "Drop tank around the origin")
	check(absf(box(jet, "FishbedPylon").end.y) < .01 and absf(box(jet, "FishbedCenterPylon").end.y) < .02, "Pylons hang from the origin")


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(false, "Missing MiG-21bis model")
	else:
		var jet := (load(MODEL) as PackedScene).instantiate() as Node3D
		check_airframe(jet)
		check_finish(jet)
		check_gear(jet)
		jet.free()
	print("Fishbed model: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
