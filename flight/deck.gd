extends RefCounted
## Arcade carrier operations. Only constrained motion and the glide assist own a tick.
const CENTER := Vector3(-7800, 0, 3500)
const DECK := 20.0
const FLOOR := DECK + 2.0
const WIRES := [125.0, 111.0, 97.0, 83.0]
const ENTERPRISE := "res://models/local/enterprise.glb"
var enterprise: bool
var angle := atan(0.13)
var shuttle := Vector3(6, FLOOR, -46)
var rail_angle := 0.0
var island := AABB(Vector3(19, 0, -15), Vector3(10, 62, 56))
const AIM := 116.0
const STROKE := 46.0
const HARDEST := 9.5 # Metres per second into the deck, in the realistic model.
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
var bolters := 0 # Touchdowns behind the last wire.
var _braking := 0.0

func _init(cvn65 := false) -> void:
	enterprise = cvn65
	if enterprise:
		# Measured from the painted foul lines and the starboard launch track.
		angle = atan(0.204)
		shuttle = Vector3(10.4, FLOOR, -72)
		rail_angle = atan(0.096)
		island = AABB(Vector3(16, 0, 27), Vector3(20, 72, 32))
		_outline = PackedVector2Array([
			Vector2(-12,-163), Vector2(12,-163), Vector2(20,-68), Vector2(34,-49),
			Vector2(35,91), Vector2(23,110), Vector2(21,160), Vector2(-20,163),
			Vector2(-25,117), Vector2(-37,117), Vector2(-38,30), Vector2(-42,-53),
			Vector2(-22,-59), Vector2(-20,-80)
		])

func lane(z: float) -> float:
	if enterprise:
		return 0.204 * z - 21.88
	return -3.0 + 0.13 * (z - 130.0)

func wire_width() -> float:
	return 11.0 if enterprise else 14.0

func nearby(p: Vector3) -> bool:
	var local := p - CENTER
	return local.y < 240 and local.z > -250 and local.z < 2600 and absf(local.x - lane(local.z)) < 300

## How far the tail hook of a jet at p is down: on the approach and in the wires, not on the catapult.
func hook(p: Vector3) -> float:
	return smoothstep(-36, -6, p.z - CENTER.z) if nearby(p) else 0.0

func on_deck(p: Vector3) -> bool:
	var local := p - CENTER
	return is_equal_approx(local.y, FLOOR) and Geometry2D.is_point_in_polygon(Vector2(local.x,local.z),_outline)

func reset() -> void:
	restrained = false
	launching = false
	arresting = false
	landed = false
	hard_contact = false
	assist = false
	wire = -1
	bolters = 0

func start(plane: RefCounted, approach: bool) -> void:
	reset()
	if approach:
		var z := AIM + 2000.0
		plane.spawn(CENTER + Vector3(lane(z), FLOOR + 122, z), -rad_to_deg(angle))
		plane.arrive(-.061)
	else:
		plane.spawn(CENTER + shuttle, -rad_to_deg(rail_angle))
		plane.park()
		restrained = true

func drive(plane: RefCounted, dt: float, stick: Vector3, thrust: float) -> bool:
	if plane.aero and (landed or restrained or launching or arresting):
		plane.aero.sense(plane)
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
		plane.speed += STROKE * dt
		plane.position -= plane.attitude().z * plane.speed * dt
		if plane.position.z <= CENTER.z - 151:
			plane.take_off(0, STROKE, 0.18)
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
			or cos(plane.yaw - angle) < 0.995:
		assist = false
	elif thrust < 0:
		assist = true
	if not assist:
		return false
	plane.auto_level()
	var target := Vector3(lane(AIM), FLOOR - 0.1, AIM)
	plane.yaw = atan2(p.x - target.x, p.z - target.z)
	plane.pitch = clampf(atan2(target.y - p.y, p.z - target.z), -0.16, 0)
	plane.guided = true
	plane.step(dt, stick, thrust)
	plane.guided = false
	return true

func contact(plane: RefCounted, previous: Vector3) -> void:
	if restrained or launching or arresting or landed or hard_contact:
		return
	var p: Vector3 = plane.position - CENTER
	if absf(p.z) > 165 or absf(p.x) > 46 or p.y > island.end.y:
		return
	if island.has_point(p):
		hard_contact = true
		return
	if p.y > FLOOR or plane.launched:
		return
	if not enterprise and p.x >= 30 and (absf(p.z + 55) <= 11.5 or absf(p.z - 85) <= 11.5):
		hard_contact = true
		return
	if not Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), _outline):
		return
	var guided := assist # The way down of the assist is steep for a fast jet, but always right.
	assist = false
	if previous.y < FLOOR or absf(p.x - lane(p.z)) > wire_width() or cos(plane.yaw - angle) < 0.96 \
			or absf(plane.roll) > 0.38 or plane.pitch < -0.21 or plane.speed > 125 \
			or (plane.aero and not guided and plane.climb < -HARDEST):
		hard_contact = true
		return
	plane.position.y = FLOOR
	plane.auto_level()
	plane.roll = 0
	plane.pitch = 0
	if plane.aero:
		plane.aero.rest()
	# Don't catch a cable the jet crossed in the air earlier in this step.
	var from := previous - CENTER
	if from.y > FLOOR:
		from = from.lerp(p, (from.y - FLOOR) / (from.y - p.y))
	for i in WIRES.size():
		if from.z >= WIRES[i] and p.z <= WIRES[i]:
			wire = i
			arresting = true
			plane.throttle = 0
			plane.yaw = angle
			# Scale cable force to stop in roughly 86 m at any permitted speed.
			_braking = plane.speed * plane.speed / (2 * 86)
			return
	if p.z < WIRES[-1]:
		# Bolter: no cables left. Give the jet enough lift to clear the bow.
		bolters += 1
		plane.pitch = 0.18
		plane.position.y += 0.2

func status() -> String:
	if landed or arresting:
		return "WIRE %d" % (wire + 1)
	if restrained:
		return "CATAPULT"
	if launching:
		return "LAUNCH"
	if assist:
		return "APPROACH"
	return ""
