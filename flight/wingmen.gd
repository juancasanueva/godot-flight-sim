extends Node3D
## Two independent escorts. Positions are in the same world frame as the leader.

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Trim := preload("res://flight/airframe/trim.gd")
const PATTERNS := ["Delta", "Line abreast", "Open wedge"]
const STATIONS := [Vector2(19,14), Vector2(22,0), Vector2(33,25)] # outboard, aft (m)

var jets: Array[Node3D] = []
var pattern := 0
var _trims: Array[Trim] = []
var _closure: Array[Vector3] = []
var _leader: Vector3
var _yaw := 0.0
var _elapsed := 0.0
var _paint := -1
var _stores := -1


func join(game: Node) -> void:
	dismiss()
	_leader = game.plane.position
	_yaw = game.plane.yaw
	for i in 2:
		var side := 2 * i - 1
		var jet := Aircraft.create(game.effects.trim.airframe)
		add_child(jet)
		jets.append(jet)
		_closure.append(Vector3.ZERO)
		_fit(jet, game, i)
		jet.basis = game.jet.basis
		var stagger := Vector3(side * (26 + 2*i), -1 + 2*i, 23 + 3*i)
		jet.position = _clear(game, _leader + game.plane.attitude(.35) * stagger)
	_animate(game, 0)


func dismiss() -> void:
	for jet in jets:
		jet.free()
	jets.clear()
	_trims.clear()
	_closure.clear()
	pattern = 0
	_elapsed = 0
	_paint = -1
	_stores = -1


func _fit(jet: Node3D, game: Node, index: int) -> void:
	# Trim expects the airframe two levels up. Leave sound, wake simulation,
	# refraction and dynamic lighting on the player's aircraft only.
	var exterior := Node3D.new()
	exterior.name = "Exterior"
	jet.add_child(exterior)
	var trim := Trim.new()
	trim.name = "Trim"
	exterior.add_child(trim)
	trim.environment(game.weather, game.bay)
	trim.clock = .37 + .46 * index
	_trims.append(trim)
	var source: MeshInstance3D = game.effects.plume
	for i in (2 if trim.twin else 1):
		var plume := MeshInstance3D.new()
		plume.mesh = source.mesh
		plume.position = source.position
		if i == 1:
			plume.position.x *= -1
		plume.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		exterior.add_child(plume)


func _animate(game: Node, dt: float) -> void:
	var plane = game.plane
	for trim in _trims:
		if _paint != game.effects.livery:
			for paint in trim.paints:
				paint.set_shader_parameter("scheme", game.effects.livery)
		trim.animate(plane, dt)
		trim.pose(plane.pitch, plane.roll, plane.speed, plane.throttle)
		trim.update(dt, false, 0, game.weather.night_amount > .5)
	_paint = game.effects.livery
	if game.hangar and _stores != game.hangar.loadout.selected:
		for jet in jets:
			game.hangar.loadout.apply(jet)
		_stores = game.hangar.loadout.selected


func _clear(game: Node, point: Vector3) -> Vector3:
	point.y = maxf(point.y, game.bay.height_at(point.x, point.z) + 12.0)
	return point


func advance(game: Node, dt: float) -> void:
	if jets.is_empty() or dt <= 0:
		return
	var plane = game.plane
	_elapsed += dt
	# Feed forward the leader's travel (including wind) and most of the
	# turn. Each pilot still has to fly out the remaining station error.
	var travel: Vector3 = (plane.position - _leader).limit_length((plane.speed + 20) * dt)
	var turn := .78 * clampf(angle_difference(_yaw, plane.yaw), -dt, dt)
	var level: Basis = plane.attitude(0)
	var formation: Basis = plane.attitude(.35)
	var station: Vector2 = STATIONS[pattern]
	for i in jets.size():
		var side := 2 * i - 1
		var jet := jets[i]
		var height := .6 * sin(_elapsed * (1.1 + .2*i) + 3*i) + side * .6
		var target: Vector3 = plane.position + formation * Vector3(side * station.x, height, station.y)
		var offset := (jet.position - _leader).rotated(Vector3.UP, turn)
		var predicted := _leader + travel + offset
		var correction := ((target - predicted) * 2.4).limit_length(24)
		_closure[i] = _closure[i].lerp(correction, 1 - exp(-6 * dt))
		var next := predicted + _closure[i] * dt
		# In a roll the wings can be almost vertical. Protect the lane with
		# horizontal separation, allowing extra span when flying abreast.
		var delta: Vector3 = next - plane.position
		var gap := maxf(15, 2 * _trims[i].rest_tip.x + 1 - .5 * absf(delta.dot(level.z)))
		next += level.x * side * maxf(0, gap - side * delta.dot(level.x))
		jet.position = _clear(game, next)
		var steering := level.inverse() * _closure[i]
		var heading := Basis.from_euler(Vector3(plane.pitch + atan2(steering.y, plane.speed),
			plane.yaw - atan2(steering.x, plane.speed), plane.roll))
		jet.basis = jet.basis.slerp(heading, 1 - exp(-8 * dt))
	_leader = plane.position
	_yaw = plane.yaw
	_animate(game, dt)
