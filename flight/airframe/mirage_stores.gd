extends "res://flight/airframe/station_stores.gd"
## French weapons of its own, and the guided ones of the shared packs. Eight pylons belong to the
## airframe; the one on the centreline comes with its store. Left and right as the pilot sees them.

const ART := "res://models/local/mirage_stores.glb"
# In the place of the American missiles, which this jet does not carry.
enum { MAGIC = AIM9, MICA = AIM9X, SAMP = AIM120 }
const ITEMS := {MAGIC: "Magic2", MICA: "Mica", SAMP: "Samp25"}
const OUTER := [MAGIC, MICA, SAMP, GBU12, JDAM_S]
const INNER := [SAMP, AGM65, GBU12, JDAM_L, JDAM_S, GBU24]
const FLANK := [MICA, SAMP, JDAM_S] # The fins of the GBU-12 would reach into the belly.
const CENTRE := [SAMP, JDAM_L, JDAM_S, GBU24]
const STATIONS := [OUTER, INNER, FLANK, FLANK, CENTRE, FLANK, FLANK + [POD], INNER, OUTER]
const DEFAULT := [MAGIC, SAMP, MICA, MICA, EMPTY, MICA, MICA, SAMP, MAGIC]
const KIT := {
	"name": "Mirage",
	"parts": ["MiragePylon1", "MiragePylon2", "MiragePylon3", "MiragePylon4", "MiragePylon5",
		"MiragePylon6", "MiragePylon7", "MiragePylon8", "MiragePylon9"],
	"shortcuts": SHORTCUTS,
	"stations": ["L OUTER", "L INNER", "L FWD", "L AFT", "CENTRE", "R AFT", "R FWD", "R INNER", "R OUTER"],
	"hint": "Magic 2, MICA and SAMP Type 25 are its own",
	"labels": ["Empty", "Magic 2", "MICA", "SAMP 25", "AGM-65", "GBU-12", "JDAM L", "JDAM S",
		"GBU-24", "", "Target pod", "Clean", "Default"],
	"slot_count": FIRST_PYLON + 9,
}
# Middle of the underside of each pylon where a store hooks on, to the pilot's right.
const RIGHT := {5: Vector3(.846, -.625, 3.15), 6: Vector3(.76, -.688, -1.15), 7: Vector3(2.342, -.670, 1.7), 8: Vector3(3.33, -.697, 2.53)}
# How that underside slopes, nose down, and leans with the flank of the fuselage. Degrees.
const SLOPE := {4: 2.0, 5: 4.0, 7: 2.0, 8: 2.54}
const LEAN := {5: 9.9, 6: 9.9}
# From the hooks down to the axis, and the hooks aft of the middle of a store.
const HANG := {MAGIC: .098, MICA: .098, SAMP: .17, AGM65: .165}
const HOOKS := {SAMP: -.34, GBU12: .60, JDAM_L: -.28, JDAM_S: -.19, GBU24: .49}
# The centre pylon in the frame of the airframe, its top just inside the belly, and its hooks.
const BELLY := Vector3(0, -.850, 1.26)
const BELLY_HOOKS := Vector3(0, -.867, .76)
static var _art := {}


static func valid(mask: Variant) -> bool:
	return valid_mask(mask, STATIONS)


static func kit_for(jet: Node3D) -> Dictionary:
	return build_kit(jet, KIT, DEFAULT)


static func apply(jet: Node3D, mask: int) -> void:
	apply_mask(jet, KIT, mask)


static func own() -> Dictionary:
	if _art.is_empty() and ResourceLoader.exists(ART):
		var source := (load(ART) as PackedScene).instantiate()
		for name: String in ITEMS.values() + ["CentrePylon"]:
			var part := source.get_node_or_null(name) as MeshInstance3D
			if part:
				_art[name] = part.mesh
		source.free()
	var found := {}
	for code in ITEMS:
		if _art.has(ITEMS[code]):
			found[code] = _art[ITEMS[code]]
	return found


static func fit(jet: Node3D) -> void:
	var seats := []
	for i in KIT.parts.size():
		var side: int = maxi(i, 8 - i)
		seats.append(BELLY_HOOKS if i == 4 else RIGHT[side] * Vector3(signf(i - 4), 1, 1))
	if not mount(jet, KIT, STATIONS, seats, [], own()):
		return
	for i in KIT.parts.size():
		var side: int = maxi(i, 8 - i)
		var pylon := jet.get_node(KIT.parts[i]) as Node3D
		pylon.basis = Basis(Vector3.BACK, deg_to_rad(LEAN.get(side, 0.0)) * signf(i - 4)) * Basis(Vector3.RIGHT, -deg_to_rad(SLOPE.get(side, 0.0)))
		for store: MeshInstance3D in pylon.get_children():
			var code: int = store.get_meta("store_code")
			if HANG.has(code):
				store.position.y += DROP[code] - HANG[code]
			store.position.z -= HOOKS.get(code, 0.0)
			if i == 4 and _art.has("CentrePylon"):
				# Shown and hidden with the store, but at rest in the frame of the airframe.
				var beam := MeshInstance3D.new()
				beam.name = "CentrePylon"
				beam.mesh = _art.CentrePylon
				store.add_child(beam)
				beam.transform = (pylon.transform * store.transform).affine_inverse() * Transform3D(Basis.IDENTITY, BELLY)
	apply(jet, kit_for(jet).full)
