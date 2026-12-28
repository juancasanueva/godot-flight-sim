extends RefCounted
## The realistic flight model: lift, drag, thrust and weight on one jet. motion.gd keeps
## the state that the rest of the game reads and hands over its ticks while one of these is
## attached. The stick asks for an angle of attack within the limits of the jet, as the
## computers of a fighter do, so the nose stays steady at any tick rate.
const Air := preload("res://flight/air.gd")
const Envelope := preload("res://flight/airframe/envelope.gd")
const G := Envelope.GRAVITY
const TICK := 1.0 / 120
const FASTEST_TURN := .85 # Radians per second of the nose.
const RELAXED := .62 # Share of the highest angle of attack that the jet takes by itself.
const SLIP := .1 # Sideslip at full pedal, in radians.
const SPREAD := Vector2(95, 150) # Indicated speeds between which the flaps go in.
const GEAR_DRAG := .02
const FLAP_DRAG := .014
const BRAKE_DRAG := .045
const TOP := 21000.0

var jet: Envelope
var gear := 0.0 # 1 with the wheels down.
var power := 0.0 # The engine, following the lever.
var load := 1.0 # What the pilot feels, in g.
var alpha := 0.0 # Radians.
var slip := 0.0
var flaps := 0.0
var brake := 0.0
var indicated := 0.0
var mach := 0.0
var strain := 0.0 # From 0 to 1 on the last quarter of the way to the stall.
var slow := false # The wings can hardly carry the jet at this speed.
var endurance := 1.0 # Blood in the head: 0 is blackout.
var redness := 0.0
var _feel := Vector3.ZERO # The stick after the hands of the pilot.
var _rates := Vector3.ZERO
var _clock := 0.0


func _init(model := "Falcon") -> void:
	jet = Envelope.of(model)


func reset() -> void:
	load = 1
	alpha = 0
	slip = 0
	strain = 0
	slow = false
	endurance = 1
	redness = 0
	brake = 0
	_feel = Vector3.ZERO
	_rates = Vector3.ZERO


func stick() -> Vector3:
	return _feel


## Angle of attack at that speed, in degrees: what the gauges call on speed.
func approach_alpha() -> float:
	var speed := approach_speed()
	var slow_mach := speed / Air.SEA_SOUND
	return rad_to_deg(jet.angle_for(jet.weight / (Envelope.pressure(slow_mach, 0) * jet.wing), slow_mach, 1))


## Speed for a landing with the flaps and the wheels down.
func approach_speed() -> float:
	return 1.3 * jet.stall()


## Steady flight at the present speed along this slope: nose, lever and engine to match.
func settle(plane: RefCounted, slope := 0.0) -> void:
	reset()
	_sense(plane.speed, plane.position.y)
	var push := _push(plane.position.y)
	var wanted := 0.0
	alpha = 0
	for i in 4: # A raised nose lets the engine carry a part.
		wanted = (jet.weight * cos(slope) - jet.thrust(power, mach, plane.position.y) * sin(alpha)) / maxf(push, 1)
		alpha = minf(jet.angle_for(wanted, mach, flaps), jet.limit)
		power = _lever_for(jet.drag(wanted, alpha, mach, _extra()) * push + jet.weight * sin(slope), plane.position.y)
	plane.pitch = slope + alpha
	plane.set_path(-(Basis(Vector3.UP, plane.yaw) * Basis(Vector3.RIGHT, slope)).z)
	plane.throttle = power


func _lever_for(needed: float, height: float) -> float:
	var least := 0.0
	var most := 1.0
	for i in 14:
		var lever := (least + most) / 2
		if jet.thrust(lever, mach, height) * cos(alpha) < needed:
			least = lever
		else:
			most = lever
	return most


