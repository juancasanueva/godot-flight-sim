extends RefCounted
## Forgiving, fictional runway game. Outside this area normal arcade flight applies.
const Field := preload("res://scenery/airport/field.gd")
const Sites := preload("res://scenery/airport/sites.gd")
const FLOOR := Field.PAVEMENT + 2.0
const LIFT_SPEED := 76.0 # With the nose at ROTATION. A lower nose needs more speed.
const ROTATION := 0.17
const ROTATION_RATE := 0.13
const THRUST := 19.0
const HARDEST := 7.5 # Metres per second into the ground, in the realistic model.
const BRAKES := 14.0 # Metres per second squared, on a runway that leaves no more room.
const SPARE := 40.0 # Metres of it that the brakes try to leave.
const CLIMB_AWAY := .12 # Radians by which the nose of a realistic jet comes up by itself.
const CLEAR := 10.0 # Metres. Below this a touch is still part of the take-off.
const THRESHOLD: Vector2 = Field.STRIPS[0][0]
var threshold := THRESHOLD
var axis := THRESHOLD.direction_to(Field.STRIPS[0][1])
var code := "SFO"
var arrival := false
var rolling := false
var landed := false
var hard_contact := false
var assist := false
var main_wheels := 1.5 # Distance behind the point the jet turns about.
var _turning := 0.0
var _leaving := false # From the lift-off until the jet is clear of the ground.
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
	_turning = 0.0
	_leaving = false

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
	if approach:
		plane.arrive(-.07)
	else:
		plane.park()
	rolling = not approach

func crosswind(wind: Vector3) -> float:
	# Positive pushes the aircraft to the right of the inbound centerline.
	return axis.cross(Vector2(wind.x,wind.z))

# The elevator lifts the nose about the main wheels as the air speeds up. True
# once the wings carry the jet.
func _rotate(plane: RefCounted, dt: float, pull: float) -> bool:
	var nose := ROTATION
	var from := 40.0
	var speed := LIFT_SPEED
	if plane.aero:
		var need: Vector2 = plane.aero.rotation()
		nose = need.x
		speed = need.y
		from = speed * .6
	var aim := nose * clampf(pull * 1.6, 0, 1) * smoothstep(from, speed, plane.speed)
	var rate := clampf((aim - plane.pitch) * 4.0, -ROTATION_RATE, ROTATION_RATE)
	_turning = lerpf(_turning, rate, 1.0 - exp(-dt * 6.0))
	plane.pitch += _turning * dt
	if plane.pitch <= 0:
		plane.pitch = 0
		_turning = 0.0
	if plane.aero:
		return pull > .05 and plane.aero.carried(plane)
	return pull > 0.05 and plane.speed >= LIFT_SPEED * sqrt((ROTATION + .08) / (plane.pitch + .08))

# Metres from the jet to the end of the runway it rolls towards.
func _room(plane: RefCounted) -> float:
	var index := strip_index(plane.position)
	if index < 0:
		return 0.0
	var strips: Array = Field.STRIPS.duplicate() if _include_sfo else []
	for site in _fields:
		strips.append_array(site.strips)
	var way := -Vector2(sin(plane.yaw), cos(plane.yaw))
	var here := Vector2(plane.position.x, plane.position.z)
	return maxf(way.dot(strips[index][0] - here), way.dot(strips[index][1] - here))

func step(plane: RefCounted, dt: float, stick: Vector3, thrust: float, wind := Vector3.ZERO) -> void:
	if rolling:
		if plane.aero:
			var needed: float = plane.speed * plane.speed / (2 * maxf(_room(plane) - SPARE, 10)) if thrust < 0 else 0.0
			plane.speed = plane.aero.roll(plane, dt, thrust, minf(needed, BRAKES))
			if _leaving and plane.throttle == 0: # A hop that ends with the engine at idle is a landing.
				_leaving = false
				landed = true
		else:
			plane.throttle = clampf(plane.throttle + thrust*dt*0.65,0,1)
			plane.speed = move_toward(plane.speed,plane.throttle*145,dt*(26.0 if thrust < 0 else THRUST))
		plane.roll_out(dt)
		var lifted := _rotate(plane, dt, stick.y)
		plane.position.y = FLOOR + main_wheels * sin(plane.pitch)
		if strip_index(plane.position) < 0:
			hard_contact = true
		elif lifted:
			rolling = false
			landed = false
			_leaving = true
			# With real forces a pilot who lets go at once would skim the runway.
			plane.take_off(_turning, THRUST, CLIMB_AWAY if plane.aero else 0.0)
			_turning = 0.0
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
			var above := p.y - FLOOR
			plane.yaw = atan2(-axis.x,-axis.y) + crab*(smoothstep(.5,4,above) if plane.aero else smoothstep(0,12,distance))
			var ground_speed := speed*cos(crab) + axis.dot(Vector2(wind.x,wind.z))
			var descent := (FLOOR - p.y - 0.06) * ground_speed / maxf(1,distance)
			if plane.aero: # A flare, however steep the way down: the wheels have their limit.
				descent = maxf(descent, -2.5 - .3 * maxf(above, 0))
			plane.pitch = clampf(atan2(descent - wind.y, speed), -0.16, 0.05)
	plane.guided = assist
	plane.step(dt,stick,thrust)
	plane.guided = false
	plane.position += wind * plane.lift_share() * dt
	var height := FLOOR
	if plane.aero: # The main wheels hang behind and below a raised nose.
		height += main_wheels * sin(maxf(plane.pitch, 0))
	if plane.position.y > height:
		_leaving = _leaving and plane.position.y < FLOOR + CLEAR
		return
	var index := strip_index(plane.position)
	if index < 0:
		return
	# A raised nose hangs the wheels lower, so they may brush the ground on the way up.
	var brushing: bool = plane.aero != null and not assist and (plane.climb >= 0 or (_leaving and plane.aero.carried(plane)))
	hard_contact = absf(plane.roll) > 0.38 or plane.pitch < -0.21 or (plane.speed > 174 and not brushing) \
		or (plane.aero and plane.climb < -HARDEST)
	if brushing and not hard_contact:
		plane.position.y = height
		var way: Vector3 = plane.path()
		plane.set_path(Vector3(way.x, maxf(way.y, 0), way.z).normalized())
	elif _leaving and plane.aero and not hard_contact:
		# Not flying yet: the take-off goes on, with the engine as it was.
		plane.position.y = height
		plane.auto_level()
		plane.roll = 0
		plane.aero.rest()
		rolling = true
	elif not hard_contact:
		code = _airport_code(index)
		if assist:
			plane.yaw = atan2(-axis.x,-axis.y)
		plane.position.y = height
		plane.auto_level()
		plane.roll = 0
		if plane.aero:
			plane.aero.rest() # The nose comes down by itself.
		else:
			plane.pitch = 0
		plane.throttle = 0
		rolling = true
		landed = true
		_leaving = false
		arrival = false
		assist = false
