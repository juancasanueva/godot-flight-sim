extends RefCounted

var position: Vector3
var speed: float
var yaw: float
var pitch: float
var roll: float
var throttle: float

const BANK_LIMIT := 1.36
const PITCH_LIMIT := .77
const BANK_RATE := 1.65
const PITCH_RATE := .52
const BANK_RESPONSE := .09
const PITCH_RAMP := .222
const RATE_RESPONSE := .03
const MAX_PULL_ACCEL := 84.0
const PATH_RESPONSE := .15
var _rate_axes := [false, false]
var _bank_pressure := 0.0
var _pitch_hold := 0.0
var _rates := Vector2.ZERO
var _diagonal := Vector3.ZERO
var _path := Vector3.ZERO
var seat_acceleration := Vector3.ZERO
var rate_flight := false
var climb: float:
	get: return speed * (sin(pitch) if _path == Vector3.ZERO else _path.y)
# Bank of the camera/formation horizon. It follows a loop through vertical
# but stays level when the aircraft rolls around its own nose.
var _reference_bank := 0.0

func spawn(start: Vector3, heading: float) -> void:
	auto_level()
	position = start
	yaw = -deg_to_rad(heading)
	roll = 0
	pitch = 0
	speed = 160
	throttle = (speed - 68) / 257

func attitude(bank_factor := 1.0) -> Basis:
	var bank := roll if bank_factor == 1.0 else _reference_bank + view_bank() * bank_factor
	return Basis.from_euler(Vector3(pitch, yaw, bank))

func view_bank() -> float:
	# Fade partial-bank views back to their reference before the +/- PI seam.
	var bank := angle_difference(_reference_bank, roll)
	return bank * (1.0 - smoothstep(BANK_LIMIT, PI, absf(bank)))

func set_attitude(frame: Basis) -> void:
	# Keep canonical angles for instruments, landing checks and replay. atan2
	# retains the small horizontal component of a nearly vertical nose.
	var horizontal := Vector2(frame.z.x, frame.z.z).length()
	pitch = atan2(-frame.z.y, horizontal)
	if horizontal > 0.000001:
		yaw = atan2(frame.z.x, frame.z.z)
		roll = atan2(frame.x.y, frame.y.y)
	else:
		# Heading is undefined at the pole. Keep it and recover the twist.
		var right := Basis(Vector3.UP, yaw).x
		roll = atan2(-frame.y.dot(right), frame.x.dot(right))

func auto_level() -> void:
	rate_flight = false
	_rate_axes.fill(false)
	_reference_bank = 0.0
	_bank_pressure = 0.0
	_pitch_hold = 0.0
	_rates = Vector2.ZERO
	_diagonal = Vector3.ZERO
	_path = Vector3.ZERO
	seat_acceleration = Vector3.ZERO

func select_controls(keys: Vector3, pad: Vector3, rate_based: bool) -> void:
	# Resolve ownership before the stick inputs merge. Centering one analog
	# axis must not undo a keyboard hold on the other.
	for i in 2:
		if not rate_based or (keys[i] == 0 and pad[i] != 0):
			_rate_axes[i] = false
			_rates[i] = 0.0
		elif keys[i] != 0:
			_rate_axes[i] = true
	if keys.x * _bank_pressure <= 0:
		_bank_pressure = 0.0
	if keys.y * _pitch_hold <= 0:
		_pitch_hold = 0.0
	# Finish a diagonal through its braking tail, unless a new input takes over.
	var braking: bool = keys.x == 0 and keys.y == 0 and _rate_axes[0] and _rate_axes[1]
	if not braking and (_bank_pressure == 0 or _pitch_hold == 0):
		_diagonal = Vector3.ZERO

	# Outside the stick's pitch envelope a loop must carry the wings
	# through vertical. Inside it, a released analog bank still recenters.
	if rate_based and keys.y != 0 and pad.x == 0 and absf(pitch) > PITCH_LIMIT:
		_rate_axes[0] = true
	# Include straight-line throttle changes, but let a released gamepad
	# finish centering with its original handling.
	rate_flight = rate_based and (_rate_axes.has(true) or (
		pad == Vector3.ZERO and is_zero_approx(roll) and is_zero_approx(pitch)))

func _bank_deflection(input: float, dt: float) -> float:
	# Integrate the easing curve so a short tap gives the same fine adjustment
	# at different physics rates.
	var before := _bank_pressure
	_bank_pressure = lerpf(before, input, 1.0 - exp(-dt / BANK_RESPONSE))
	return input * dt - (_bank_pressure - before) * BANK_RESPONSE

