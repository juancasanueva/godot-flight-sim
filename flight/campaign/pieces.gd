extends RefCounted
## The movable parts of the war. They hold plain values only and point to each other by
## id, so that a whole campaign can be written to disk and read back as it was.


class Piece:
	var id := 0
	var side := 0
	var title := ""

	func keep() -> Dictionary:
		var out := {}
		for property in get_property_list():
			if property.usage & PROPERTY_USAGE_SCRIPT_VARIABLE:
				var value = get(property.name)
				out[property.name] = value.duplicate(true) if value is Array or value is Dictionary else value
		return out

	func wake(data: Dictionary) -> void:
		for key in data:
			var old = get(key)
			if old is Array:
				old.assign(data[key])
			elif old != null:
				set(key, data[key])


## How high a way is on the leg to its point i, 0 to 1 along it.
static func height(route: Array, i: int, w: float) -> float:
	return lerpf(route[i - 1].height, route[i].height, change(route, i, w))


## How much of the climb or the descent is done by then: at the new height soon, but down to
## the field only at the end.
static func change(route: Array, i: int, w: float) -> float:
	return smoothstep(.6, 1, w) if i == route.size() - 1 else smoothstep(0, .35, w)


## A place on the board: who holds it and what still stands there.
class Site extends Piece:
	var works: Array[Dictionary] = [] # model, at, turn, health, said (its health as we last saw it)
	var taking := 0.0 # How far the other side is with occupying it, 0 to 1.
	var since := 0.0 # When it last changed hands.
	var scouted := -INF # When our side last had a good look at it.


## Anything on the ground or at sea with vehicles: seen or not, alive or not.
class Unit extends Piece:
	var kind := ""
	var at := 0 # Index of its place.
	var vehicles := PackedStringArray()
	var full := 0
	var raised := 0.0
	var seen := -INF # Last time the other side saw it, where, and how well (0 to 1).
	var seen_at := Vector2.ZERO
	var known := 0.0
	var spared := 0.0 # Fractions of a vehicle still to be lost or to arrive.


class Battalion extends Unit:
	var next := -1 # The place it is on the way to, and how far along it is.
	var gone := 0.0
	var goal := -1
	var dug := 0.0 # Dug in, 0 to 1.
	var fighting := false
	var retreating := false
	var luck := 1.0 # Of this battle.
	var rested := 0.0 # When it can attack again.


class Battery extends Unit:
	var spot := Vector2.ZERO
	var rounds := 0
	var ready := 0.0 # When it stands and works: after a move, or after suppression.
	var last := -INF # Its last shot.
	var round_trip := PackedVector2Array() # The course of ships.
	var sailed := 0.0
	var course := 0.0


class Squadron extends Piece:
	var type := ""
	var base := 0 # Index of a place, or one of the constants in war.gd.
	var ready := 0
	var resting: Array[float] = [] # When each jet that has landed can fly again.
	var full := 0
	var sorties := 0
	var kills := 0
	var lost := 0
	var coming := 0.0 # Fraction of the next new aircraft.
	var own := false # The player's.


class Package extends Piece:
	var code := ""
	var task := 0
	var what := "" # "work", "unit", "area" or "flight"
	var target := 0 # Index of a place or id of a unit or flight.
	var at := Vector2.ZERO
	var on := 0.0 # Time on target.
	var flights: Array[int] = []
	var ours := false # Planned by the player.


class Flight extends Piece:
	var package := 0
	var squadron := 0
	var type := ""
	var task := 0
	var jets := 0
	var full := 0
	var leave := 0.0
	var on := 0.0
	var stay := 0.0
	var home := 0.0
	var route: Array[Dictionary] = [] # name, at, height, time
	var status := 0
	var stores := [] # Weapon and how many of it each jet carries.
	var at := Vector2.ZERO # Where it is, and how high.
	var height := 0.0
	var done := false # It has been over the target.
	var delays := 0
	var lost := 0
	var shots := 0
	var kills := 0
	var hits := 0
	var seat := -1 # The player's, or -1.
	var live := false # It flies in the world and not in the tables.
	var seen := -INF # Last time the other side had it on radar.
	var seen_at := Vector2.ZERO
	var note := ""
