extends RefCounted
## Positive closing speed means the aircraft is moving toward the listener.
var engine_db := -18.0
var wind_db := -38.0
var pitch := 1.0
var bump := 0.0 # What the gamepad feels: the two below together.
var tremor := 0.0 # From the wheels on the runway.
var buffet := 0.0 # From gusts.
var burner := 0.0 # From the afterburner, with a kick as it lights.
var _lit := 0.0
var rumble_db := -60.0
var clock := 0.0

func update(dt: float, speed: float, power: float, closing: float, inside: bool,
		rolling: bool, gust: float, reheat := 0.0) -> void:
	clock += dt
	var rush := smoothstep(25.0,310.0,speed)
	var roll := smoothstep(0.0,85.0,speed) if rolling else 0.0
	var flutter := sin(clock*18.0)*0.46 + sin(clock*11.4)*0.54
	var pulse := pow(maxf(0.0,cos(clock*34.0)),10)
	engine_db = -20.0 + power*9.0 - (8.5 if inside else 0.0)
	wind_db = -37.0 + rush*25.0 + (3.4+flutter*2.7)*gust + flutter*rush - (11 if inside else 0)
	rumble_db = -60.0 + (41.0 + pulse*4.0)*roll - (4 if inside else 0)
	var shift := 1.0 if inside else 1.0+0.29*tanh(closing*0.008)
	pitch = (0.72+power*0.45)*shift
	tremor = roll*(0.52+0.48*pulse)
	buffet = rush*gust*(0.4+0.27*flutter)
	bump = tremor + buffet
	# On the runway the wheels are felt first, and that roll stays gentle.
	var kick := maxf(0, reheat - _lit)
	_lit = lerpf(_lit, reheat, 1 - exp(-dt * 3))
	burner = lerpf(burner, reheat * (.35 if rolling else 1.0) + kick, 1 - exp(-dt * 7))
	if burner < .001:
		burner = 0.0


## Uneven, from -1 to 1 on each axis: no single tone to tire the eyes.
static func rumble(at: float) -> Vector2:
	return Vector2(sin(at * 57) * .5 + sin(at * 83 + 1.3) * .3 + sin(at * 31 + .4) * .2,
		sin(at * 67 + .9) * .5 + sin(at * 91) * .3 + sin(at * 37 + 2.1) * .2) \
		* (.7 + .3 * sin(at * 5.3) * sin(at * 3.1))
