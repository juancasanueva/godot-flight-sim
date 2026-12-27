extends RefCounted
## The Bay as a board: the places both sides want, the ways between them and what
## stands on each. Metres in the frame of scenery/bay.gd, +x east, +y south (world z).

enum { BLUE, RED }
enum Kind { TOWN, AIRFIELD, RADAR, DEPOT, PORT, HEADQUARTERS, POWER }

const BOUNDS := Rect2(-9900, -16000, 36400, 50900)
const KIND_NAMES := ["Town", "Airfield", "Radar site", "Fuel depot", "Port", "Headquarters", "Power station"]
## Where the reinforcements of each side come in.
const ENTRIES := [["leandro", "berkeley"], ["montara", "rafael"]]
## The war is lost with this field, and won without the enemy on any.
const HOME := "kngz"
const CARRIER := Vector2(-7800, 3500)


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


static var PLACES: Array[Place] = [
	# San Francisco.
	Place.new(["presidio", "Presidio", Kind.TOWN, Vector2(1450, 2350), BLUE, 1.2, ["sausalito", "downtown", "sunset"]]),
	Place.new(["downtown", "Downtown San Francisco", Kind.TOWN, Vector2(6885, 3300), BLUE, 3.0, ["presidio", "mission", "treasure"]]),
	Place.new(["sunset", "Sunset", Kind.TOWN, Vector2(-1100, 7100), BLUE, 1.0, ["presidio", "mission", "daly"]]),
	Place.new(["mission", "Mission", Kind.TOWN, Vector2(5215, 7000), BLUE, 1.2, ["downtown", "sunset", "hunters", "daly"]]),
	Place.new(["hunters", "Hunters Point", Kind.PORT, Vector2(9000, 10250), BLUE, 1.4, ["mission", "south"]]),
	Place.new(["daly", "Daly City", Kind.TOWN, Vector2(900, 14300), BLUE, 1.2, ["sunset", "mission", "pacifica", "south", "bruno"]]),
	Place.new(["bruno", "San Bruno Mountain", Kind.RADAR, Vector2(3900, 14780), BLUE, 1.6, ["daly", "south"]]),
	# The peninsula.
	Place.new(["south", "South San Francisco", Kind.DEPOT, Vector2(7000, 18100), RED, 1.4, ["hunters", "daly", "bruno", "ksfo"]]),
	Place.new(["pacifica", "Pacifica", Kind.TOWN, Vector2(-600, 22700), RED, 1.0, ["daly", "montara"]]),
	Place.new(["ksfo", "San Francisco International", Kind.AIRFIELD, Vector2(10300, 21700), RED, 2.6, ["south", "burlingame"], "KSFO"]),
	Place.new(["burlingame", "Burlingame", Kind.POWER, Vector2(10200, 26300), RED, 1.0, ["ksfo", "mateo"]]),
	Place.new(["mateo", "San Mateo", Kind.HEADQUARTERS, Vector2(13600, 28700), RED, 1.8, ["burlingame", "ksql", "khaf"]]),
	Place.new(["ksql", "San Carlos", Kind.AIRFIELD, Vector2(19900, 33900), RED, 1.8, ["mateo"], "KSQL"]),
	Place.new(["summit", "Montara Mountain", Kind.RADAR, Vector2(300, 28280), RED, 1.4, ["montara"]]),
	Place.new(["montara", "Montara beachhead", Kind.PORT, Vector2(-3300, 30500), RED, 1.8, ["pacifica", "khaf", "summit"]]),
	Place.new(["khaf", "Half Moon Bay", Kind.AIRFIELD, Vector2(-1900, 33700), RED, 1.8, ["montara", "mateo"], "KHAF"]),
	# Marin.
	Place.new(["sausalito", "Sausalito", Kind.TOWN, Vector2(-750, -4500), RED, 1.2, ["presidio", "valley", "hill"]]),
	Place.new(["hill", "Hill 88", Kind.RADAR, Vector2(-4700, -1050), RED, 1.4, ["sausalito"]]),
	Place.new(["valley", "Mill Valley", Kind.TOWN, Vector2(-5400, -9300), RED, 1.0, ["sausalito", "rafael"]]),
	Place.new(["rafael", "San Rafael", Kind.DEPOT, Vector2(-3700, -13800), RED, 1.4, ["valley", "richmond"]]),
	# The east side.
	Place.new(["richmond", "Richmond refinery", Kind.DEPOT, Vector2(9900, -12300), RED, 1.6, ["rafael", "cerrito"]]),
	Place.new(["cerrito", "El Cerrito", Kind.TOWN, Vector2(14500, -10300), BLUE, 1.0, ["richmond", "berkeley"]]),
	Place.new(["berkeley", "Berkeley", Kind.TOWN, Vector2(17900, -5700), BLUE, 1.2, ["cerrito", "emeryville"]]),
	Place.new(["emeryville", "Emeryville", Kind.POWER, Vector2(16700, -1200), BLUE, 1.0, ["berkeley", "oakland", "port"]]),
	Place.new(["oakland", "Oakland", Kind.HEADQUARTERS, Vector2(18400, 1900), BLUE, 2.4, ["emeryville", "port", "kngz", "koak"]]),
	Place.new(["port", "Port of Oakland", Kind.PORT, Vector2(12800, 1650), BLUE, 1.6, ["emeryville", "oakland", "treasure"]]),
	Place.new(["treasure", "Treasure Island", Kind.DEPOT, Vector2(9450, -450), BLUE, 1.2, ["downtown", "port"]]),
	Place.new(["kngz", "NAS Alameda", Kind.AIRFIELD, Vector2(14100, 3600), BLUE, 3.0, ["oakland", "koak"], "KNGZ"]),
	Place.new(["koak", "Oakland International", Kind.AIRFIELD, Vector2(22000, 11300), BLUE, 2.2, ["oakland", "kngz", "leandro"], "KOAK"]),
	Place.new(["leandro", "San Leandro", Kind.TOWN, Vector2(25600, 13000), BLUE, 1.0, ["koak"]]),
]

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

static var _index := {}


static func index(id: String) -> int:
	if _index.is_empty():
		for i in PLACES.size():
			_index[PLACES[i].id] = i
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