## Follows the path of a landing assist at the speed for it, with the nose where the
## wings need it.
func glide(plane: RefCounted, dt: float) -> void:
	var slope: float = plane.pitch
	plane.speed = move_toward(plane.speed, approach_speed(), 6 * dt)
	_answer(plane, dt)
	_sense(plane.speed, plane.position.y)
	var push := _push(plane.position.y)
	var wanted := jet.weight * cos(slope) / push
	var share := 1 - exp(-dt / .4)
	alpha = lerpf(alpha, minf(jet.angle_for(wanted, mach, flaps), jet.limit), share)
	load = lerpf(load, cos(slope), share)
	slip = 0
	strain = 0
	slow = false
	_rates = Vector3.ZERO
	_feel = Vector3.ZERO
	var needed := jet.drag(wanted, alpha, mach, _extra()) * push + jet.weight * sin(slope)
	plane.throttle = move_toward(plane.throttle, _lever_for(needed, plane.position.y), dt * .4)
	plane.set_path(-plane.attitude().z)
	plane.position += plane.path() * plane.speed * dt
	plane.pitch = slope + alpha
	_blood(dt)


## The wheels leave the ground, or the deck: the nose goes on turning at this rate.
func lift_off(plane: RefCounted, rate: float) -> void:
	power = maxf(power, plane.throttle if rate == 0 else 0.0)
	alpha = plane.pitch
	_feel = Vector3(0, .25 if rate > 0 else 0.0, 0)
	_rates = Vector3(rate, 0, 0)


## Standing or rolling on the wheels.
func rest() -> void:
	load = 1
	slip = 0
	strain = 0
	slow = false
	_feel = Vector3.ZERO
	_rates = Vector3.ZERO


func step(plane: RefCounted, dt: float, stick: Vector3, lever: float) -> void:
	plane.throttle = clampf(plane.throttle + lever * dt * .41, 0, 1)
	var parts := maxi(1, ceili(dt / TICK - .001))
	for i in parts:
		_tick(plane, dt / parts, stick)
	_blood(dt)


## On the wheels: the new speed after this tick. A short runway asks for a certain braking.
func roll(plane: RefCounted, dt: float, lever: float, braking := 0.0) -> float:
	plane.throttle = clampf(plane.throttle + lever * dt * .65, 0, 1)
	_answer(plane, dt)
	_sense(plane.speed, plane.position.y)
	alpha = plane.pitch
	var push := _push(plane.position.y)
	var cl := jet.lifting(alpha, mach, flaps)
	var rest := maxf(0, jet.weight - cl * push)
	var stopping: bool = lever < 0 and plane.throttle < .05
	var hold := rest * (.4 if stopping else .025)
	var drive := jet.thrust(power, mach, plane.position.y) - jet.drag(cl, alpha, mach, _extra()) * push
	rest()
	_blood(dt)
	if plane.speed == 0 and (drive < hold or plane.throttle < .06):
		return 0.0
	var gain := (drive - hold) / jet.mass
	return maxf(0, plane.speed + (minf(gain, -braking) if stopping else gain) * dt)


## True once the wings carry the jet at the angle it has.
func carried(plane: RefCounted) -> bool:
	return jet.lifting(plane.pitch, mach, flaps) * _push(plane.position.y) >= jet.weight * cos(plane.pitch)


## Nose angle for the take-off, and the speed at which it is enough.
func rotation() -> Vector2:
	var nose := clampf(jet.limit * .5, .17, .24)
	return Vector2(nose, sqrt(2 * jet.weight / (Air.SEA_DENSITY * jet.wing * jet.lifting(nose, .25, 1))))


func _push(height: float) -> float:
	return Envelope.pressure(mach, height) * jet.wing


func _extra() -> float:
	return GEAR_DRAG * gear + FLAP_DRAG * flaps + BRAKE_DRAG * brake


## The air around a jet that a catapult or a cable moves, for its gauges.
func sense(plane: RefCounted) -> void:
	_sense(plane.speed, plane.position.y)


func _sense(speed: float, height: float) -> void:
	mach = speed / Air.sound(height)
	indicated = Air.indicated(speed, height)
	flaps = 1 - smoothstep(SPREAD.x, SPREAD.y, indicated)


