extends RefCounted
## Split a convex road outline into triangles on a regular terrain grid.
## Append vertices in corners.keys() order, starting at base, to match indices.

const AXES := [Vector2.RIGHT, Vector2.DOWN, Vector2.ONE]


# Clip convex strips along grid lines x, z, then x+z (the PlaneMesh diagonal).
# Split near the middle so even a long motorway has shallow recursion.
static func split(poly: PackedVector2Array, step: float, base: int, corners: Dictionary,
		indices: PackedInt32Array, axis: int = 0, extra: Vector2 = Vector2.ZERO) -> void:
	# Streamed boundary triangles have an extra crease through each edge
	# midpoint: 2*x + z (or x + 2*z) is an odd multiple of the step.
	var axes := AXES.size() + int(extra != Vector2.ZERO)
	while axis < axes:
		var seam := axis == AXES.size()
		var normal: Vector2 = extra if seam else AXES[axis]
		var lo := INF
		var hi := -INF
		for p in poly:
			var d := normal.dot(p)
			lo = minf(lo, d)
			hi = maxf(hi, d)
		var middle := (lo + hi) * 0.5 / step
		var cut := (2.0 * floorf(middle * 0.5) + 1.0 if seam else roundf(middle)) * step
		if cut <= lo + 0.001 or cut >= hi - 0.001:
			axis += 1
			continue
		var left := PackedVector2Array()
		var right := PackedVector2Array()
		for i in poly.size():
			var a := poly[i - 1]
			var b := poly[i]
			var da := normal.dot(a) - cut
			var db := normal.dot(b) - cut
			if da * db < 0.0:
				var cross := a.lerp(b, da / (da - db))
				left.append(cross)
				right.append(cross)
			if db <= 0.0:
				left.append(b)
			if db >= 0.0:
				right.append(b)
		split(left, step, base, corners, indices, axis, extra)
		split(right, step, base, corners, indices, axis, extra)
		return
	var fan := PackedInt32Array()
	for p in poly:
		if not corners.has(p):
			corners[p] = base + corners.size()
		fan.append(corners[p])
	for i in range(2, fan.size()):
		indices.append_array([fan[0], fan[i - 1], fan[i]])
