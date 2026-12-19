extends "res://flight/airframe/station_stores.gd"
## The Gripen's fixed launchers stay on the body.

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
	"shortcuts": SHORTCUTS,
	"stations": ["L TIP", "L OUTER", "L INNER", "CENTRE", "INTAKE", "R INNER", "R OUTER", "R TIP"],
	"hint": "* AGM-88 HARM is a game-only option",
	"labels": ["Empty", "AIM-9", "AIM-9X", "AIM-120", "AGM-65", "GBU-12", "JDAM L", "JDAM S",
		"GBU-24", "AGM-88*", "Target pod", "Clean", "Default"],
	"slot_count": FIRST_PYLON + 8,
}
# Seat positions in airframe space, from the pilot's left to right. Tip
# launchers face outwards; other stores hang below the pylon by their radius.
const SEATS := [
	Vector3(-4.354, -.230, 3.14), Vector3(-2.956, -.562, 2.45), Vector3(-2.006, -.531, 1.75),
	Vector3(0, -.972, 1.36), Vector3(.82, -.836, -1.02),
	Vector3(2.006, -.531, 1.75), Vector3(2.956, -.562, 2.45), Vector3(4.354, -.230, 3.14),
]


static func valid(mask: Variant) -> bool:
	return valid_mask(mask, STATIONS)


static func kit_for(jet: Node3D) -> Dictionary:
	return build_kit(jet, KIT, DEFAULT)


static func apply(jet: Node3D, mask: int) -> void:
	apply_mask(jet, KIT, mask)


static func fit(jet: Node3D) -> void:
	if mount(jet, KIT, STATIONS, SEATS, [0, 7]):
		apply(jet, kit_for(jet).full)
