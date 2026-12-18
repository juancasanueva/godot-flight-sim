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

func spawn(start: Vector3, heading: float) -> void:
	auto_level()
	position = start
	yaw = -deg_to_rad(heading)
	roll = 0
	pitch = 0
	speed = 160
	throttle = (speed - 68) / 257

func attitude(bank_factor := 1.0) -> Basis:
	return Basis.from_euler(Vector3(pitch, yaw, roll * bank_factor))

func auto_level() -> void:
	_rate_axes.fill(false)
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

func _deflection(axis: int, input: float, dt: float) -> float:
	# Integrate the easing curve so a short tap gives the same fine adjustment
	# at different physics rates. Release stops rotation without overshoot.
	var before := _pressure[axis]
	_pressure[axis] = lerpf(before, input, 1.0 - exp(-dt / RESPONSE))
	return input * dt - (_pressure[axis] - before) * RESPONSE

func _pitch_about_wings(angle: float, previous_roll: float) -> void:
	# Average the aircraft's up direction over the roll swept this tick.
	# This keeps simultaneous pitch and roll reversible at different tick rates.
	var half_sweep := (roll - previous_roll) * .5
	var bank := previous_roll + half_sweep
	if not is_zero_approx(half_sweep):
		angle *= sin(half_sweep) / half_sweep
	var next_pitch := clampf(pitch + angle * cos(bank), -PITCH_LIMIT, PITCH_LIMIT)
	# A heading change moves the nose less when already pitched up or down.
	yaw += angle * sin(bank) / cos((pitch + next_pitch) * .5)
	pitch = next_pitch

func step(dt: float, stick: Vector3, thrust: float) -> void:
	throttle = clampf(throttle + thrust * dt * 0.41, 0, 1)
	speed = move_toward(speed, 68 + throttle * 257, 46 * dt)
	var previous_roll := roll
	if _rate_axes[0]:
		roll = clampf(roll - BANK_RATE * _deflection(0, stick.x, dt), -BANK_LIMIT, BANK_LIMIT)
	else:
		roll = lerpf(roll, -stick.x * BANK_LIMIT, 1 - exp(-3.9 * dt))
	if _rate_axes[1]:
		_pitch_about_wings(PITCH_RATE * _deflection(1, stick.y, dt), previous_roll)
	else:
		pitch = lerpf(pitch, stick.y * PITCH_LIMIT, 1 - exp(-1.6 * dt))
	# Coordinated arcade turn: a held bank keeps changing heading.
	yaw += (sin(roll) * clampf(84.0 / speed, 0.36, 0.76) - stick.z * 0.23) * dt
	position -= attitude().z * speed * dt
