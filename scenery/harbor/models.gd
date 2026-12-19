extends RefCounted
## One indexed surface per model; -Z is forward. Vertex alpha marks lamps and windows.

const WHITE := Color(0.82, 0.81, 0.75)
const GLASS := Color(0.032, 0.079, 0.12, 0.5)
const STEEL := Color(0.039, 0.061, 0.087)
const RED := Color(0.81, 0.045, 0.012)
const HEADLIGHT := Color(1.0, 0.86, 0.61, 0.0)
const TAIL := Color(1.0, 0.017, 0.002, 0.0)

var vertices := PackedVector3Array()
var colors := PackedColorArray()
var indices := PackedInt32Array()


func box(x: float, y: float, z: float, w: float, h: float, length: float,
		paint: Color, bow := 1.0, roof := 1.0) -> void:
	var start := vertices.size()
	for up in [-1, 1]:
		var taper := roof if up == 1 else 1.0
		for corner in [Vector2(-1,-1), Vector2(1,-1), Vector2(1,1), Vector2(-1,1)]:
			var width := w * taper * (bow if corner.y < 0 else 1.0)
			vertices.append(Vector3(x + corner.x * width / 2, y + up * h / 2,
					z + corner.y * length * taper / 2))
			colors.append(paint)
	for index in [0,2,1, 0,3,2, 4,5,6, 4,6,7, 0,1,5, 0,5,4,
			1,2,6, 1,6,5, 2,3,7, 2,7,6, 3,0,4, 3,4,7]:
		indices.append(start + index)


func finish() -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func car() -> ArrayMesh:
	box(0, 0.28, 0, 1.73, 0.53, 3.9, STEEL)
	box(0, 0.72, 0, 1.95, 0.75, 4.8, WHITE)
	box(0, 1.32, 0.24, 1.85, 0.62, 3.2, STEEL, 1, 0.73)
	box(0, 1.65, 0.24, 1.39, 0.11, 2.4, WHITE)
	for side in [-1, 1]:
		box(side * 0.64, 0.82, -2.42, 0.54, 0.29, 0.1, HEADLIGHT)
		box(side * 0.64, 0.82, 2.42, 0.54, 0.29, 0.1, TAIL)
	return finish()


func mast(y: float, z: float) -> void:
	box(0, y + 3, z, 0.42, 6, 0.42, WHITE)
	box(0, y + 4, z, 4, 0.36, 0.53, WHITE)
	box(0, y + 6, z, 0.66, 0.66, 0.66, TAIL)
