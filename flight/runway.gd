extends RefCounted
## Forgiving, fictional runway game. Outside this area normal arcade flight applies.
const Field := preload("res://scenery/airport/field.gd")
const Sites := preload("res://scenery/airport/sites.gd")
const FLOOR := Field.PAVEMENT + 2.0
const THRESHOLD: Vector2 = Field.STRIPS[0][0]
var threshold := THRESHOLD
var axis := THRESHOLD.direction_to(Field.STRIPS[0][1])
var code := "SFO"
var arrival := false
var rolling := false
var landed := false
var hard_contact := false
var assist := false
var _fields: Array = Sites.FIELDS
var _include_sfo := true

func use_airports(fields: Array) -> void:
	_fields = fields
	_include_sfo = false
	reset()

func reset() -> void:
	if _include_sfo:
		threshold = THRESHOLD
		axis = threshold.direction_to(Field.STRIPS[0][1])
		code = "SFO"
	else:
		_select(_fields[0], 0)
	arrival = false
	rolling = false
	landed = false
	hard_contact = false
	assist = false

func strip_index(p: Vector3) -> int:
	return Field.strip_index(p) if _include_sfo else Field.regional_strip(p, _fields)

func _airport_code(index: int) -> String:
	if _include_sfo:
		index -= Field.STRIPS.size()
	if index < 0:
		return "SFO"
	for site in _fields:
		if index < site.strips.size():
			return site.code
		index -= site.strips.size()
	return ""

func near_field(p: Vector3) -> bool:
	if _include_sfo and p.z > 19000:
		return true
	var point := Vector2(p.x, p.z)
	for site in _fields:
		if point.distance_squared_to(site.ramp) < 5000.0 * 5000.0:
			return true
	return false

static func departure_end(site: Dictionary) -> int:
	# Face back into the map at the southern edge.
	return int(site.strips[0][0].y > 30000)

func _select(site: Dictionary, end: int) -> void:
	code = site.code
	var strip: Array = site.strips[0]
	threshold = strip[end]
	axis = threshold.direction_to(strip[1 - end])

func start(plane: RefCounted, approach: bool, site_index := -1) -> void:
	reset()
	arrival = approach
	if site_index >= 0:
		var site: Dictionary = _fields[site_index]
		_select(site, 0 if approach else departure_end(site))
	var along := -1750.0 if approach else 58.0
	plane.spawn(Field.world(threshold + axis*along, 146.0 if approach else FLOOR), rad_to_deg(atan2(axis.x,-axis.y)))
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
		if strip_index(plane.position) < 0:
			hard_contact = true
		elif plane.speed >= 76 and stick.y > 0.2:
			rolling = false
			landed = false
			plane.pitch = 0.17
			plane.position.y += 0.2
		return

	var p: Vector3 = plane.position
	if p.y < 240 and near_field(p):
		var q := Vector2(p.x,p.z) - threshold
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
	if plane.position.y > FLOOR:
		return
	var index := strip_index(plane.position)
	if index < 0:
		return
	hard_contact = absf(plane.roll) > 0.38 or plane.pitch < -0.21 or plane.speed > 174
	if not hard_contact:
		code = _airport_code(index)
		if assist:
			plane.yaw = atan2(-axis.x,-axis.y)
		plane.position.y = FLOOR
		plane.auto_level()
		plane.roll = 0
		plane.pitch = 0
		plane.throttle = 0
		rolling = true
		landed = true
		arrival = false
		assist = false
