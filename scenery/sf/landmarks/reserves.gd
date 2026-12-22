extends RefCounted
## Ground kept clear of surveyed buildings because a model stands there.
## Circles are east, south and radius in the Bay's frame, in metres.

const CIRCLES := [
	[7157, 3362, 34], [6641, 2749, 32], [2238, 7194, 40], [6372, 1948, 14],
	[2629, 1889, 48], [2600, 1800, 60], [2590, 1960, 60], [4862, -780, 210],
]
## East, south, half sizes and heading in degrees from east towards south.
const PLOTS := [
	[7800, 4615, 145, 120, 0.0], # Oracle Park
	[5190, 4521, 52, 60, -9.0], # City Hall
	[7461, 2715, 30, 106, 36.5], # Ferry Building
]


static func plots() -> Array[PackedVector2Array]:
	var result: Array[PackedVector2Array] = []
	for circle in CIRCLES:
		var ring := PackedVector2Array()
		for i in 16:
			ring.append(Vector2(circle[0], circle[1]) + Vector2.from_angle(i * TAU / 16.0) * circle[2])
		result.append(ring)
	for plot in PLOTS:
		var frame := Transform2D(deg_to_rad(plot[4]), Vector2(plot[0], plot[1]))
		var half := Vector2(plot[2], plot[3])
		result.append(frame * PackedVector2Array([-half, Vector2(half.x, -half.y), half, Vector2(-half.x, half.y)]))
	return result
