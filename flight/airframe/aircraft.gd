extends RefCounted
## Both the studio and flight use their own instance of the same exterior.

const LOCAL := "res://models/local/falcon.glb"
const HORNET := "res://models/local/hornet.glb"


static func create(hornet := false) -> Node3D:
	if hornet and ResourceLoader.exists(HORNET):
		var model := _load_rig(HORNET, "Hornet")
		if model:
			return model
	if ResourceLoader.exists(LOCAL):
		var model := _load_rig(LOCAL, "Falcon")
		if model:
			return model
	return (load("res://models/jet.glb") as PackedScene).instantiate()


static func _load_rig(path: String, prefix: String) -> Node3D:
	var scene := load(path) as PackedScene
	if scene:
		var model := scene.instantiate() as Node3D
		if _compatible(model, prefix):
			return model
		model.free()
	push_warning("Incompatible local %s rig; using fallback" % prefix)
	return null


static func _compatible(model: Node3D, prefix: String) -> bool:
	var parts := [prefix + "Body", prefix + "Canopy", prefix + "Closed", "Pilot", "Helmet"]
	if prefix == "Hornet":
		parts.append_array(["RearPilot", "RearHelmet"])
	for part in parts:
		if not model.get_node_or_null(part) is MeshInstance3D:
			return false
	for leg in ["Nose", "Port", "Starboard"]:
		for part in ["Gear", "Wheel", "Door"]:
			if not model.get_node_or_null(leg + part) is MeshInstance3D:
				return false
	return true
