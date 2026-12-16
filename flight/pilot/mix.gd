extends RefCounted
## Positive closing speed means the aircraft is moving toward the listener.
var engine_db := -18.0
var wind_db := -38.0
var pitch := 1.0
var bump := 0.0
var rumble_db := -60.0
var clock := 0.0

func update(dt: float, speed: float, power: float, closing: float, inside: bool,
		rolling: bool, gust: float) -> void:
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
	bump = roll*(0.52+0.48*pulse) + rush*gust*(0.4+0.27*flutter)
