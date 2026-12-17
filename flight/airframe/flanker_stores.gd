extends RefCounted
## Independent local artwork: the original aircraft GLB stays intact.
const PACK := "res://models/local/russian_weapon_pack.glb"
# Adjacent bits are alternatives on one mirrored pair of rails. Keep this order
# stable: it also defines the optional flanker_artwork field in the fleet file.
const KIT := {
	"name": "Flanker",
	"parts": ["R73", "R77M", "R77", "RVV", "R27R", "R33", "Kh29", "LASM"],
	"shortcuts": [KEY_Q, KEY_A, KEY_W, KEY_S, KEY_E, KEY_D, KEY_R, KEY_C, KEY_0],
	"labels": ["R-73", "R-77M", "R-77", "RVV-AE-PD", "R-27R", "R-33", "Kh-29", "LASM", "Clean"],
	"headings": {0: "WINGTIPS", 2: "OUTER", 4: "MIDDLE", 6: "INNER", 8: "RESET"},
}
# Pack group, right-hand model-space centre, separate glass where present.
const MOUNTS := {
	"R73": ["ru_r-73", Vector3(7.290, .44, 3.97), "ru_r-73_Glass"],
	"R77M": ["ru_r-77m", Vector3(7.290, .425, 3.97)],
	"R77": ["ru_r-77", Vector3(6.268, .39, 4.39)],
	"RVV": ["ru_RVV-AE-PD", Vector3(6.268, .39, 4.39)],
	"R27R": ["ru_r-27r", Vector3(4.616, .40, 3.11)],
	"R33": ["ru_r-33", Vector3(4.616, .32, 3.11)],
	"Kh29": ["ru_kh-29", Vector3(3.492, .34, 2.61), "ru_kh-29_Glass"],
	"LASM": ["w_lasm_r0", Vector3(3.492, .34, 2.61)],
}


static func fit(jet: Node3D) -> void:
	if not ResourceLoader.exists(PACK):
		return
	var scene := load(PACK) as PackedScene
	if not scene:
		return
	var source := scene.instantiate()
	var meshes := {}
	for item: MeshInstance3D in source.find_children("*", "MeshInstance3D", true, false):
		meshes[String(item.get_parent().name)] = item.mesh
	source.free()
	# Reject a different or incomplete pack before attaching any nodes.
	for mount in MOUNTS.values():
		if not meshes.get(mount[0]) or (mount.size() == 3 and not meshes.get(mount[2])):
			return
	for part in KIT.parts:
		var mount: Array = MOUNTS[part]
		var pair := Node3D.new()
		pair.name = part
		pair.hide()
		jet.add_child(pair)
		for side in [-1, 1]:
			var body := MeshInstance3D.new()
			body.name = "Port" if side < 0 else "Starboard"
			body.mesh = meshes[mount[0]]
			# Skip the gallery layout. All raw meshes face +X, including glass.
			body.rotation.y = PI / 2
			body.scale = Vector3.ONE * .1
			body.position = mount[1] * Vector3(side, 1, 1)
			pair.add_child(body)
			if mount.size() == 3:
				var glass := MeshInstance3D.new()
				glass.name = "Glass"
				glass.mesh = meshes[mount[2]]
				body.add_child(glass)
