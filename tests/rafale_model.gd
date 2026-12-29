extends SceneTree

const MODEL := "res://models/local/rafale.glb"
const AXLES := {
	"Nose": Vector3(0, -1.729, -3.469),
	"Port": Vector3(-1.441, -1.598, 1.975),
	"Starboard": Vector3(1.441, -1.598, 1.975),
}

var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func check_airframe(jet: Node3D) -> void:
	for suffix in ["Body", "Deck", "Frame", "Windscreen", "Canopy", "RearGlass", "Closed"]:
		var part := jet.get_node_or_null("Rafale" + suffix) as MeshInstance3D
		check(part and part.transform.is_equal_approx(Transform3D.IDENTITY), "Rafale " + suffix)
		if not part:
			continue
		var box := part.get_aabb()
		match suffix:
			"Body":
				check(absf(box.size.x - 10.75) < .01 and absf(box.size.z - 15.615) < .01, "Full span and fuselage")
				check(absf(box.get_center().z) < .01, "Middle of the fuselage at the origin")
				var paint := part.mesh.surface_get_material(0) as StandardMaterial3D
				check(paint and paint.albedo_texture and paint.normal_texture
					and paint.metallic_texture and paint.roughness_texture, "Original PBR paint")
			"Frame", "Canopy":
				check(box.position.z < -4.10 and box.end.z > -2.85 and box.end.y > 1.42, "Moving cockpit " + suffix)
			"Windscreen":
				check(box.position.z < -5.30 and box.end.z < -4.0, "Fixed windshield")
			"RearGlass":
				check(box.position.z > -2.90, "Glass behind the pilot")
	var pilot := jet.get_node_or_null("Pilot") as MeshInstance3D
	var head := jet.get_node_or_null("Helmet") as MeshInstance3D
	check(pilot and head and not jet.has_node("RearPilot")
		and pilot.position.distance_to(Vector3(0, .86, -3.52)) < .001
		and (head.position - pilot.position).distance_to(Vector3(0, .243, -.03)) < .001,
		"Single pilot and neck pivot")


func check_controls(jet: Node3D) -> void:
	var pivots := {"Rudder": Vector3(0, 1.151, 5.575), "Hook": Vector3(0, -.598, 4.285),
		"NoseCover": Vector3(.32, -.25, -4.26)}
	for side in ["Port", "Starboard"]:
		var sign_x := -1 if side == "Port" else 1
		pivots[side + "Canard"] = Vector3(sign_x * 1.17, .64, -1.46)
		pivots[side + "Elevon"] = Vector3(sign_x * 1.335, .10, 4.302)
		pivots[side + "Cover"] = Vector3(sign_x * .09, -.30, .85)
	for name in pivots:
		var part := jet.get_node_or_null("Rafale" + name) as MeshInstance3D
		check(part and part.position.distance_to(pivots[name]) < .001
			and part.get_aabb().size.z > .8, name + " and its hinge")
	# The elevon ends where the paint does, beside the fuselage, and before the tip launcher.
	var elevon := jet.get_node("RafaleStarboardElevon") as MeshInstance3D
	var span := elevon.transform * elevon.get_aabb()
	check(absf(span.position.x - 1.335) < .002 and span.end.x > 5.08 and span.end.x < 5.14, "Span of the elevon")
	check(absf(span.position.z - 4.30) < .08 and absf(span.end.z - 5.345) < .01, "Chord of the elevon")
	var left := jet.get_node("RafalePortElevon") as MeshInstance3D
	check(left.mesh.get_faces().size() == elevon.mesh.get_faces().size(), "Both elevons alike")


func check_gear(jet: Node3D) -> void:
	for leg in AXLES:
		for suffix in ["Gear", "Wheel", "Door"]:
			var part := jet.get_node_or_null(leg + suffix) as MeshInstance3D
			check(part != null, leg + suffix)
			if not part:
				continue
			var box := part.transform * part.get_aabb()
			if suffix == "Wheel":
				check(part.position.distance_to(AXLES[leg]) < .002 and absf(box.position.y + 2.0) < .001,
					leg + " grounded tire and axle %s %.4f" % [part.position, box.position.y])
			if suffix == "Gear":
				check(box.position.y < AXLES[leg].y + .1 and box.end.y > -.1, leg + " strut")
	var tank := jet.get_node_or_null("RafaleTank") as MeshInstance3D
	check(tank and tank.position == Vector3.ZERO and tank.get_aabb().get_center().length() < .05
		and absf(tank.get_aabb().size.z - 6.18) < .01, "Drop tank for the pylons, around the origin")
	var lamp := jet.get_node_or_null("NoseGear/NoseLamp") as MeshInstance3D
	check(lamp != null, "Landing lamp on the nose leg")


func _initialize() -> void:
	if not ResourceLoader.exists(MODEL):
		check(false, "Missing Rafale model")
	else:
		var jet := (load(MODEL) as PackedScene).instantiate()
		check_airframe(jet)
		check_controls(jet)
		check_gear(jet)
		jet.free()
	print("Rafale model: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
