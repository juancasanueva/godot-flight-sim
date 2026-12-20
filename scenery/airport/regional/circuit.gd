extends RefCounted
## Analytic runway legs and a rounded path through the 73% and 4% exits.
## Distances in a local metre frame keep the baked curve precise far from SFO.

var _path := Curve3D.new()
var _origin: Transform3D
var _speed: float
var _taxi: float
var _touchdown: float
var _braking: float
var _departure: float
var _entry: float
var _roll: float


func _init(strip: Array, large: bool) -> void:
	var a: Vector2 = strip[0]
	var axis := a.direction_to(strip[1])
	var length := a.distance_to(strip[1])
	_origin = Transform3D(Basis(Vector3.UP, atan2(-axis.x, -axis.y)), Vector3(a.x, 4.18, a.y))
	_speed = 72.0 if large else 35.0
	_taxi = 10.0 if large else 7.0
	var radius := 25.0 if large else 13.0
	var offset := Vector3.LEFT * float(strip[5])
	var side := offset.normalized()
	var exit := Vector3.FORWARD * length * 0.73
	var entry := Vector3.FORWARD * length * 0.04
	_corner(exit, Vector3.FORWARD, side, radius)
	_corner(exit + offset, side, Vector3.BACK, radius)
	_corner(entry + offset, Vector3.BACK, -side, radius)
	_corner(entry, -side, Vector3.FORWARD, radius)
	_touchdown = 0.12 * length
	_entry = -entry.z + radius
	_braking = 2.0 * (-exit.z - radius - _touchdown) / (_speed + _taxi)
	_departure = _braking + _path.get_baked_length() / _taxi
	_roll = 2.0 * length * 0.48 / (_speed + _taxi)


func _corner(point: Vector3, incoming: Vector3, outgoing: Vector3, radius: float) -> void:
	var handle := radius * 0.5523
	_path.add_point(point - incoming * radius, Vector3.ZERO, incoming * handle)
	_path.add_point(point + outgoing * radius, -outgoing * handle)


func pose(schedule: float) -> Transform3D:
	# Recycle only on the far legs. Touchdown is phase zero.
	var t := fposmod(schedule + 180.0, 600.0) - 180.0
	var along := _touchdown
	var height := 0.0
	var pitch := 0.0
	if t < 0:
		along += t * _speed
		var distance := -t * _speed
		height = 0.06 * distance * distance / (distance + 45.0)
		pitch = -0.045 * smoothstep(0, 5, -t)
	elif t < _braking:
		along += t * (_speed + lerpf(_speed, _taxi, t / _braking)) / 2
	elif t < _departure:
		var s := (t - _braking) * _taxi
		var p := _path.sample_baked(s)
		p.y -= 0.09 * smoothstep(10, 25, absf(p.x))
		var tangent := _path.sample_baked(s + 1) - _path.sample_baked(s - 1)
		return _origin * Transform3D(Basis.looking_at(tangent), p)
	else:
		var elapsed := t - _departure
		var roll := minf(elapsed, _roll)
		along = _entry + roll * (_taxi + lerpf(_taxi, _speed, roll / _roll)) / 2
		along += (elapsed - roll) * _speed
		pitch = 0.14 * smoothstep(_roll - 1, _roll + 2, elapsed)
		height = (elapsed - roll) * _speed * pitch
	return _origin * Transform3D(Basis(Vector3.RIGHT, pitch), Vector3(0, height, -along))
