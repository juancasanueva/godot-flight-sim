extends RefCounted
## One four-bit store per station. The Gripen's fixed launchers stay on the body.

const Pack := preload("res://flight/airframe/us_pack.gd")
const Warthog := preload("res://flight/airframe/warthog_stores.gd")
const Block52 := preload("res://flight/airframe/blk52.gd")

# These codes also index the hangar buttons. Do not reorder saved codes.
enum { EMPTY, AIM9, AIM9X, AIM120, AGM65, GBU12, JDAM_L, JDAM_S, GBU24, AGM88, POD }
enum { CLEAN = 11, RESTORE, PREVIOUS, NEXT, FIRST_PYLON }
const TIPS := [AIM9, AIM9X]
const OUTER := TIPS + [AIM120, AGM65, GBU12, JDAM_L, JDAM_S]
const INNER := OUTER + [GBU24, AGM88] # HARM is a game-only option.
const CENTER := [GBU12, JDAM_L, JDAM_S, GBU24]
const STATIONS := [TIPS, OUTER, INNER, CENTER, [POD], INNER, OUTER, TIPS]
const DEFAULT := [AIM9X, AIM120, GBU12, EMPTY, POD, GBU12, AIM120, AIM9X]
const KIT := {
	"name": "Gripen",
	"parts": ["GripenPylon1", "GripenPylon2", "GripenPylon3", "GripenPylon4",
		"GripenPylon5", "GripenPylon6", "GripenPylon7", "GripenPylon8"],
	"shortcuts": [KEY_C, KEY_Q, KEY_W, KEY_E, KEY_A, KEY_S, KEY_D, KEY_Z, KEY_X, KEY_H, KEY_M,
		KEY_0, KEY_R, KEY_BRACKETLEFT, KEY_BRACKETRIGHT],
	"labels": ["Empty", "AIM-9", "AIM-9X", "AIM-120", "AGM-65", "GBU-12", "JDAM L", "JDAM S",
		"GBU-24", "AGM-88*", "Target pod", "Clean", "Default"],
	"slot_count": FIRST_PYLON + 8,
}
const US := {AIM9X: "AIM9X", AIM120: "AIM120", AGM65: "AGM65", GBU24: "GBU24", AGM88: "AGM88"}
const COLLECTION := {AIM9: Warthog.SIDEWINDER, GBU12: Warthog.PAVEWAY,
	JDAM_L: Warthog.JDAM_L, JDAM_S: Warthog.JDAM_S}
# Seat positions in airframe space, from the pilot's left to right. Tip
# launchers face outwards; other stores hang below the pylon by their radius.
const SEATS := [
	Vector3(-4.354, -.230, 3.14), Vector3(-2.956, -.562, 2.45), Vector3(-2.006, -.531, 1.75),
	Vector3(0, -.972, 1.36), Vector3(.82, -.836, -1.02),
	Vector3(2.006, -.531, 1.75), Vector3(2.956, -.562, 2.45), Vector3(4.354, -.230, 3.14),
]
const DROP := [0, .065, .063, .105, .148, .14, .26, .185, .253, .135, .325]


static func choice(mask: int, station: int) -> int:
	return (mask >> (4 * station)) & 15


static func valid(mask: Variant) -> bool:
	if not (mask is float or mask is int) or mask < 0 or mask >= (1 << 32) or mask != int(mask):
		return false
	for i in STATIONS.size():
		var code := choice(int(mask), i)
		if code != EMPTY and code not in STATIONS[i]:
			return false
	return true


static func kit_for(jet: Node3D) -> Dictionary:
	# Artwork packs are optional and independently installed.
	var kit := KIT.duplicate()
	kit.options = []
	kit.full = 0
	for i in STATIONS.size():
		var options := [EMPTY]
		var pylon := jet.get_node_or_null(KIT.parts[i])
		if pylon:
			for store in pylon.get_children():
				options.append(store.get_meta("store_code"))
		kit.options.append(options)
		if DEFAULT[i] in options:
			kit.full |= DEFAULT[i] << (4 * i)
	return kit


static func apply(jet: Node3D, mask: int) -> void:
	for i in STATIONS.size():
		var pylon := jet.get_node(KIT.parts[i])
		var code := choice(mask, i)
		pylon.visible = code != EMPTY
		for store in pylon.get_children():
			store.visible = store.get_meta("store_code") == code


static func _targeting_pod() -> MeshInstance3D:
	if not ResourceLoader.exists(Block52.POD_SCENE):
		return null
	var scene := load(Block52.POD_SCENE) as PackedScene
	if not scene:
		return null
	var source := scene.instantiate()
	var pod := source.get_node_or_null("Sniper") as MeshInstance3D
	if pod and pod.mesh:
		source.remove_child(pod)
	else:
		pod = null
	source.free()
	return pod


static func fit(jet: Node3D) -> void:
	if not jet.has_node("GripenBody") or jet.has_node(KIT.parts[0]):
		return
	var pod := _targeting_pod()
	var pack := Pack.available()
	var collection := Warthog.available()
	if not (pod or pack or collection):
		return
	for i in STATIONS.size():
		var pylon := Node3D.new()
		pylon.name = KIT.parts[i]
		pylon.position = SEATS[i]
		if i in [0, 7]:
			pylon.rotation.x = deg_to_rad(-2.5)
		jet.add_child(pylon)
		for code in STATIONS[i]:
			var store: MeshInstance3D
			if code == POD and pod:
				store = pod
			elif pack and code in US:
				store = Pack.item(US[code])
			elif collection and code in COLLECTION:
				store = Warthog.item(COLLECTION[code])
			else:
				continue
			store.name = KIT.labels[code].trim_suffix("*")
			store.set_meta("store_code", code)
			store.position = -(store.basis * store.get_aabb().get_center())
			if i not in [0, 7]:
				store.position.y -= DROP[code]
			pylon.add_child(store)
	apply(jet, kit_for(jet).full)
