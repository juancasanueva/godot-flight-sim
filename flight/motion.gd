extends RefCounted

const Aero := preload("res://flight/aero.gd")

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
const FLIGHT_CEILING := 5800.0
const THRUST := 46.0
const CLIMB_OUT := 1.5 # Seconds from leaving the ground to full control and thrust.
var _rate_axes := [false, false]
var _bank_pressure := 0.0
var _pitch_hold := 0.0
var _rates := Vector2.ZERO
var _diagonal := Vector3.ZERO
var _path := Vector3.ZERO
var seat_acceleration := Vector3.ZERO
var rate_flight := false
var _airborne := 2.0 # CLIMB_OUTs since the ground: control returns over one, a launch ends in two.
var _push := THRUST
var _launch_nose := 0.0
# The wheels have just left and the nose comes up by itself.
var launched: bool:
	get: return _launch_nose > 0 and _airborne < 1
var climb: float:
	get: return speed * (sin(pitch) if _path == Vector3.ZERO else _path.y)
# The realistic flight model, or null for the arcade one below.
var aero: Aero
var guided := false # A landing assist flies: its path outranks the forces.
var keyed: Array[bool] = [false, false, false] # Axes that a key moves, not a stick.
# What the airspeed gauges show.
var indicated: float:
	get: return Aero.Air.indicated(speed, position.y) if aero else speed
# The airbrake stands out: at idle power.
var braking: bool:
	get: return (aero.brake > .5 if aero else throttle < .2) and speed > 90
var climbing_out: bool:
	get: return _launch_nose > 0 and _airborne < 2
var _lid := FLIGHT_CEILING
# Bank of the camera/formation horizon. It follows a loop through vertical
# but stays level when the aircraft rolls around its own nose.
var _reference_bank := 0.0

func spawn(start: Vector3, heading: float) -> void:
	auto_level()
	position = start
	yaw = -deg_to_rad(heading)
	roll = 0
	guided = false
	cruise()

## Steady level flight at an easy pace.
func cruise() -> void:
	pitch = 0
	speed = 160
	throttle = (speed - 68) / 257
	if aero:
		aero.gear = 0
		aero.settle(self)

## Changes the flight model, also in mid-air. An empty name is the arcade one.
func fly(model: String) -> void:
	if model.is_empty():
		if aero:
			# Coming down from above the arcade ceiling takes its time.
			_lid = maxf(FLIGHT_CEILING, position.y)
			auto_level()
		aero = null
	elif not aero or aero.jet != Aero.Envelope.of(model):
		var before := aero
		aero = Aero.new(model)
		aero.power = before.power if before else throttle

## On the approach, with the flaps and the wheels down, along this slope.
func arrive(slope: float) -> void:
	if aero:
		aero.gear = 1
		speed = aero.approach_speed() * 1.1
		aero.settle(self, slope)
	else:
		pitch = 0
		speed = 108.0
		throttle = 0.16

## Standing still with the engine at idle.
func park() -> void:
	speed = 0
	throttle = 0
	if aero:
		pitch = 0
		_path = Vector3.ZERO
		aero.reset()
		aero.gear = 1
		aero.power = 0
		aero.sense(self)

## Direction of flight, which is not where the nose points.
func path() -> Vector3:
	return -attitude().z if _path == Vector3.ZERO else _path

func set_path(direction: Vector3) -> void:
	_path = direction

func climb_slope() -> float:
	return _launch_nose * .6

## A small rotation in the axes of the jet. The horizon of the camera keeps its own bank
## through a loop, as in _steer.
func turn_by(rotation: Vector3, dt: float) -> void:
	var angle := rotation.length()
	if angle > .0000001:
		var previous := roll
		set_attitude((attitude() * Basis(rotation / angle, angle)).orthonormalized())
		_reference_bank = wrapf(_reference_bank + angle_difference(previous, roll) - rotation.z, -PI, PI)
	var steady := 1 - smoothstep(.04, .2, absf(rotation.x) / dt)
	_reference_bank = rotate_toward(_reference_bank, 0, dt * 1.5 * maxf(0, cos(pitch)) * steady)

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
	_airborne = 2.0