func _answer(plane: RefCounted, dt: float) -> void:
	# The burner lights and goes out faster than the engine turns.
	var pace := 1 - exp(-dt / (jet.spool * (.35 if minf(power, plane.throttle) >= Envelope.MILITARY else 1.0)))
	power = lerpf(power, plane.throttle, pace)
	brake = move_toward(brake, 1 - smoothstep(.04, .12, plane.throttle), dt * 1.5)


# Keys press at once, hands do not; a real stick passes almost as it is.
func _hands(plane: RefCounted, stick: Vector3, dt: float) -> void:
	for i in 3:
		var pace := .09
		if plane.keyed[i] and absf(stick[i]) > absf(_feel[i]):
			pace = .45 if i == 1 else .22
		_feel[i] = lerpf(_feel[i], stick[i], 1 - exp(-dt / pace))


func _tick(plane: RefCounted, dt: float, stick: Vector3) -> void:
	_clock += dt
	_answer(plane, dt)
	_hands(plane, stick, dt)
	var height: float = plane.position.y
	var frame: Basis = plane.attitude()
	var speed := maxf(plane.speed, .5)
	var velocity: Vector3 = plane.path() * plane.speed
	var air := velocity * frame # In the axes of the jet.
	_sense(speed, height)
	alpha = atan2(-air.y, -air.z)
	slip = asin(clampf(air.x / speed, -1, 1))
	var push := _push(height)
	var weight := jet.weight
	var across := Vector3(0, cos(alpha), -sin(alpha)) # Where the lift points.
	var drive := jet.thrust(power, mach, height)
	var up := (frame * across).y # Share of the weight that bends the path.
	var held := up * weight - drive * sin(alpha) # What the wings have to hold of it.

	# What the wings do now.
	var cl := jet.lifting(alpha, mach, flaps)
	var cd := jet.drag(cl, alpha, mach, _extra()) + .6 * slip * slip
	var force := across * cl * push - air / speed * cd * push
	force += Vector3.LEFT * slip * .9 * push + Vector3.FORWARD * drive
	var felt := force / jet.mass
	load = felt.y / G

	# What the pilot asks for.
	var most := minf(jet.angle_for(weight / push * _allowed(), mach, flaps), jet.limit)
	if most > jet.peak * .9 or weight / push * jet.g > jet.most(mach, flaps):
		most = jet.limit
	var least := maxf(jet.angle_for(weight / push * Envelope.LOWEST, mach, flaps), -.5 * jet.peak)
	# Hands off it does not hang on to its height at any price: too slow, the nose drops.
	var easy := clampf(jet.angle_for(held / push, mach, flaps), least, RELAXED * minf(jet.limit, jet.peak))
	var pull := _feel.y
	var bank := -_feel.x * jet.roll
	if not plane.rate_flight:
		var order := _autopilot(plane, velocity, speed, easy, most, least)
		pull = order.y
		bank = order.x
	elif pull > -.1 and _climbs_out(plane):
		pull = maxf(pull, clampf((plane.climb_slope() - asin(clampf(velocity.y / speed, -1, 1))) * 4, 0, .8))
	var wish := lerpf(easy, most, pull) if pull >= 0 else lerpf(easy, least, -pull)

	# How much air there is to steer with.
	var grip := clampf(indicated / 85, .3, 1)
	if jet.vectored:
		grip = maxf(grip, .75)
	var spent := absf(alpha) / jet.peak
	strain = smoothstep(.75, 1, maxf(spent, alpha / jet.limit)) * smoothstep(20, 50, indicated)
	slow = jet.load_at(speed, height, flaps) < 1.15

	var turning := (felt.dot(across) - G * up) / speed # The path bends this fast already.
	var pitching := clampf(turning + 3.2 * (wish - alpha), -FASTEST_TURN, FASTEST_TURN) * grip
	var yawing := (G * frame.x.y - felt.x) / speed - 2.2 * (slip + _feel.z * SLIP) * grip
	yawing = clampf(yawing, -FASTEST_TURN, FASTEST_TURN)
	bank *= grip * grip * (1 - .6 * smoothstep(.45, 1.1, spent))
	if spent > 1 and not jet.vectored:
		# Past the peak one wing lets go before the other.
		bank += (.9 * sin(_clock * 2.3) + .5 * sin(_clock * 5.1)) * smoothstep(1, 1.25, spent) * grip
	_rates.x = lerpf(_rates.x, pitching, 1 - exp(-dt / .11))
	_rates.y = lerpf(_rates.y, yawing, 1 - exp(-dt / .15))
	_rates.z = lerpf(_rates.z, bank, 1 - exp(-dt / .16))

	var pulling := felt + Vector3.DOWN * G * frame
	plane.seat_acceleration = pulling
	velocity += frame * pulling * dt
	plane.position += velocity * dt
	speed = velocity.length()
	plane.speed = speed
	if speed > .001:
		plane.set_path(velocity / speed)
	# The jet rolls about its path, not about its nose, so that a high nose does not
	# turn into a sideslip.
	var axis := -air / maxf(air.length(), .001)
	if axis.z < .5:
		axis = Vector3.BACK
	plane.turn_by((Vector3(_rates.x, _rates.y, 0) + axis * _rates.z) * dt, dt)
	if plane.position.y > TOP:
		plane.position.y = TOP


