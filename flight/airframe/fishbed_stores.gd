extends "res://flight/airframe/station_stores.gd"
## The MiG-21bis: two pylons under each wing and one below the fuselage, with its own missiles, rockets, bombs and
## tanks. Every weapon brings its rail and has its origin at the foot of the pylon. Left and right as the pilot sees them.

const ART := "res://models/local/fishbed_stores.glb"
const AIRFRAME := "res://models/local/fishbed.glb"
# In the place of the American weapons, which this jet does not carry. Three places mean something else by station.
enum { R3S = AIM9, R60 = AIM9X, R3R = AIM120, R13 = AGM65, FAB250 = GBU12, TANK = JDAM_L, S24 = JDAM_S, FAB500 = GBU24, UB16 = AGM88, UB32 = POD }
const TANK800 := FAB500 # On the centreline.
const PAIR := UB32 # Two R-60M on one launcher, on the outer pylons.
const OUTER := [PAIR, R60, R13, R3S, R3R, UB16, S24, FAB250, TANK]
const INNER := [R3R, R13, R3S, R60, UB16, UB32, S24, FAB250, FAB500]
const CENTRE := [TANK, TANK800]
const STATIONS := [OUTER, INNER, CENTRE, INNER, OUTER]
const DEFAULT := [PAIR, R3R, TANK, R3R, PAIR]
const KIT := {
	"name": "Fishbed",
	"parts": ["FishbedPylon1", "FishbedPylon2", "FishbedPylon3", "FishbedPylon4", "FishbedPylon5"],
	"shortcuts": SHORTCUTS,
	"stations": ["L OUTER", "L INNER", "CENTRE", "R INNER", "R OUTER"],
	"hint": "Heavy bombs and the large pods inside, missiles in pairs outside",
	"labels": ["Empty", "R-3S", "R-60M", "R-3R", "R-13M", "FAB-250", "490 l tank", "S-24", "FAB-500", "UB-16", "UB-32", "Clean", "Default"],
	# Where a label differs from the list above, by station.
	"names": [{PAIR: "R-60M ×2"}, {}, {TANK800: "800 l tank"}, {}, {PAIR: "R-60M ×2"}],
	"slot_count": FIRST_PYLON + 5,
}
const ITEMS := {R3S: "R3S", R60: "R60M", R3R: "R3R", R13: "R13M", FAB250: "FAB250", S24: "S24", FAB500: "FAB500", UB16: "UB16", UB32: "UB32"}
# The foot of each pylon, and the pylon with its own origin from there.
const SEATS := {OUTER: Vector3(2.65, -.629, 1.75), INNER: Vector3(2.01, -.645, .85), CENTRE: Vector3(0, -1.057, .07)}
const BEAMS := {OUTER: ["FishbedPylon", .243], INNER: ["InnerPylon", 0.0], CENTRE: ["FishbedCenterPylon", .181]}
const AHEAD := {OUTER: 0.0, INNER: -.12, CENTRE: 0.0} # The inner pylon reaches farther forward.
const TANKS := {OUTER: -.25, CENTRE: .13} # The middle of the 490 l tank, aft of the pylon's.
const TANK_TOP := .223
static var _art := {}


static func valid(mask: Variant) -> bool:
	return valid_mask(mask, STATIONS)


static func kit_for(jet: Node3D) -> Dictionary:
	return build_kit(jet, KIT, DEFAULT)


static func apply(jet: Node3D, mask: int) -> void:
	apply_mask(jet, KIT, mask)


static func label_of(station: int, code: int) -> String:
	return KIT.names[station].get(code, KIT.labels[code])


static func _collect(path: String, names: Array) -> void:
	if not ResourceLoader.exists(path):
		return
	var source := (load(path) as PackedScene).instantiate()
	for name: String in names:
		var part := source.get_node_or_null(name) as MeshInstance3D
		if part:
			_art[name] = part.mesh
	source.free()


## The mesh of a store at a station. Two codes mean something else there.
static func _shape(station: int, code: int) -> String:
	if code == TANK:
		return "FishbedTank"
	if code == PAIR and STATIONS[station] == OUTER:
		return "R60MPort" if station == 0 else "R60MStarboard"
	return "Tank800" if code == TANK800 and STATIONS[station] == CENTRE else ITEMS[code]


static func fit(jet: Node3D) -> void:
	# The model brings one of each at its origin.
	for name in ["FishbedTank", "FishbedPylon", "FishbedCenterPylon"]:
		var spare := jet.get_node_or_null(name)
		if spare:
			spare.free()
	if not jet.has_node("FishbedBody") or jet.has_node(KIT.parts[0]):
		return
	if _art.is_empty():
		_collect(ART, ITEMS.values() + ["R60MPort", "R60MStarboard", "Tank800", "InnerPylon"])
		_collect(AIRFRAME, ["FishbedTank", "FishbedPylon", "FishbedCenterPylon"])
	for i in KIT.parts.size():
		var place: Array = STATIONS[i]
		var pylon := Node3D.new()
		pylon.name = KIT.parts[i]
		pylon.position = SEATS[place] * Vector3(-1 if i < 2 else 1, 1, 1)
		jet.add_child(pylon)
		for code: int in place:
			if _art.has(_shape(i, code)):
				pylon.add_child(_hang(i, code))
	apply(jet, kit_for(jet).full)


# A store comes and goes with its pylon.
static func _hang(station: int, code: int) -> MeshInstance3D:
	var place: Array = STATIONS[station]
	var store := MeshInstance3D.new()
	store.name = label_of(station, code)
	store.mesh = _art[_shape(station, code)]
	store.set_meta("store_code", code)
	store.position = Vector3(0, -TANK_TOP, TANKS[place]) if code == TANK else Vector3(0, 0, AHEAD[place])
	var beam := MeshInstance3D.new()
	beam.name = "Pylon"
	beam.mesh = _art.get(BEAMS[place][0])
	store.add_child(beam)
	beam.position = Vector3.UP * BEAMS[place][1] - store.position
	return store
