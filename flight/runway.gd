extends RefCounted
## Forgiving, fictional runway game. Outside this area normal arcade flight applies.
const Field := preload("res://scenery/airport/field.gd")
const FLOOR := Field.PAVEMENT + 2.0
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
	var a: Vector2 = Field.STRIPS[0][0]
	var d := a.direction_to(Field.STRIPS[0][1])
	var along := -1750.0 if approach else 58.0
	plane.spawn(Field.world(a + d*along, 146.0 if approach else FLOOR), rad_to_deg(atan2(d.x,-d.y)))
	plane.speed = 108.0 if approach else 0.0
	plane.throttle = 0.16 if approach else 0.0
	rolling = not approach

func step(plane: RefCounted, dt: float, stick: Vector3, thrust: float) -> void:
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
		var a: Vector2 = Field.STRIPS[0][0]
		var d := a.direction_to(Field.STRIPS[0][1])
		var q := Vector2(p.x,p.z) - a
		var distance := 240.0 - q.dot(d)
		if stick != Vector3.ZERO or thrust > 0:
			assist = false
		elif thrust < 0 and absf(q.cross(d)) < 22 and distance > 0 and distance < 2600:
			assist = -Vector2(sin(plane.yaw),cos(plane.yaw)).dot(d) > 0.999
		if assist:
			plane.pitch = clampf(atan2(FLOOR - p.y - 0.06, maxf(1,distance)), -0.16, 0)
			plane.yaw = atan2(-d.x,-d.y)
	plane.step(dt,stick,thrust)
	if plane.position.y > FLOOR or plane.position.z < 19000 or Field.runway(plane.position) < 0:
		return
	hard_contact = absf(plane.roll) > 0.38 or plane.pitch < -0.21 or plane.speed > 174
	if not hard_contact:
		plane.position.y = FLOOR
		plane.roll = 0
		plane.pitch = 0
		plane.throttle = 0
		rolling = true
		landed = true
		assist = false
