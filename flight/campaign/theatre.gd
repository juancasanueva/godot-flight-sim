extends RefCounted
## The board of the war: the places both sides want, the ways between them and what
## stands on each. What it holds depends on the city, see theatres/; `use` fills it in
## before anything of the war is made. Metres in the frame of the city, +x east, +y south
## (world z).
const Plan := preload("res://flight/campaign/theatres/plan.gd")
const Kind := Plan.Kind
const BLUE := Plan.BLUE
const RED := Plan.RED
const CITIES := {
	"bay": preload("res://flight/campaign/theatres/bay.gd"),
	"york": preload("res://flight/campaign/theatres/york.gd"),
	"cape": preload("res://flight/campaign/theatres/cape.gd"),
}
const KIND_NAMES := ["Town", "Airfield", "Radar site", "Fuel depot", "Port", "Headquarters", "Power station"]

static var plan: Plan
static var BOUNDS: Rect2
static var PLACES: Array[Place]
static var _index := {}


class Place:
	var id: String
	var title: String
	var kind: int
	var at: Vector2
	var side: int # Who holds it when the war begins.
	var worth: float # What the staffs would give for it, 1 for an ordinary town.
	var ways: Array # Ids of its neighbours.
	var code := "" # Of the airfield.

	func _init(values: Array) -> void:
		id = values[0]
		title = values[1]
		kind = values[2]
		at = values[3]
		side = values[4]
		worth = values[5]
		ways = values[6]
		if values.size() > 7:
			code = values[7]


## What stands on a place of each kind: model, how many, how much of its value each holds.
const WORKS := {
	Kind.TOWN: [],
	Kind.AIRFIELD: [["Runway", 2, 3.0], ["Shelter", 4, 1.0], ["FuelTank", 2, 1.0], ["Bunker", 1, 1.0], ["Tower", 1, .6]],
	Kind.RADAR: [["SiteRadar", 1, 4.0], ["Command", 1, 1.0], ["Tents", 1, .3]],
	Kind.DEPOT: [["FuelTank", 4, 1.0], ["Depot", 2, .7]],
	Kind.PORT: [["Depot", 3, 1.0], ["Hangar", 1, 1.0], ["FuelTank", 1, .8]],
	Kind.HEADQUARTERS: [["Command", 2, 2.0], ["Tents", 2, .5], ["Tower", 1, .5]],
	Kind.POWER: [["Power", 2, 1.0]],
}


static func _static_init() -> void:
	use("bay")


## Another city, another war.
static func use(city: String) -> void:
	if plan and plan.city == city:
		return
	plan = CITIES[city].new()
	BOUNDS = plan.bounds
	PLACES.assign(plan.places.map(func(row: Array) -> Place: return Place.new(row)))
	_index = {}
	for i in PLACES.size():
		_index[PLACES[i].id] = i


static func index(id: String) -> int:
	return _index[id]


static func place(id: String) -> Place:
	return PLACES[index(id)]


static func airfield(code: String) -> int:
	return PLACES.find_custom(func(p: Place) -> bool: return p.code == code)


static func index_near(at: Vector2) -> int:
	var best := 0
	for i in PLACES.size():
		if PLACES[i].at.distance_squared_to(at) < PLACES[best].at.distance_squared_to(at):
			best = i
	return best


static func name_near(at: Vector2) -> String:
	return PLACES[index_near(at)].title


## Shortest way over land and bridges from one place to another; passable(index) says
## where one may go. Empty when there is none, otherwise the places after the first.
static func way(from: int, to: int, passable: Callable) -> Array[int]:
	var reached := {from: 0.0}
	var back := {}
	var open: Array[int] = [from]
	while not open.is_empty():
		var here: int = open[0]
		for i in open:
			if reached[i] < reached[here]:
				here = i
		open.erase(here)
		if here == to:
			break
		for id: String in PLACES[here].ways:
			var next := index(id)
			if next != to and not passable.call(next):
				continue
			var far: float = reached[here] + PLACES[here].at.distance_to(PLACES[next].at)
			if far < reached.get(next, INF):
				reached[next] = far
				back[next] = here
				if next not in open:
					open.append(next)
	var path: Array[int] = []
	if to == from or not back.has(to):
		return path
	while to != from:
		path.push_front(to)
		to = back[to]
	return path
