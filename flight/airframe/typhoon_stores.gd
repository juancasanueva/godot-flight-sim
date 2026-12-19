extends "res://flight/airframe/station_stores.gd"
## Numbered from the pilot's left to right. Belly launchers are staggered fore and aft.

const STUB := [AIM9, AIM9X]
const OUTER := [AIM9, AIM120, GBU12, JDAM_S]
const MID := [GBU12, JDAM_S, GBU24]
const INNER := [AIM120] + MID
const BELLY := [AIM120]
const STATIONS := [STUB, OUTER, MID, INNER, BELLY, BELLY, [GBU12, POD],
	BELLY, BELLY, INNER, MID, OUTER, STUB]
const DEFAULT := [AIM9, AIM120, GBU12, JDAM_S, AIM120, AIM120, POD,
	AIM120, AIM120, JDAM_S, GBU12, AIM120, AIM9]
const KIT := {
	"name": "Typhoon",
	"parts": ["TyphoonPylon1", "TyphoonPylon2", "TyphoonPylon3", "TyphoonPylon4",
		"TyphoonPylon5", "TyphoonPylon6", "TyphoonPylon7", "TyphoonPylon8", "TyphoonPylon9",
		"TyphoonPylon10", "TyphoonPylon11", "TyphoonPylon12", "TyphoonPylon13"],
	"shortcuts": SHORTCUTS,
	"stations": ["L STUB", "L OUTER", "L MID", "L INNER", "L FWD", "L AFT", "CENTRE",
		"R AFT", "R FWD", "R INNER", "R MID", "R OUTER", "R STUB"],
	"hint": "* Small JDAM stands in for the GBU-54 family",
	"labels": ["Empty", "AIM-9", "AIM-9X", "AIM-120", "", "GBU-12", "", "JDAM S*", "GBU-24", "", "Sniper",
		"Clean", "Default"],
	"slot_count": FIRST_PYLON + 13,
}
# Wing contact pads and the midpoints between each pair of belly braces.
const SEATS := [
	Vector3(-4.486, -.324, 3.16), Vector3(-3.656, -.423, 2.46), Vector3(-2.65, -.464, 1.30),
	Vector3(-1.634, -.498, -.04), Vector3(-.9391, -.38075, -1.0702), Vector3(-1.0256, -.20385, 3.9335),
	Vector3(0, -.417, .5),
	Vector3(1.0256, -.20385, 3.9335), Vector3(.9391, -.38075, -1.0702), Vector3(1.634, -.498, -.04),
	Vector3(2.65, -.464, 1.30), Vector3(3.656, -.423, 2.46), Vector3(4.486, -.324, 3.16),
]


static func valid(mask: Variant) -> bool:
	return valid_mask(mask, STATIONS)


static func kit_for(jet: Node3D) -> Dictionary:
	return build_kit(jet, KIT, DEFAULT)


static func apply(jet: Node3D, mask: int) -> void:
	apply_mask(jet, KIT, mask)


static func fit(jet: Node3D) -> void:
	if not mount(jet, KIT, STATIONS, SEATS):
		return
	for i in KIT.parts.size():
		var rail := jet.get_node(KIT.parts[i]) as Node3D
		if STATIONS[i] == BELLY:
			# Front-to-rear brace spacing measured on the starboard side.
			var span := Vector3(.0254, .0185, .7452) if i in [4, 8] else Vector3(-.0078, .0421, .745)
			span.x *= signf(rail.position.x)
			rail.basis = Basis.looking_at(-span, Vector3.UP)
			# The braces locate the missile axis, not the top of the casing.
			rail.position += rail.basis.y * DROP[AIM120]
			continue
		rail.rotation.x = deg_to_rad(-5.0)
		for store: MeshInstance3D in rail.get_children():
			var code: int = store.get_meta("store_code")
			if i in [1, 2, 3, 9, 10, 11] and code in [AIM120, GBU12]:
				store.position.y += .017
			if i in [1, 11] and code == AIM120:
				# The outer pylons end 1.224 m aft of their seat origins.
				store.position.z += 1.224 - (store.transform * store.get_aabb()).end.z
			elif i in [3, 9]:
				# GBU-24 lugs sit .488 m aft of the bomb centre; the rail midpoint is at -.209 m.
				store.position.z -= {AIM120: .62, GBU12: .91, GBU24: .697}.get(code, 0.0)
			elif i == 6 and code == GBU12:
				_fit_centre_adapter(store)
			elif code in [GBU12, GBU24]:
				store.position.z -= .45
	apply(jet, kit_for(jet).full)


static func _fit_centre_adapter(store: MeshInstance3D) -> void:
	# Only the bomb needs a deeper mount. Parent it to the selection, but
	# cancel the source mesh's scale and rotation to fit in rail space.
	# Any farther forward and the tail fins catch the main gear doors.
	store.position += Vector3(0, -.18, .19)
	var adapter := MeshInstance3D.new()
	adapter.name = "Adapter"
	adapter.mesh = preload("res://flight/airframe/us_wings.gd").pylon_mesh()
	store.add_child(adapter)
	adapter.transform = store.transform.affine_inverse() * Transform3D(
		Basis.from_scale(Vector3(1, .57, 1)), Vector3(0, 0, .49))
