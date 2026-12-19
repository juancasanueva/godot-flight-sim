extends RefCounted
## Forgiving, fictional runway game. Outside this area normal arcade flight applies.
const Field := preload("res://scenery/airport/field.gd")
const FLOOR := Field.PAVEMENT + 2.0
const THRESHOLD: Vector2 = Field.STRIPS[0][0]
var axis := THRESHOLD.direction_to(Field.STRIPS[0][1])
var rolling := false
var landed := false
var hard_contact := false
var assist := false

func reset() -> void:
	rolling = false
	landed = false
	hard_contact = false
	assist = false

func start(plane: RefCounted, approach: bool) -> void:
	reset()
	var along := -1750.0 if approach else 58.0
	plane.spawn(Field.world(THRESHOLD + axis*along, 146.0 if approach else FLOOR), rad_to_deg(atan2(axis.x,-axis.y)))
	plane.speed = 108.0 if approach else 0.0
	plane.throttle = 0.16 if approach else 0.0
	rolling = not approach

func crosswind(wind: Vector3) -> float:
	# Positive pushes the aircraft to the right of the inbound centerline.
	return axis.cross(Vector2(wind.x,wind.z))

func step(plane: RefCounted, dt: float, stick: Vector3, thrust: float, wind := Vector3.ZERO) -> void:
	if rolling:
		plane.throttle = clampf(plane.throttle + thrust*dt*0.65,0,1)
		plane.speed = move_toward(plane.speed,plane.throttle*145,dt*(26 if thrust < 0 else 19))
		plane.position -= plane.attitude().z * plane.speed * dt
		if Field.runway(plane.position) < 0:
			hard_contact = true
		elif plane.speed >= 76 and stick.y > 0.2:
			rolling = false
			landed = false
			plane.pitch = 0.17
			plane.position.y += 0.2
		return

	var p: Vector3 = plane.position
	if p.z > 19000 and p.y < 240:
		var q := Vector2(p.x,p.z) - THRESHOLD
		var distance := 240.0 - q.dot(axis)
		var offset := axis.cross(q)
		if stick != Vector3.ZERO or thrust > 0:
			assist = false
		elif not assist and thrust < 0 and absf(offset) < 22 and distance > 0 and distance < 2600:
			assist = -Vector2(sin(plane.yaw),cos(plane.yaw)).dot(axis) > 0.999
		if assist:
			plane.auto_level()
			# Cancel cross-track velocity, then bleed off the crab just before touchdown.
			var speed := maxf(1,plane.speed)
			var crab := asin(clampf((crosswind(wind) + offset*0.5)/speed, -0.35, 0.35))
			plane.yaw = atan2(-axis.x,-axis.y) + crab*smoothstep(0,12,distance)
			var ground_speed := speed*cos(crab) + axis.dot(Vector2(wind.x,wind.z))
			var descent := (FLOOR - p.y - 0.06) * ground_speed / maxf(1,distance)
			plane.pitch = clampf(atan2(descent - wind.y, speed), -0.16, 0.05)
	plane.step(dt,stick,thrust)
	plane.position += wind * dt
	if plane.position.y > FLOOR or plane.position.z < 19000 or Field.runway(plane.position) < 0:
		return
	hard_contact = absf(plane.roll) > 0.38 or plane.pitch < -0.21 or plane.speed > 174
	if not hard_contact:
		if assist:
			plane.yaw = atan2(-axis.x,-axis.y)
		plane.position.y = FLOOR
		plane.auto_level()
		plane.roll = 0
		plane.pitch = 0
		plane.throttle = 0
		rolling = true
		landed = true
		assist = false
