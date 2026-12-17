extends RefCounted
## The A-10 has its own pylons. Only the paired artwork comes from the US pack.

const Pack := preload("res://flight/airframe/us_pack.gd")
const KIT := {
	"name": "Warthog",
	"full": 0b111,
	"width": 130,
	"parts": ["WarthogSidewinders", "WarthogMavericks", "WarthogGBUs"],
	"shortcuts": [KEY_Q, KEY_W, KEY_E, KEY_0],
	"labels": ["AIM-9X", "AGM-65", "GBU-24", "Clean"],
	"headings": {0: "OUTER", 1: "MIDDLE", 2: "INNER", 3: "RESET"},
}
# Starboard store centres in jet metres, then pitch in degrees. The bomb's
# hanging lugs are aft of its mesh origin, so the body sits further forward.
const CODES := ["AIM9X", "AGM65", "GBU24"]
const MOUNTS := [
	Vector4(6.213, -.081, -1.20, -2),
	Vector4(4.754, -.125, .04, -4.25),
	Vector4(3.658, -.480, -1.05, -4),
]


static func fit(jet: Node3D) -> void:
	if not jet.has_node("WarthogBody") or jet.has_node(KIT.parts[0]) or not Pack.available():
		return
	for i in KIT.parts.size():
		var pair := Node3D.new()
		pair.name = KIT.parts[i]
		jet.add_child(pair)
		var mount: Vector4 = MOUNTS[i]
		for side in [-1, 1]:
			var store := Pack.item(CODES[i])
			store.name = CODES[i] + ("Port" if side < 0 else "Starboard")
			store.position = Vector3(mount.x * side, mount.y, mount.z)
			# Follow the canted outside face of the twin rail to clear the fins.
			if CODES[i] == "AIM9X":
				store.basis = Basis(Vector3.BACK, deg_to_rad(-10 * side)) * store.basis
			store.basis = Basis(Vector3.RIGHT, deg_to_rad(mount.w)) * store.basis
			pair.add_child(store)
