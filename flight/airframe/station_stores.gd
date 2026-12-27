extends RefCounted
## One four-bit store per station. Share the artwork, not the station layouts.

const Pack := preload("res://flight/airframe/us_pack.gd")
const Warthog := preload("res://flight/airframe/warthog_stores.gd")
const Block52 := preload("res://flight/airframe/blk52.gd")

# These codes also index the hangar buttons. Do not reorder saved codes.
enum { EMPTY, AIM9, AIM9X, AIM120, AGM65, GBU12, JDAM_L, JDAM_S, GBU24, AGM88, POD }
enum { CLEAN = 11, RESTORE, PREVIOUS, NEXT, FIRST_PYLON }
const SHORTCUTS := [KEY_C, KEY_Q, KEY_W, KEY_E, KEY_A, KEY_S, KEY_D, KEY_Z, KEY_X, KEY_H, KEY_M,
	KEY_0, KEY_R, KEY_BRACKETLEFT, KEY_BRACKETRIGHT]
const US := {AIM9X: "AIM9X", AIM120: "AIM120", AGM65: "AGM65", GBU24: "GBU24", AGM88: "AGM88"}
const COLLECTION := {AIM9: Warthog.SIDEWINDER, GBU12: Warthog.PAVEWAY,
	JDAM_L: Warthog.JDAM_L, JDAM_S: Warthog.JDAM_S}
const DROP := [0, .065, .063, .105, .148, .14, .26, .185, .253, .135, .325]


static func choice(mask: int, station: int) -> int:
	return (mask >> (4 * station)) & 15


static func valid_mask(mask: Variant, stations: Array) -> bool:
	if not (mask is float or mask is int) or mask < 0 or mask >= (1 << (4 * stations.size())) or mask != int(mask):
		return false
	for i in stations.size():
		var code := choice(int(mask), i)
		if code != EMPTY and code not in stations[i]:
			return false
	return true


static func build_kit(jet: Node3D, layout: Dictionary, defaults: Array) -> Dictionary:
	# Artwork packs are optional and independently installed.
	var kit := layout.duplicate()
	kit.options = []
	kit.full = 0
	for i in layout.parts.size():
		var options := [EMPTY]
		var pylon := jet.get_node_or_null(layout.parts[i])
		if pylon:
			for store in pylon.get_children():
				options.append(store.get_meta("store_code"))
		kit.options.append(options)
		if defaults[i] in options:
			kit.full |= defaults[i] << (4 * i)
	return kit


static func apply_mask(jet: Node3D, layout: Dictionary, mask: int) -> void:
	for i in layout.parts.size():
		var pylon := jet.get_node(layout.parts[i])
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


## Meshes in `own` are weapons of this aircraft alone, by code, with their middle on the axis.
static func mount(jet: Node3D, layout: Dictionary, stations: Array, seats: Array, tips := [], own := {}) -> bool:
	if not jet.has_node(layout.name + "Body") or jet.has_node(layout.parts[0]):
		return false
	var pod := _targeting_pod()
	var pack := Pack.available()
	var collection := Warthog.available()
	if not (pod or pack or collection or own):
		return false
	for i in layout.parts.size():
		var pylon := Node3D.new()
		pylon.name = layout.parts[i]
		pylon.position = seats[i]
		if i in tips:
			pylon.rotation.x = deg_to_rad(-2.5)
		jet.add_child(pylon)
		for code in stations[i]:
			var store: MeshInstance3D
			if own.has(code):
				store = MeshInstance3D.new()
				store.mesh = own[code]
			elif code == POD and pod:
				store = pod
			elif pack and code in US:
				store = Pack.item(US[code])
			elif collection and code in COLLECTION:
				store = Warthog.item(COLLECTION[code])
			else:
				continue
			store.name = layout.labels[code].trim_suffix("*")
			store.set_meta("store_code", code)
			if not own.has(code):
				store.position = -(store.basis * store.get_aabb().get_center())
			if i not in tips:
				store.position.y -= DROP[code]
			pylon.add_child(store)
	return true
