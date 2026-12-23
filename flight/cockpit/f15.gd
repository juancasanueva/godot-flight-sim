extends "res://flight/cockpit/crafted_station.gd"
## What the pilot stations of the F-15E and the F-15EX share: gear, flaps, hook, starter
## handle, master arm and most of the lamps. Only the F-15E has models with baked light.
const Systems := preload("res://flight/cockpit/strike_systems.gd")
const FLAPS := 30.0 # Degrees when down.
const PULL := .018 # Metres that the starter handle comes out.

var _drawn := 0.0 # How far the starter handle is out.


func _init(aircraft: String, panel: Control, instruments: Faces, screens: Displays, model := "") -> void:
	super(aircraft, panel, instruments, screens, model)


func controls() -> Array[Node3D]:
	var order := super()
	order[1] = moving["Switch UFC"]
	order[4] = moving["Switch RADAR"]
	return order


func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: Systems = picture.systems
	var down := float(game.effects.gear_down)
	_lower(down, dt)
	jet.flaps = move_toward(jet.flaps, FLAPS * down, dt * 9 if dt > 0 else FLAPS)
	var trap: bool = faces.panel.deck_status == "APPROACH" or faces.panel.deck_status.begins_with("WIRE")
	jet.wheels = wheels
	jet.hook = trap
	jet.parked = game.panel.switches.cold
	jet.stick = _stick
	super(game, dt, spool, illumination)
	_flip("HOOK", not trap, dt)


func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	_turn("Switch UFC", .9 if states[1] else -.9)
	_turn("Switch RADAR", .8 if states[4] else -.8)
	for index in [1, 4]:
		moving["Switch UFC" if index == 1 else "Switch RADAR"].material_overlay = _glow if pending == index else null
	# The starter is a handle on a cable: pull it, do not tilt it.
	_drawn = lerpf(_drawn, float(states[2]), 1 - exp(-dt * 12) if dt > 0 else 1.0)
	moving["Switch START"].transform = _rest["Switch START"] * Transform3D(Basis.IDENTITY, Vector3(0, PULL * _drawn, 0))
	_flip("ARM", picture.nav.armed, dt)


func _lit(title: String) -> bool:
	var jet: Systems = picture.systems
	var ground := picture.weapon.begins_with("AGM")
	var fighting: bool = picture.nav.armed and picture.weapon != ""
	match title:
		"LOW ALT": return jet.lit("MINIMUM")
		"SAM": return picture.warning > 1
		"AI": return picture.contacts.any(func(contact) -> bool: return contact.hunting)
		"CAN UNLKD": return jet.parked and jet.core[1] < 40
		"A/A": return fighting and not ground
		"A/G": return fighting and ground
		"NAV": return not fighting
		"NOSE", "LEFT", "RIGHT": return wheels >= 1
		"GEAR UNSAFE": return wheels > 0 and wheels < 1
		"FLAP": return jet.flaps >= FLAPS
		"FLAP MOVING": return jet.flaps > 0 and jet.flaps < FLAPS
	return super(title)


# The cabin holds the pressure of 8000 feet from there up to 23000.
func _cabin() -> void:
	var height := maxf(0, faces.panel.altitude_ft * .001)
	_point("CABIN", 180 + 5.8 * (height if height < 8 else (8.0 if height < 23 else 8 + (height - 23) * .45)))
