extends Node3D
## Mission geometry and scoring use the same clock as the recorded aircraft.
const Commuter := preload("res://scenery/airport/commuter.glb")
const Beacon := preload("res://flight/activity/beacon.gd")
const ESCORT := 2
const RAVINE := 3
const DURATION := 60
const ARC := 11000.0
const CRUISE := 160.0
const START := Vector3(-2230, 475, -360)

# Follow the valley floor out of Marin. Gate heights come from the terrain
# at each point, not the height of the interpolated flight path.
const ENTRY := Vector2(-7118, -11914)
const VALLEY := [
	Vector2(-6738, -11233), Vector2(-6588, -10835),
	Vector2(-6460, -10426), Vector2(-6217, -10047),
	Vector2(-6001, -9652), Vector2(-5700, -9304),
	Vector2(-5402, -8955), Vector2(-5142, -8607),
]
const APERTURE := Vector2(100, 58)
const BEACON_RADIUS := 185.0

var _id := -1
var _liner: Node3D
var _beacon: Beacon
var _gates: Array[Transform3D] = []
var _passed: Array[float] = []
var _previous: Vector3
var _time := 0.0
var _close := 0.0
var _failure := ""

func clear() -> void:
	for child in get_children():
		child.free()
	_liner = null
	_beacon = null
	_gates.clear()
	_passed.clear()
	_time = 0
	_close = 0
	_failure = ""
	_id = -1

func begin(game: Node, id: int) -> void:
	clear()
	_id = id
	if id == ESCORT:
		_liner = Commuter.instantiate()
		add_child(_liner)
		var heading := _heading(0)
		var frame := Basis(Vector3.UP, -heading)
		game.plane.spawn(START + frame * Vector3(55, 10, 260), rad_to_deg(heading))
	elif id == RAVINE:
		_beacon = Beacon.new()
		add_child(_beacon)
		var from := ENTRY
		for point: Vector2 in VALLEY:
			var center := Vector3(point.x, game.bay.height_at(point.x, point.y) + 72, point.y)
			var direction := Vector3(point.x - from.x, 0, point.y - from.y)
			_gates.append(Transform3D(Basis.looking_at(direction), center))
			from = point
		var forward := -_gates[0].basis.z
		_previous = Vector3(ENTRY.x, game.bay.height_at(ENTRY.x, ENTRY.y) + 55, ENTRY.y)
		game.plane.spawn(_previous, rad_to_deg(atan2(forward.x, -forward.z)))
	present(0)

func _heading(t: float) -> float:
	return PI / 2 + (t - DURATION * .5) * CRUISE / ARC

func _route(t: float) -> Vector3:
	var h := _heading(t)
	var start := _heading(0)
	return START + Vector3(cos(start) - cos(h), 0, sin(start) - sin(h)) * ARC

func advance(game: Node, dt: float) -> void:
	if complete() or not _failure.is_empty():
		return
	_time = game.cannon.rounds.elapsed
	var p: Vector3 = game.plane.position
	if _id == ESCORT:
		if p.distance_to(marker()) <= 550:
			_close += dt
		if _arrived() and progress() < 40:
			_failure = "Escort lost · fewer than 40 seconds in formation"
	elif _id == RAVINE:
		_cross(game.bay, p)
		_previous = p

func _cross(bay: Node, p: Vector3) -> void:
	# Intersect the actual segment with the gate plane so even a fast pass
	# measures both the aperture and the AGL limit at the instant of crossing.
	var gate := _gates[progress()]
	var a := gate.basis.z.dot(_previous - gate.origin)
	var b := gate.basis.z.dot(p - gate.origin)
	if a <= 0 or b > 0:
		return
	var crossing := _previous.lerp(p, a / (a - b))
	var local := gate.inverse() * crossing
	var agl: float = crossing.y - bay.height_at(crossing.x, crossing.z)
	if agl >= 120:
		_failure = "Gate %d · fly below 120 m AGL" % (progress() + 1)
	elif agl <= 0 or (Vector2(local.x, local.y) / APERTURE).length() > 1:
		_failure = "Missed gate %d" % (progress() + 1)
	else:
		_passed.append(_time)

func present(t: float) -> void:
	if _id == ESCORT:
		t = clampf(t, 0, DURATION)
		_liner.position = _route(t)
		_liner.rotation = Vector3(0, -_heading(t), -.23)
	elif _id == RAVINE:
		var next := _passed.bsearch(t, false)
		for ring in _beacon.rings:
			ring.visible = next < _gates.size()
			if ring.visible:
				ring.transform = _gates[next].scaled_local(Vector3(
					APERTURE.x / BEACON_RADIUS, APERTURE.y / BEACON_RADIUS, 1))
			next += 1

func progress() -> int:
	if _id == ESCORT:
		return mini(DURATION, floori(_close + .000001))
	return _passed.size()

func goal() -> int:
	return DURATION if _id == ESCORT else _gates.size()

func marker() -> Vector3:
	if _id == ESCORT:
		return _route(minf(_time, DURATION))
	if _id == RAVINE and progress() < goal():
		return _gates[progress()].origin
	return Vector3.ZERO

func failure() -> String:
	return _failure

func _arrived() -> bool:
	return _time >= DURATION - .000001

func complete() -> bool:
	if _id == ESCORT:
		return _arrived() and _failure.is_empty()
	return _id == RAVINE and progress() == goal()
