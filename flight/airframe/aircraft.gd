extends RefCounted
## Both the studio and flight use their own instance of the same exterior.

const LOCAL := "res://models/local/falcon.glb"
const HORNET := "res://models/local/hornet.glb"
const EAGLE := "res://models/local/eagle.glb"
const STRIKE := "res://models/local/strike.glb"
const PATHS := {"Falcon": LOCAL, "Hornet": HORNET, "Eagle": EAGLE, "Strike": STRIKE}
const NAMES := {"Falcon": "Fighting Falcon", "Hornet": "Super Hornet", "Eagle": "Eagle II", "Strike": "Strike Eagle"}
const LABELS := {"Falcon": "F-16", "Hornet": "F/A-18F", "Eagle": "F-15EX", "Strike": "F-15E"}


static func available() -> Array[String]:
	var choices: Array[String] = ["Falcon"]
	for prefix in PATHS:
		if prefix != "Falcon" and ResourceLoader.exists(PATHS[prefix]):
			choices.append(prefix)
	return choices


static func create(prefix := "Falcon") -> Node3D:
	if ResourceLoader.exists(PATHS[prefix]):
		var model := _load_rig(PATHS[prefix], prefix)
		if model:
			return model
	if prefix != "Falcon":
		return create()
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
	var parts := [prefix + "Body", prefix + "Canopy", "Pilot", "Helmet"]
	if prefix in ["Falcon", "Hornet"]:
		parts.append(prefix + "Closed")
	if prefix in ["Hornet", "Eagle", "Strike"]:
		parts.append_array(["RearPilot", "RearHelmet"])
	for part in parts:
		if not model.get_node_or_null(part) is MeshInstance3D:
			return false
	for leg in ["Nose", "Port", "Starboard"]:
		for part in ["Gear", "Wheel", "Door"]:
			if not model.get_node_or_null(leg + part) is MeshInstance3D:
				return false
	return true