func _pitch_travel(seconds: float) -> float:
	# Integral of smoothstep: feather a tap, then reach full loop rate.
	if seconds >= PITCH_RAMP:
		return seconds - PITCH_RAMP * .5
	var t := seconds / PITCH_RAMP
	return seconds * t * t * (1.0 - .5 * t)

func _pitch_deflection(input: float, dt: float) -> float:
	var before := absf(_pitch_hold)
	_pitch_hold = input * minf(before + dt, PITCH_RAMP)
	return input * (_pitch_travel(before + dt) - _pitch_travel(before))

func _ease_rate(axis: int, travel: float, dt: float) -> float:
	# Integrate the lag, not just its end value. The small amount of travel
	# withheld on press is returned on release, keeping fine taps precise.
	var before := _rates[axis]
	var after := lerpf(before, travel / dt, 1.0 - exp(-dt / RATE_RESPONSE))
	if travel == 0 and absf(after) < .001:
		after = 0
	_rates[axis] = after
	return travel - (after - before) * RATE_RESPONSE

func _rotation(delta: Vector3) -> Basis:
	if delta.z == 0:
		return Basis(Vector3.RIGHT, delta.x)
	# The two rates ease differently. Treat a held diagonal as one
	# rotation so the opposite chord undoes it, even at a different tick rate.
	var previous := _diagonal
	_diagonal += delta
	var current := Basis(_diagonal.normalized(), _diagonal.length())
	if previous == Vector3.ZERO:
		return current
	return Basis(previous.normalized(), -previous.length()) * current

func _steer(dt: float, stick: Vector3) -> void:
	var bank_delta := 0.0
	var pull := 0.0
	if _rate_axes[0]:
		bank_delta = _ease_rate(0, -BANK_RATE * _bank_deflection(stick.x, dt), dt)
	else:
		roll = lerpf(roll, -stick.x * BANK_LIMIT, 1 - exp(-3.9 * dt))
	if _rate_axes[1]:
		var limit := minf(PITCH_RATE, MAX_PULL_ACCEL / maxf(speed, 1.0))
		pull = _ease_rate(1, limit * _pitch_deflection(stick.y, dt), dt)
	else:
		pitch = lerpf(pitch, stick.y * PITCH_LIMIT, 1 - exp(-1.6 * dt))

	if pull != 0:
		# One local rotation, even on diagonal input. Unlike heading corrections
		# divided by cos(pitch), this also works straight up and upside down.
		var rotation := Vector3(pull, 0, bank_delta)
		var previous := roll
		set_attitude(attitude() * _rotation(rotation))
		_reference_bank = wrapf(_reference_bank + roll - previous - bank_delta, -PI, PI)
	else:
		if bank_delta != 0:
			roll = wrapf(roll + bank_delta, -PI, PI)
		_reference_bank = rotate_toward(_reference_bank, 0, dt * 1.5 * cos(pitch))

	var turn := sin(roll) * clampf(84.0 / speed, 0.36, 0.76)
	if rate_flight:
		# Approximate a coordinated turn. Bound the lift near knife-edge
		# and blend out the assist during a fast axial roll.
		var lift := sin(roll) / maxf(.45, absf(cos(roll)))
		var rolling := smoothstep(.2, BANK_RATE, absf(_rates.x))
		turn = 9.81 * lift * cos(pitch) * (1.0 - .8 * rolling) / maxf(speed, 1.0)
	yaw += (turn - stick.z * 0.23) * dt

func step(dt: float, stick: Vector3, thrust: float) -> void:
	if dt <= 0:
		return
	var old_speed := speed
	throttle = clampf(throttle + thrust * dt * 0.41, 0, 1)
	speed = move_toward(speed, 68 + throttle * 257, 46 * dt)
	if rate_flight and _path == Vector3.ZERO:
		_path = -attitude().z
	_steer(dt, stick)
	var frame := attitude()
	if not rate_flight:
		_path = Vector3.ZERO
		seat_acceleration = Vector3.ZERO
		position -= frame.z * speed * dt
		return
	# Keep momentum in world space through banks and loops. Wind is added
	# separately by the runway, never fed back into airspeed.
	var previous := _path * old_speed
	_path = _path.lerp(-frame.z, 1.0 - exp(-dt / PATH_RESPONSE)).normalized()
	var velocity := _path * speed
	seat_acceleration = frame.transposed() * ((velocity - previous) / dt)
	position += velocity * dt