## Off the catapult or the runway the nose comes up by itself, unless the pilot gives up.
func _climbs_out(plane: RefCounted) -> bool:
	return plane.climbing_out and plane.throttle > .5


## Bank and slope, for the modes in which the jet levels itself: the stick holds an attitude.
func _autopilot(plane: RefCounted, velocity: Vector3, speed: float, easy: float, most: float, least: float) -> Vector2:
	var carry := jet.load_at(speed, plane.position.y, flaps)
	var steepest := acos(clampf(1.05 / maxf(carry * .85, 1.06), 0, 1))
	var target := clampf(-_feel.x * plane.BANK_LIMIT, -steepest, steepest)
	var bank := clampf((target - plane.roll) * 2.6, -jet.roll, jet.roll)
	var slope := asin(clampf(velocity.y / speed, -1, 1))
	var goal := clampf(_feel.y * plane.PITCH_LIMIT, -1.2, 1.2)
	if _feel.y > -.1 and _climbs_out(plane):
		goal = maxf(goal, plane.climb_slope())
	# Slow jets do not climb: keep the speed that carries them.
	goal = minf(goal, lerpf(-.12 + .06 * gear, 1.2, smoothstep(1.1, 1.7, carry)))
	var bend := clampf((goal - slope) * 1.3, -.4, .5)
	var needed := (cos(slope) + bend * speed / G) / maxf(.18, cos(plane.roll))
	# Close to the stall only the pilot pulls that hard; hands off, speed comes first. With
	# the wheels down there is no height left to trade for it.
	var share := lerpf(.5 + .45 * gear, 1, maxf(smoothstep(1.1, 1.7, carry), _feel.y))
	needed = clampf(needed, Envelope.LOWEST * .6, minf(carry * share, _allowed()))
	var angle := jet.angle_for(jet.weight * needed / _push(plane.position.y), mach, flaps)
	if angle >= easy:
		return Vector2(bank, clampf((angle - easy) / maxf(most - easy, .001), 0, 1))
	return Vector2(bank, -clampf((easy - angle) / maxf(easy - least, .001), 0, 1))


# -- The pilot --------------------------------------------------------------------------

## The load the pilot can still pull: without blood in the head the hand gives way.
func _allowed() -> float:
	return minf(jet.g, lerpf(4.0, jet.g, smoothstep(0, .15, endurance)))


func _blood(dt: float) -> void:
	if load > 5:
		endurance -= pow((load - 5) / 4, 1.5) / 8 * dt
	elif load < 4:
		endurance += (4 - maxf(load, 0)) / 14 * dt
	endurance = clampf(endurance, 0, 1)
	redness = clampf(redness + (.35 if load < -1.8 else -.5) * dt, 0, 1)


## How dark the view is, from 0 to 1.
func blackout() -> float:
	return 1 - smoothstep(0, .55, endurance)
