extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Turbines := preload("res://flight/director/turbines.gd")
var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var turbines := Turbines.new()
	root.add_child(turbines)
	for model in ["Pacific"] + Aircraft.PATHS.keys():
		if model != "Pacific" and not ResourceLoader.exists(Aircraft.PATHS[model]):
			continue
		var jet := preload("res://models/jet.glb").instantiate() if model == "Pacific" else Aircraft.create(model)
		root.add_child(jet)
		var effects := preload("res://flight/effects.gd").new()
		jet.add_child(effects)
		if model == "Eagle":
			jet.position.y = .32
		effects.plume.hide()
		turbines.fit(effects)
		var outlet: Vector3 = effects.plume.global_position - Vector3.BACK * effects.plume.mesh.size.z * .5
		check(turbines.rotors.size() == (2 if effects.trim.twin else 1), model + ": rotor count")
		check(turbines.eye.z > outlet.z and turbines.center.z < outlet.z, model + ": looking into exhaust")
		for rotor in turbines.rotors:
			var offset: Vector3 = rotor.global_position - outlet
			check(offset.z < 0 and offset.z > -1 and is_zero_approx(offset.x) and is_zero_approx(offset.y),
				model + ": recessed and centered in nozzle")
			check(rotor.is_visible_in_tree() and rotor.mesh != null, model + ": independent of plume")
			outlet.x *= -1
			turbines.pose(0.0)
			check(is_zero_approx(rotor.rotation.z), model + ": stationary before ignition")
			turbines.pose(.4)
			var slow := absf(rotor.rotation.z)
			turbines.pose(.8)
			check(slow > 0 and absf(rotor.rotation.z) > 2 * slow, model + ": accelerates during closeup")
			turbines.pose(4.1)
			var running := rotor.transform
			turbines.pose(0.0)
			check(is_zero_approx(rotor.rotation.z), model + ": returns to rest")
			turbines.pose(4.1)
			check(rotor.transform.is_equal_approx(running), model + ": deterministic startup")
		jet.free()
	print("Hangar turbines: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
