extends RefCounted
## Local-only artwork. Share the imported meshes, never a jet's visibility or pose.
const PATH := "res://models/local/us_weapon_pack.glb"
const SOURCES := {
	"AIM9X": ["us_aim-9x", "us_aim-9x_Glass"],
	"AIM120": ["us_aim-120"],
	"AIM7": ["us_aim-7"],
	"AGM65": ["us_agm-65", "us_agm-65_Glass"],
	"AGM88": ["us_agm-88"],
	"GBU24": ["us_gbu-24b_b", "us_gbu-24b_b_glass"],
}
static var _meshes := {}


static func available() -> bool:
	if not _meshes.is_empty():
		return true
	if not ResourceLoader.exists(PATH):
		return false
	var scene := load(PATH) as PackedScene
	if not scene:
		return false
	var source := scene.instantiate()
	var found := {}
	for part: MeshInstance3D in source.find_children("*", "MeshInstance3D", true, false):
		found[String(part.get_parent().name)] = part.mesh
	source.free()
	# Reject a mismatched gallery before replacing any native artwork.
	for names in SOURCES.values():
		for label in names:
			if not found.get(label):
				return false
	for names in SOURCES.values():
		for label in names:
			_meshes[label] = found[label]
	return true


static func item(code: String) -> MeshInstance3D:
	var names: Array = SOURCES[code]
	var body := MeshInstance3D.new()
	body.name = code
	body.mesh = _meshes[names[0]]
	# Discard the gallery arrangement. The separate glass shares the raw origin.
	body.rotation.y = PI / 2
	body.scale = Vector3.ONE * .1
	if names.size() == 2:
		var glass := MeshInstance3D.new()
		glass.name = "Glass"
		glass.mesh = _meshes[names[1]]
		body.add_child(glass)
	return body
