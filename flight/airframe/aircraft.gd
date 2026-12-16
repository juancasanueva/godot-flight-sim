extends RefCounted
## Both the studio and flight use their own instance of the same exterior.

const LOCAL := "res://models/local/falcon.glb"


static func create() -> Node3D:
	if ResourceLoader.exists(LOCAL):
		var scene := load(LOCAL) as PackedScene
		if scene:
			var model := scene.instantiate() as Node3D
			if _compatible(model):
				return model
			model.free()
		push_warning("Incompatible local Falcon rig; using Pacific Haze")
	return (load("res://models/jet.glb") as PackedScene).instantiate()


static func _compatible(model: Node3D) -> bool:
	for part in ["FalconBody", "FalconCanopy", "FalconClosed", "Pilot", "Helmet"]:
		if not model.get_node_or_null(part) is MeshInstance3D:
			return false
	for leg in ["Nose", "Port", "Starboard"]:
		for part in ["Gear", "Wheel", "Door"]:
			if not model.get_node_or_null(leg + part) is MeshInstance3D:
				return false
	return true
