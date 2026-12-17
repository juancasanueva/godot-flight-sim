extends RefCounted
## The A-10 has its own racks. Keep the collection independent of other US jets.

const COLLECTION := "res://models/local/warthog_collection.glb"
# Three bits per pylon, ordered from the pilot's left to right. Zero is empty.
enum { EMPTY, SIDEWINDER, MAVERICK, PAVEWAY, JDAM_L, JDAM_S }
# The first six button indices are also the store codes.
enum { CLEAN = 6, RESTORE, PREVIOUS, NEXT, FIRST_PYLON }
const DEFAULT := [SIDEWINDER, MAVERICK, PAVEWAY, JDAM_L, JDAM_S, JDAM_S,
	JDAM_S, JDAM_L, PAVEWAY, MAVERICK, SIDEWINDER]
const MATERIALS := ["AIM-9_Sidewinder", "AGM-65_Maverick", "GBU-12_Paveway_II", "JDAM", "JDAM_2"]
const KIT := {
	"name": "WarthogStations",
	"parts": ["WarthogPylon1", "WarthogPylon2", "WarthogPylon3", "WarthogPylon4",
		"WarthogPylon5", "WarthogPylon6", "WarthogPylon7", "WarthogPylon8",
		"WarthogPylon9", "WarthogPylon10", "WarthogPylon11"],
	"shortcuts": [KEY_S, KEY_Q, KEY_W, KEY_E, KEY_R, KEY_A, KEY_0, KEY_D,
		KEY_BRACKETLEFT, KEY_BRACKETRIGHT],
	"labels": ["Empty", "AIM-9", "AGM-65", "GBU-12", "JDAM L", "JDAM S", "Clean", "Default"],
	"slot_count": FIRST_PYLON + 11,
}
# Distances in aircraft space. Each row is a mirrored rack, outer to center;
# each column follows MATERIALS. Heights account for the different fins and lugs.
const SPAN := [5.844, 4.754, 3.658, 1.71, .585, 0.0]
const HEIGHT := [
	[null, -.383, -.479, -.374, -.292], # Twin AIM-9 rails are fitted separately.
	[-.089, -.188, -.210, -.290, -.216],
	[-.236, -.335, -.360, -.442, -.367],
	[-.348, -.447, -.472, -.554, -.479],
	[-.304, -.403, -.483, -.505, -.428],
	[-.280, -.403, -.434, -.505, -.428],
]
const FORWARD := [.55, .30, .80, .26, .40]
# Stagger the centerline fins so adjacent belly stores clear one another.
const CENTER_FORWARD := [.20, .30, .40, .26, .40]
static var _art := {}


static func available() -> bool:
	if not _art.is_empty():
		return true
	if not ResourceLoader.exists(COLLECTION):
		return false
	var scene := load(COLLECTION) as PackedScene
	if not scene:
		return false
	var source := scene.instantiate()
	var found := {}
	for item: MeshInstance3D in source.find_children("*", "MeshInstance3D", true, false):
		var material := item.get_active_material(0)
		if not material or material.resource_name not in MATERIALS:
			continue
		# Keep the author's scale and orientation, not the gallery spacing.
		var axes := item.basis
		var parent := item.get_parent_node_3d()
		while parent:
			axes = parent.basis * axes
			parent = parent.get_parent_node_3d()
		found[material.resource_name] = {"mesh": item.mesh, "axes": axes}
	source.free()
	if not found.has_all(MATERIALS):
		return false
	_art = found
	return true


static func from_legacy(groups: int = 63) -> int:
	var result := 0
	for i in DEFAULT.size():
		if groups & (1 << mini(i, 10 - i)):
			result |= DEFAULT[i] << (3 * i)
	return result


static func choice(mask: int, station: int) -> int:
	return (mask >> (3 * station)) & 7


static func valid(mask: Variant) -> bool:
	if not (mask is float or mask is int) or mask < 0 or mask >= (1 << 33) or mask != int(mask):
		return false
	for i in DEFAULT.size():
		if choice(int(mask), i) > JDAM_S:
			return false
	return true


static func apply(jet: Node3D, mask: int) -> void:
	for i in KIT.parts.size():
		var pylon := jet.get_node(KIT.parts[i])
		var code := choice(mask, i)
		pylon.visible = code != EMPTY
		for store in pylon.get_children():
			store.visible = store.get_meta("store_code") == code


static func fit(jet: Node3D) -> void:
	if not jet.has_node("WarthogBody") or jet.has_node(KIT.parts[0]) or not available():
		return
	for i in KIT.parts.size():
		var pylon := Node3D.new()
		pylon.name = KIT.parts[i]
		jet.add_child(pylon)
		var rack := mini(i, 10 - i)
		var side := -1 if i < 5 else 1
		for code in range(SIDEWINDER, JDAM_S + 1):
			if rack == 0 and code == SIDEWINDER:
				# The outer launchers have two oppositely canted rail faces.
				_mount(pylon, code, Vector3(6.217 * side, -.088, -1.36), -2, -10 * side)
				_mount(pylon, code, Vector3(5.470 * side, -.088, -1.36), -2, 10 * side)
			else:
				var forward := CENTER_FORWARD if rack == 5 else FORWARD
				var z: float = -forward[code - 1] - (.81 if rack == 0 else 0.0)
				var center := Vector3(SPAN[rack] * side, HEIGHT[rack][code - 1], z)
				_mount(pylon, code, center, -4, 0)
	apply(jet, from_legacy())


static func _mount(pylon: Node3D, code: int, center: Vector3, pitch: float, cant: float) -> void:
	var art: Dictionary = _art[MATERIALS[code - 1]]
	var store := MeshInstance3D.new()
	store.mesh = art.mesh
	store.name = "Store%d" % pylon.get_child_count()
	store.set_meta("store_code", code)
	store.basis = Basis(Vector3.RIGHT, deg_to_rad(pitch)) * Basis(Vector3.BACK, deg_to_rad(cant)) * art.axes
	store.position = center - store.basis * store.get_aabb().get_center()
	pylon.add_child(store)
