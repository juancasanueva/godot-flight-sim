extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Pack := preload("res://flight/airframe/us_pack.gd")
const Trim := preload("res://flight/airframe/trim.gd")
const PARTS := ["OuterA", "OuterB", "MidA", "MidB", "InnerA", "InnerB"]
const CODES := ["AIM9X", "AIM120", "AIM7", "AGM88", "AGM65", "GBU24"]
var wings = load("res://flight/airframe/us_wings.gd")
var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	if not wings or not wings.can_instantiate():
		quit(1)
		return
	_exercise("Falcon", "res://models/jet.glb")
	for prefix in ["Falcon", "Hornet", "Eagle"]:
		if ResourceLoader.exists(Aircraft.PATHS[prefix]):
			_exercise(prefix, Aircraft.PATHS[prefix])
	quit(1 if failed else 0)


func _exercise(prefix: String, path: String) -> void:
	var jet := (load(path) as PackedScene).instantiate() as Node3D
	var count := jet.get_child_count()
	wings.fit(jet, prefix)
	wings.fit(jet, prefix)
	if not Pack.available():
		wings.pose(jet, Trim.FOLD_PIVOT, 0, 0)
		check(jet.get_child_count() == count, "Leave the original jet intact: " + path)
		jet.free()
		return
	check(jet.get_child_count() == count + PARTS.size(), "Fit once: " + path)
	for i in PARTS.size():
		var pair := jet.get_node_or_null(PARTS[i]) as Node3D
		var label: String = path + " " + PARTS[i]
		if not pair or pair.visible or pair.get_child_count() != 2:
			check(false, "Expected a hidden pair: " + label)
			continue
		var port := pair.get_node("Port") as Node3D
		var starboard := pair.get_node("Starboard") as Node3D
		var left := port.get_node(CODES[i]) as MeshInstance3D
		var right := starboard.get_node(CODES[i]) as MeshInstance3D
		var center := starboard.transform * right.position
		check(left.mesh == right.mesh and center.x > 2 and
			(port.transform * left.position).is_equal_approx(center * Vector3(-1, 1, 1)), label)
		if i < 2 and prefix != "Eagle":
			var edge := 6.52 if prefix == "Hornet" else (4.98 if jet.has_node("jet") else 4.70)
			check(center.x > edge and center.x < edge + .16, "Outside the tip rail: " + label)
		else:
			check(starboard.has_node("Pylon") and port.has_node("Pylon"), "Pylons: " + label)
			if prefix == "Hornet":
				check(center.x < Trim.FOLD_PIVOT.x, "Inboard of hinge: " + label)
			if jet.has_node("jet"):
				check(center.x > 2.95, "Clear of bundled travel tanks: " + label)
		if prefix == "Hornet" or jet.has_node("jet"):
			_motion(jet, pair, prefix == "Hornet" and i < 2)
	jet.free()


func _motion(jet: Node3D, pair: Node3D, moving_tip: bool) -> void:
	for side in [-1, 1]:
		var mount := pair.get_node("Port" if side < 0 else "Starboard") as Node3D
		var rest := mount.transform
		var pivot := Vector3(side * Trim.FOLD_PIVOT.x, Trim.FOLD_PIVOT.y, 0)
		var angle := deg_to_rad(95) if jet.has_node("HornetBody") else 0.0
		var rotation := Basis(Vector3.BACK, side * angle if moving_tip else 0.0)
		for repeat in 2:
			wings.pose(jet, Trim.FOLD_PIVOT, angle, 0)
			check(mount.position.is_equal_approx(pivot + rotation * (rest.origin - pivot)) and
				mount.basis.is_equal_approx(rotation * rest.basis), "Absolute wing fold")
		wings.pose(jet, Trim.FOLD_PIVOT, 0, .039)
		check(mount.position.y > rest.origin.y, "Stay attached while banking")
		wings.pose(jet, Trim.FOLD_PIVOT, 0, 0)
		check(mount.transform.is_equal_approx(rest), "Return to rest")
