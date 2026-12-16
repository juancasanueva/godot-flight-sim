extends RefCounted

var position: Vector3
var speed: float
var yaw: float
var pitch: float
var roll: float
var throttle: float

func spawn(start: Vector3, heading: float) -> void:
	position = start
	yaw = -deg_to_rad(heading)
	roll = 0
	pitch = 0
	speed = 160
	throttle = (speed - 68) / 257

func attitude(bank_factor := 1.0) -> Basis:
	return Basis.from_euler(Vector3(pitch, yaw, roll * bank_factor))

func step(dt: float, stick: Vector3, thrust: float) -> void:
	throttle = clampf(throttle + thrust * dt * 0.41, 0, 1)
	speed = move_toward(speed, 68 + throttle * 257, 46 * dt)
	roll = lerpf(roll, -stick.x * 1.36, 1 - exp(-3.9 * dt))
	pitch = lerpf(pitch, stick.y * 0.77, 1 - exp(-1.6 * dt))
	# Coordinated arcade turn: bank steers while the horizon self-levels.
	yaw += (sin(roll) * clampf(84.0 / speed, 0.36, 0.76) - stick.z * 0.23) * dt
	position -= attitude().z * speed * dt
