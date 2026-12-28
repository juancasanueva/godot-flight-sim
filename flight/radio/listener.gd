extends RefCounted
## One place of the game that the radio keeps an ear on. Events carry their time on the
## clock of the sortie: whatever lies between the last look and this one is news.
const MILE := 1852.0
const NEAR_BY := 1500.0 # Jets this close fly together.

var radio: Control


func begin(_game: Node) -> void:
	pass


func listen(_game: Node, _from: float, _to: float, _dt: float) -> void:
	pass


static func new_at(time: float, from: float, to: float) -> bool:
	return time >= from and time < to


## Degrees from north, to the next ten: 0 to 350.
static func course(way: Vector3) -> int:
	return posmod(roundi(rad_to_deg(atan2(way.x, -way.z)) / 10), 36) * 10


## Radians to the right of the nose, as seen on a map.
static func aside(frame: Basis, way: Vector3) -> float:
	var nose := -frame.z
	return wrapf(atan2(way.x, -way.z) - atan2(nose.x, -nose.z), -PI, PI)


## "Two bandits, bearing 040, 12 miles, hot."
static func contact(count: int, from: Vector3, at: Vector3, velocity: Vector3) -> Array:
	var way := at - from
	var facing := velocity.normalized().dot(-way.normalized())
	return ["count.%d" % count if count < 5 else "count.many", "bear.%03d" % course(way),
		"range.%d" % clampi(roundi(way.length() / MILE), 1, 40), "hot" if facing > .6 else ("cold" if facing < -.6 else "flank")]


static func two_seats(game: Node) -> bool:
	return game.effects.trim.pilot.has_node("RearPilot") and not game.ejection.active


## Whoever warns the pilot first: the back seat, a wingman, the controller, or the jet.
func caller(game: Node) -> String:
	if two_seats(game):
		return "back"
	var mate: String = radio.war.mate()
	if mate:
		return mate
	return "magic" if radio.war.awacs else "cockpit"


func magic(lines: Array, weight: int = radio.CALL, life := 6.0) -> bool:
	var head: Array = ["hail"] if radio.callsign == "Skyline 1" else radio.hail() + ["self"]
	return radio.say("magic", head + lines, weight, life)
