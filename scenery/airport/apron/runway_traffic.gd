extends RefCounted
## Stagger identical circuits on the player's parallel runway. All poses
## depend only on timetable seconds, including the turns off and onto it.

const Stands := preload("res://scenery/airport/apron/stands.gd")
const FLIGHTS := 12
const INTERVAL := 60.0
const TOUCHDOWN := 320.0
const ROLLOUT := 33.0
const DEPART := 210.0
const RADIUS := 30.0

var _planes: Array[Node3D] = []
var _threshold: Vector3
var _forward: Vector3
var _taxi := Curve3D.new()
var _taxi_speed: float
var _approach_speed: float
var _line_up: float


func setup(field: Node3D, origin: Vector2, offset: Vector2, entry: Vector2, exit: Vector2) -> void:
	_planes = [field.liner, field.shuttle]
	while _planes.size() < FLIGHTS:
		_planes.append(Stands.AIRLINER.instantiate())
	for i in _planes.size():
		var jet := _planes[i]
		field.add_child(jet)
		var skin: MeshInstance3D = jet.get_child(0)
		skin.position.y = -3.57
		skin.material_override = field.apron.stands.finish
		skin.set_instance_shader_parameter("airline", Stands.PAINT[i % Stands.PAINT.size()])

	# Follow the exact connectors laid by the field, rounding each corner
	# inside the pavement. The first and last tangents match the runway.
	_threshold = field.world(origin, field.PAVEMENT + 3.57)
	_forward = field.world(entry.direction_to(exit), 0)
	var side: Vector3 = field.world(offset.normalized(), 0)
	_corner(field.world(exit, _threshold.y), _forward, side)
	_corner(field.world(exit + offset, _threshold.y), side, -_forward)
	_corner(field.world(entry + offset, _threshold.y), -_forward, -side)
	_corner(field.world(entry, _threshold.y), -side, _forward)
	_line_up = origin.distance_to(entry) + RADIUS
	_taxi_speed = _taxi.get_baked_length() / (DEPART - ROLLOUT)
	# Uniform braking ends at taxi speed exactly at the first turn.
	var braking := origin.distance_to(exit) - RADIUS - TOUCHDOWN
	_approach_speed = 2.0 * braking / ROLLOUT - _taxi_speed


func _corner(point: Vector3, incoming: Vector3, outgoing: Vector3) -> void:
	var handle := RADIUS * 0.5523
	_taxi.add_point(point - incoming * RADIUS, Vector3.ZERO, incoming * handle)
	_taxi.add_point(point + outgoing * RADIUS, -outgoing * handle)


func advance(schedule: float, day: bool, busy: bool) -> void:
	for i in _planes.size():
		var jet := _planes[i]
		jet.visible = day and (busy or i % 2 == 0)
		if not jet.visible:
			continue
		# Phase zero is touchdown. Recycle only on distant legs, over
		# 16 km from the field, with a departure in view on the hour.
		var phase := schedule + 230.0 + i * INTERVAL
		var time := fposmod(phase + 240.0, FLIGHTS * INTERVAL) - 240.0
		_fly(jet, time)


func _fly(jet: Node3D, time: float) -> void:
	var along := TOUCHDOWN
	var height := 0.0
	var pitch := 0.0
	if time < 0:
		along += time * _approach_speed
		# Ease the descent through the flare without stopping forward motion.
		var remaining := TOUCHDOWN - along
		height = 0.061 * remaining * remaining / (remaining + 80.0)
		pitch = lerpf(-0.045, 0.06, smoothstep(-5, 0, time))
	elif time < ROLLOUT:
		var speed := lerpf(_approach_speed, _taxi_speed, time / ROLLOUT)
		along += time * (_approach_speed + speed) * 0.5
		pitch = 0.06 * (1.0 - smoothstep(0, 3, time))
	elif time < DEPART:
		var distance := (time - ROLLOUT) * _taxi_speed
		jet.position = _taxi.sample_baked(distance)
		var heading := _taxi.sample_baked(distance + 1) - _taxi.sample_baked(distance - 1)
		jet.rotation = Vector3(0, atan2(-heading.x, -heading.z), 0)
		return
	else:
		var elapsed := time - DEPART
		var roll := minf(elapsed, 32.0)
		var speed := lerpf(_taxi_speed, 84.0, roll / 32.0)
		along = _line_up + roll * (_taxi_speed + speed) * 0.5 + (elapsed - roll) * speed
		pitch = 0.15 * smoothstep(26, 32, elapsed)
		height = maxf(elapsed - 28, 0) * 12.5 * smoothstep(28, 31, elapsed)
	jet.position = _threshold + _forward * along + Vector3.UP * height
	jet.rotation = Vector3(pitch, atan2(-_forward.x, -_forward.z), 0)
