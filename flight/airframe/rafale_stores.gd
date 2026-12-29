extends "res://flight/airframe/station_stores.gd"
## The naval Rafale: its own missiles and bombs, those it shares with the Mirage, and the guided
## ones of the packs. Rails belong to the airframe; pylons come with their store. Left and right as
## the pilot sees them. The naval version has no second station in front of the centreline.

const ART := "res://models/local/rafale_stores.glb"
const AIRFRAME := "res://models/local/rafale.glb"
const Mirage := preload("res://flight/airframe/mirage_stores.gd")
# In the place of the American weapons, which this jet does not carry.
enum { MAGIC = AIM9, MICA = AIM9X, METEOR = AIM120, HAMMER = AGM65, TANK = JDAM_L, SCALP = JDAM_S, EXOCET = AGM88 }
const ITEMS := {METEOR: "Meteor", HAMMER: "Hammers", SCALP: "Scalp", EXOCET: "Exocet"}
const TIP := [MAGIC, MICA]
const OUTER := [MAGIC, MICA, GBU12]
const INNER := [HAMMER, GBU12, TANK, SCALP, GBU24]
const AFT := [MICA, METEOR]
const CENTRE := [TANK, SCALP, GBU24, EXOCET]
const STATIONS := [TIP, OUTER, INNER, AFT, CENTRE, [POD], AFT, INNER, OUTER, TIP]
const DEFAULT := [MICA, MICA, HAMMER, METEOR, TANK, POD, METEOR, HAMMER, MICA, MICA]
const KIT := {
	"name": "Rafale",
	"parts": ["RafalePylon1", "RafalePylon2", "RafalePylon3", "RafalePylon4", "RafalePylon5",
		"RafalePylon6", "RafalePylon7", "RafalePylon8", "RafalePylon9", "RafalePylon10"],
	"shortcuts": SHORTCUTS,
	"stations": ["L TIP", "L OUTER", "L WING", "L AFT", "CENTRE", "R INTAKE", "R AFT", "R WING", "R OUTER", "R TIP"],
	"hint": "MICA and Meteor for the air, AASM, SCALP and Exocet for the rest",
	"labels": ["Empty", "Magic 2", "MICA", "Meteor", "AASM ×3", "GBU-12", "Drop tank", "SCALP",
		"GBU-24", "Exocet", "Target pod", "Clean", "Default"],
	"slot_count": FIRST_PYLON + 10,
}
# Where a store hooks on: the side of the launcher, the middle of a rail, the foot of a pylon.
const SEATS := {
	TIP: Vector3(5.358, .005, 3.60), OUTER: Vector3(3.36, -.395, 2.05), INNER: Vector3(2.19, -.240, 2.35),
	AFT: Vector3(1.279, -.294, 3.0), CENTRE: Vector3(0, -.665, .45), [POD]: Vector3(1.0, -.610, -1.15)}
# How that place slopes, nose down, leans outwards and turns its tail inwards. Degrees.
const SLOPE := {TIP: 5.4, OUTER: .36, AFT: 2.8}
const LEAN := {TIP: 90.0, AFT: 36.0}
const TOE := {AFT: 3.2}
# From the hooks down to the axis, and the hooks aft of the middle of a store.
const HANG := {MAGIC: .098, MICA: .098, METEOR: .105, HAMMER: .07, TANK: .197, SCALP: .25, EXOCET: .19}
const HOOKS := {SCALP: .40, GBU12: .60, GBU24: .49}
# The middle of the tank: clear of the nose strut in front and of the tail hook behind.
const TANKS := {INNER: 1.81, CENTRE: 1.20}
# The pylons, by place, with their top just inside the skin.
const BEAMS := {INNER: ["WingPylon", Vector3(2.19, .090, 2.35)], CENTRE: ["CentrePylon", Vector3(0, -.405, .45)],
	[POD]: ["ChinPylon", Vector3(1.0, -.450, -1.15)]}
static var _art := {}


static func valid(mask: Variant) -> bool:
	return valid_mask(mask, STATIONS)


static func kit_for(jet: Node3D) -> Dictionary:
	return build_kit(jet, KIT, DEFAULT)


static func apply(jet: Node3D, mask: int) -> void:
	apply_mask(jet, KIT, mask)


static func _collect(path: String, names: Array) -> void:
	if not ResourceLoader.exists(path):
		return
	var source := (load(path) as PackedScene).instantiate()
	for name: String in names:
		var part := source.get_node_or_null(name) as MeshInstance3D
		if part:
			_art[name] = part.mesh
	source.free()


static func own() -> Dictionary:
	if _art.is_empty():
		_collect(ART, ITEMS.values() + ["WingPylon", "CentrePylon", "ChinPylon"])
		_collect(AIRFRAME, ["RafaleTank"])
	var found := {}
	for code in ITEMS:
		if _art.has(ITEMS[code]):
			found[code] = _art[ITEMS[code]]
	if _art.has("RafaleTank"):
		found[TANK] = _art.RafaleTank
	var shared: Dictionary = Mirage.own()
	for code in [[MAGIC, Mirage.MAGIC], [MICA, Mirage.MICA]]:
		if shared.has(code[1]):
			found[code[0]] = shared[code[1]]
	return found


static func _side(station: int) -> int:
	return -1 if station < 4 else 0 if station == 4 else 1


static func fit(jet: Node3D) -> void:
	var seats := []
	for i in KIT.parts.size():
		seats.append(SEATS[STATIONS[i]] * Vector3(_side(i) if i != 4 else 1, 1, 1))
	if not mount(jet, KIT, STATIONS, seats, [], own()):
		return
	for i in KIT.parts.size():
		var place: Array = STATIONS[i]
		var side := _side(i)
		var pylon := jet.get_node(KIT.parts[i]) as Node3D
		pylon.basis = Basis(Vector3.UP, -deg_to_rad(TOE.get(place, 0.0)) * side) \
			* Basis(Vector3.RIGHT, -deg_to_rad(SLOPE.get(place, 0.0))) * Basis(Vector3.BACK, deg_to_rad(LEAN.get(place, 0.0)) * side)
		for store: MeshInstance3D in pylon.get_children():
			var code: int = store.get_meta("store_code")
			if HANG.has(code):
				store.position.y += DROP[code] - HANG[code]
			store.position.z -= HOOKS.get(code, 0.0)
			if code == TANK:
				store.position.z = TANKS[place] - pylon.position.z
			# The tank sits against the skin on the saddle of its own.
			if BEAMS.has(place) and code != TANK and _art.has(BEAMS[place][0]):
				# Shown and hidden with the store, but at rest in the frame of the airframe.
				var beam := MeshInstance3D.new()
				beam.name = BEAMS[place][0]
				beam.mesh = _art[beam.name]
				store.add_child(beam)
				var top: Vector3 = BEAMS[place][1]
				beam.transform = (pylon.transform * store.transform).affine_inverse() * Transform3D(Basis.IDENTITY, top)
	apply(jet, kit_for(jet).full)
