extends RefCounted

# Chord fraction and height, starting under the swept leading edge. Each
# successive envelope rises further off the skin and spills over the tip.
const PROFILE := [
	Vector2(0.13, -0.55), Vector2(0.02, -0.48), Vector2(-0.02, -0.2),
	Vector2(-0.026, 0.12), Vector2(0, 0.44), Vector2(0.09, 0.77),
	Vector2(0.21, 0.94), Vector2(0.4, 1), Vector2(0.65, 0.92),
	Vector2(0.9, 0.8), Vector2(1.15, 0.72), Vector2(1.6, 0.68)
]
const SPANS := 24
const LAYERS := 12

static func wing(side: int) -> ArrayMesh:
	var vertices := PackedVector3Array()
	var coords := PackedVector2Array()
	var colors := PackedColorArray()
	var triangles := PackedInt32Array()
	for shell in LAYERS:
		var layer := float(shell) / (LAYERS - 1)
		for row in PROFILE.size():
			var section: Vector2 = PROFILE[row]
			for column in SPANS + 1:
				var u := float(column) / SPANS
				var x := lerpf(0.94, 5.12, u)
				var leading := x * 0.835 - 2.35
				var height := lerpf(0.225, 0.08, u) + layer * 0.46 * sin(PI * u)
				var z := lerpf(leading, 3.54, section.x)
				var y := 0.03 + height * section.y - 0.25 * smoothstep(4.72, 5.12, x)
				var i := vertices.size()
				vertices.append(Vector3(side * x, y, z))
				coords.append(Vector2(u, float(row) / (PROFILE.size() - 1)))
				colors.append(Color(layer, 0, 0))
				if row and column:
					var prev := i - SPANS - 1
					triangles.append_array([prev - 1, prev, i, prev - 1, i, i - 1])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_TEX_UV] = coords
	arrays[Mesh.ARRAY_INDEX] = triangles
	arrays[Mesh.ARRAY_COLOR] = colors
	var shape := ArrayMesh.new()
	shape.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return shape
