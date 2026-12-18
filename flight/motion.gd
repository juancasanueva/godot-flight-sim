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
const PITCH_RATE := .78
const RESPONSE := .09
var _rate_axes := [false, false]
var _pressure := Vector2.ZERO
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
	_rate_axes.fill(false)
	_reference_bank = 0.0
	_pressure = Vector2.ZERO

func select_controls(keys: Vector3, pad: Vector3, rate_based: bool) -> void:
	# Resolve ownership before the stick inputs merge. Centering one analog
	# axis must not undo a keyboard hold on the other.
	for i in 2:
		if not rate_based or (keys[i] == 0 and pad[i] != 0):
			_rate_axes[i] = false
		elif keys[i] != 0:
			_rate_axes[i] = true
		if keys[i] * _pressure[i] <= 0:
			_pressure[i] = 0

	# Outside the stick's pitch envelope a loop must carry the wings
	# through vertical. Inside it, a released analog bank still recenters.
	if rate_based and keys.y != 0 and pad.x == 0 and absf(pitch) > PITCH_LIMIT:
		_rate_axes[0] = true

func _deflection(axis: int, input: float, dt: float) -> float:
	# Integrate the easing curve so a short tap gives the same fine adjustment
	# at different physics rates. Release stops rotation without overshoot.
	var before := _pressure[axis]
	_pressure[axis] = lerpf(before, input, 1.0 - exp(-dt / RESPONSE))
	return input * dt - (_pressure[axis] - before) * RESPONSE

func _steer(dt: float, stick: Vector3) -> void:
	var bank_delta := 0.0
	var pull := 0.0
	if _rate_axes[0]:
		bank_delta = -BANK_RATE * _deflection(0, stick.x, dt)
	else:
		roll = lerpf(roll, -stick.x * BANK_LIMIT, 1 - exp(-3.9 * dt))
	if _rate_axes[1]:
		pull = PITCH_RATE * _deflection(1, stick.y, dt)
	else:
		pitch = lerpf(pitch, stick.y * PITCH_LIMIT, 1 - exp(-1.6 * dt))

	if pull != 0:
		# One local rotation, even on diagonal input. Unlike heading corrections
		# divided by cos(pitch), this also works straight up and upside down.
		var rotation := Vector3(pull, 0, bank_delta)
		var previous := roll
		set_attitude(attitude() * Basis(rotation.normalized(), rotation.length()))
		_reference_bank = wrapf(_reference_bank + roll - previous - bank_delta, -PI, PI)
	else:
		if bank_delta != 0:
			roll = wrapf(roll + bank_delta, -PI, PI)
		_reference_bank = rotate_toward(_reference_bank, 0, dt * 1.5 * cos(pitch))

	# Keep the arcade turn on a held bank, but let an axial roll stay on course.
	var turn := sin(roll)
	if _rate_axes.has(true):
		turn *= cos(pitch) if bank_delta == 0 else 0.0
	yaw += (turn * clampf(84.0 / speed, 0.36, 0.76) - stick.z * 0.23) * dt

func step(dt: float, stick: Vector3, thrust: float) -> void:
	throttle = clampf(throttle + thrust * dt * 0.41, 0, 1)
	speed = move_toward(speed, 68 + throttle * 257, 46 * dt)
	_steer(dt, stick)
	position -= attitude().z * speed * dt