func select_controls(keys: Vector3, pad: Vector3, rate_based: bool, sensitivity := 1.0) -> Vector3:
	# A held key wins on its own axis. Use the same command for the rate
	# ramps and the flight step, including when the stick returns to centre.
	var stick := keys
	for i in 3:
		keyed[i] = keys[i] != 0
		if stick[i] == 0:
			stick[i] = clampf(pad[i] * sensitivity, -1, 1)
	for i in 2:
		if not rate_based:
			_rate_axes[i] = false
			_rates[i] = 0.0
		elif stick[i] != 0:
			_rate_axes[i] = true
	if stick.x * _bank_pressure <= 0:
		_bank_pressure = 0.0
	if stick.y * _pitch_hold <= 0:
		_pitch_hold = 0.0
	# Only a fixed keyboard chord has a single rotation axis. A changing
	# joystick direction must act on the aircraft's current local frame.
	var analog := stick.x != keys.x or stick.y != keys.y
	var braking: bool = stick.x == 0 and stick.y == 0 and _rate_axes[0] and _rate_axes[1]
	if analog or (not braking and (_bank_pressure == 0 or _pitch_hold == 0)):
		_diagonal = Vector3.ZERO

	# A pitch-only loop must carry the wings through vertical.
	if rate_based and stick.y != 0 and absf(pitch) > PITCH_LIMIT:
		_rate_axes[0] = true
	rate_flight = rate_based and (aero != null or _rate_axes.has(true) or (
		pad == Vector3.ZERO and is_zero_approx(roll) and is_zero_approx(pitch)))
	return stick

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
	# Track elapsed time, not deflection. Half stick should reach half
	# rate after the same ramp, independent of the physics tick rate.
	_pitch_hold = signf(input) * minf(before + dt, PITCH_RAMP)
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

# On its wheels the jet travels level, whatever the nose does.
func roll_out(dt: float) -> void:
	_path = -Basis(Vector3.UP, yaw).z
	position += _path * speed * dt

# Leave the ground with the nose still turning, so flight carries on from there.
# Push is the acceleration so far. A launch raises the nose without the pilot.
func take_off(rotation: float, push: float, nose := 0.0) -> void:
	_rates.y = rotation
	if rotation > 0:
		_pitch_hold = PITCH_RAMP
	_push = push
	_launch_nose = nose
	_airborne = 0.0
	if aero:
		aero.lift_off(self, rotation)

# How much the air carries the jet: 0 as the wheels leave, 1 in normal flight.
func lift_share() -> float:
	return smoothstep(0, 1, _airborne)

func _climb_out(dt: float, stick: Vector3, thrust: float) -> void:
	_airborne += dt / CLIMB_OUT
	var share := lift_share()
	var height := position.y
	var limit := speed + lerpf(_push, THRUST, share) * dt
	if stick.y > 0:
		stick.y *= lerpf(.25, 1, share)
	_advance(dt, stick, thrust)
	speed = minf(speed, limit)
	if stick.y > -.1:
		pitch = maxf(pitch, _launch_nose * share * (1 - smoothstep(1, 2, _airborne)))
	position.y = lerpf(height, position.y, share)

func limit_altitude() -> void:
	if aero: # Thin air is limit enough.
		return
	_lid = clampf(position.y, FLIGHT_CEILING, _lid)
	if position.y < _lid:
		return
	position.y = _lid
	# Stop only the climb. Keep bank, heading and any nose-down input,
	# even if the lagging flight path is still carrying us upward.
	if pitch > 0:
		pitch = 0
		_rates.y = 0
		_diagonal = Vector3.ZERO
	if _path.y > 0:
		_path = -attitude().z

func step(dt: float, stick: Vector3, thrust: float) -> void:
	if dt <= 0:
		return
	if aero:
		_airborne = minf(2, _airborne + dt / CLIMB_OUT)
		if guided:
			roll = lerpf(roll, 0, 1 - exp(-3.9 * dt))
			aero.glide(self, dt)
		else:
			aero.step(self, dt, stick, thrust)
	elif _airborne < 2:
		_climb_out(dt, stick, thrust)
	else:
		_advance(dt, stick, thrust)

func _advance(dt: float, stick: Vector3, thrust: float) -> void:
	var old_speed := speed
	throttle = clampf(throttle + thrust * dt * 0.41, 0, 1)
	speed = move_toward(speed, 68 + throttle * 257, THRUST * dt)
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
