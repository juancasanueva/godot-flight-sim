extends RefCounted
## Arcade carrier operations. Only constrained motion and the glide assist own a tick.
const CENTER := Vector3(-7800, 0, 3500)
const DECK := 20.0
const FLOOR := DECK + 2.0
const WIRES := [125.0, 111.0, 97.0, 83.0]
const ANGLE := atan(0.13)
const AIM := 116.0
var _outline := PackedVector2Array([
	Vector2(-17, -165), Vector2(18, -165), Vector2(30, -130), Vector2(30, 138),
	Vector2(21, 165), Vector2(-22, 165), Vector2(-31, 115), Vector2(-31, 30),
	Vector2(-43, -32), Vector2(-43, -88), Vector2(-28, -106), Vector2(-26, -137)
])

var restrained := false
var launching := false
var arresting := false
var landed := false
var hard_contact := false
var assist := false
var wire := -1
var _braking := 0.0

static func lane(z: float) -> float:
	return -3.0 + 0.13 * (z - 130.0)

func nearby(p: Vector3) -> bool:
	var local := p - CENTER
	return local.y < 240 and Vector2(local.x, local.z).length() < 2600

func reset() -> void:
	restrained = false
	launching = false
	arresting = false
	landed = false
	hard_contact = false
	assist = false
	wire = -1

func start(plane: RefCounted, approach: bool) -> void:
	reset()
	if approach:
		var z := AIM + 2000.0
		plane.spawn(CENTER + Vector3(lane(z), FLOOR + 122, z), -rad_to_deg(ANGLE))
		plane.speed = 108.0
		plane.throttle = 0.16
	else:
		plane.spawn(CENTER + Vector3(6, FLOOR, -46), 0)
		plane.speed = 0
		plane.throttle = 0
		restrained = true

func drive(plane: RefCounted, dt: float, stick: Vector3, thrust: float) -> bool:
	if landed:
		if thrust > 0:
			start(plane, false)
		return true
	if restrained:
		plane.throttle = clampf(plane.throttle + thrust * dt * 0.85, 0, 1)
		if plane.throttle >= 0.99 and thrust > 0:
			restrained = false
			launching = true
		return true
	if launching:
		plane.speed += 46 * dt
		plane.position.z -= plane.speed * dt
		if plane.position.z <= CENTER.z - 151:
			plane.position.z = CENTER.z - 151
			plane.position.y += 0.2
			plane.pitch = 0.18
			launching = false
		return true
	if arresting:
		plane.speed = move_toward(plane.speed, 0, _braking * dt)
		plane.position -= plane.attitude().z * plane.speed * dt
		if plane.speed == 0:
			arresting = false
			landed = true
		return true

	var p: Vector3 = plane.position - CENTER
	if stick != Vector3.ZERO or thrust > 0 or p.y > 240 or p.y <= FLOOR \
			or p.z <= AIM or p.z > 2600 or absf(p.x - lane(p.z)) > 20 \
			or cos(plane.yaw - ANGLE) < 0.995:
		assist = false
	elif thrust < 0:
		assist = true
	if not assist:
		return false
	var target := Vector3(lane(AIM), FLOOR - 0.1, AIM)
	plane.yaw = atan2(p.x - target.x, p.z - target.z)
	plane.pitch = clampf(atan2(target.y - p.y, p.z - target.z), -0.16, 0)
	plane.step(dt, stick, thrust)
	return true

func contact(plane: RefCounted, previous: Vector3) -> void:
	if restrained or launching or arresting or landed or hard_contact:
		return
	var p: Vector3 = plane.position - CENTER
	if absf(p.z) > 165 or absf(p.x) > 46 or p.y > 62:
		return
	if p.x >= 19 and p.x <= 29 and p.z >= -15 and p.z <= 41:
		hard_contact = true
		return
	if p.y > FLOOR:
		return
	if p.x >= 30 and (absf(p.z + 55) <= 11.5 or absf(p.z - 85) <= 11.5):
		hard_contact = true
		return
	if not Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), _outline):
		return
	assist = false
	if previous.y < FLOOR or absf(p.x - lane(p.z)) > 14 or cos(plane.yaw - ANGLE) < 0.96 \
			or absf(plane.roll) > 0.38 or plane.pitch < -0.21 or plane.speed > 125:
		hard_contact = true
		return
	plane.position.y = FLOOR
	plane.roll = 0
	plane.pitch = 0
	# Don't catch a cable the jet crossed in the air earlier in this step.
	var from := previous - CENTER
	if from.y > FLOOR:
		from = from.lerp(p, (from.y - FLOOR) / (from.y - p.y))
	for i in WIRES.size():
		if from.z >= WIRES[i] and p.z <= WIRES[i]:
			wire = i
			arresting = true
			plane.throttle = 0
			plane.yaw = ANGLE
			# Scale cable force to stop in roughly 86 m at any permitted speed.
			_braking = plane.speed * plane.speed / (2 * 86)
			return
	if p.z < WIRES[-1]:
		# Bolter: no cables left. Give the jet enough lift to clear the bow.
		plane.pitch = 0.18
		plane.position.y += 0.2
