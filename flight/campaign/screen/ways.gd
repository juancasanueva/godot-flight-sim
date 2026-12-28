extends RefCounted
## Changes the player makes to the way of a flight, with times that stay true: every leg is
## flown at the speed of the staff, and the hour over the target is kept if it can be.
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Staff := preload("res://flight/campaign/staff.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const HASTE := 60.0 # Nobody can leave sooner than this from now.


## Turns only: runways and targets stay where they are. The player's own flights only.
static func movable(war: War, flight: Pieces.Flight, i: int) -> bool:
	if flight == null or flight.side != Theatre.BLUE or flight.status >= Skies.OUT or flight.live:
		return false
	var package := war.package(flight.package)
	if flight.seat < 0 and not (package and package.ours):
		return false
	return turn(flight.route, i)


static func turn(route: Array, i: int) -> bool:
	return i > 0 and i < route.size() - 1 and not route[i].name in ["Target", "Station"]


static func move(war: War, flight: Pieces.Flight, i: int, at: Vector2) -> void:
	if not movable(war, flight, i):
		return
	put(flight.route, i, at)
	time(flight.route, flight.on)
	take_times(flight)
	var late := war.clock + HASTE - flight.leave
	if late <= 0:
		return
	# Too long a way for that hour: everybody who has not left waits.
	var package := war.package(flight.package)
	package.on += late
	for id in package.flights:
		var other := war.flight(id)
		if other.status < Skies.OUT and not other.live:
			for point in other.route:
				point.time += late
			take_times(other, other.on + late)


## The same in the air, for a turn from the one that is flown to: what is behind stays as it was.
static func bend(flight: Pieces.Flight, i: int, at: Vector2, leg: int) -> void:
	if i < leg or not turn(flight.route, i):
		return
	var past := flight.route.slice(0, leg).map(func(point: Dictionary) -> float: return point.time)
	put(flight.route, i, at, leg)
	time(flight.route, flight.on)
	for j in past.size():
		flight.route[j].time = past[j]
	flight.home = flight.route[-1].time


## A turn to another place, and the way there and on as high as the ground asks for.
static func put(route: Array, i: int, at: Vector2, first := 1) -> void:
	route[i].at = inside(at)
	Staff.lift(route, first)


static func inside(at: Vector2) -> Vector2:
	return at.clamp(Theatre.BOUNDS.position, Theatre.BOUNDS.end)


static func take_times(flight: Pieces.Flight, on := -1.0) -> void:
	if on >= 0:
		flight.on = on
	flight.leave = flight.route[0].time
	flight.home = flight.route[-1].time


## Sets the times of a way so that its target is reached at an hour. Gives the take-off.
static func time(route: Array, on: float) -> float:
	var goal := route.size() - 1
	for i in route.size():
		if route[i].name in ["Target", "Station"]:
			goal = i
			break
	route[goal].time = on
	for i in range(goal, 0, -1):
		route[i - 1].time = route[i].time - _leg(route, i) - route[i - 1].stay
	for i in range(goal + 1, route.size()):
		route[i].time = route[i - 1].time + route[i - 1].stay + _leg(route, i)
	return route[0].time


# Seconds from the point before to this one.
static func _leg(route: Array, i: int) -> float:
	return maxf(5, route[i - 1].at.distance_to(route[i].at) / Roster.CRUISE) + (Staff.FORMING if i == 1 else 0.0)
