extends RefCounted
## The standard atmosphere: what the air is like at a height.
const SEA_DENSITY := 1.225
const SEA_PRESSURE := 101325.0
const SEA_SOUND := 340.3
const TROPOPAUSE := 11000.0


static func temperature(height: float) -> float:
	return 288.15 - .0065 * clampf(height, 0, TROPOPAUSE)


static func pressure(height: float) -> float:
	var at := SEA_PRESSURE * pow(temperature(height) / 288.15, 5.2559)
	return at * exp((TROPOPAUSE - height) / 6341.6) if height > TROPOPAUSE else at


static func density(height: float) -> float:
	return pressure(height) / (287.05 * temperature(height))


static func sound(height: float) -> float:
	return 20.047 * sqrt(temperature(height))


## What the airspeed needle shows, in m/s: the speed at sea level that pushes as hard.
static func indicated(speed: float, height: float) -> float:
	if speed < 1:
		return maxf(speed, 0)
	var mach := speed / sound(height)
	var square := mach * mach
	var push := pow(1 + .2 * square, 3.5) - 1
	if mach > 1: # Behind the shock in front of the tube.
		push = 1.2 * square * pow(5.76 * square / (5.6 * square - .8), 2.5) - 1
	return SEA_SOUND * sqrt(5 * (pow(push * pressure(height) / SEA_PRESSURE + 1, 2.0 / 7) - 1))
