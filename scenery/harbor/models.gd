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


func ferry() -> ArrayMesh:
	for side in [-1, 1]:
		var x: float = side * 5.3
		box(x, 0, 4, 3.8, 5, 40, STEEL)
		box(x, 0, -22, 3.8, 5, 12, STEEL, 0.06)
		box(x, 9.5, 13, 1.9, 6, 3, RED)
		box(x, 12.6, 13, 2, 1, 3.2, STEEL)
	box(0, 2.7, 2, 15, 1, 44, RED)
	for deck in 2:
		var y := 3.9 + deck * 3.4
		box(0, y, 0, 14, 1.6, 38, WHITE)
		box(0, y + 1.6, 0, 13.95, 1.6, 37.9, GLASS)
		for j in range(-16, 18, 4):
			box(0, y + 1.6, j, 14, 1.6, 0.27, WHITE)
		box(0, y + 2.5, 0, 14.5, 0.22, 39, WHITE)
	box(0, 11.1, -12, 10, 2, 8, GLASS)
	box(0, 12.2, -12, 11, 0.4, 9, RED)
	mast(12, -12)
	return finish()


func mast(y: float, z: float) -> void:
	box(0, y + 3, z, 0.42, 6, 0.42, WHITE)
	box(0, y + 4, z, 4, 0.36, 0.53, WHITE)
	box(0, y + 6, z, 0.66, 0.66, 0.66, TAIL)


func cargo() -> ArrayMesh:
	for band in 2:
		var paint := RED if band == 0 else STEEL
		var y := -1.0 if band == 0 else 7.0
		var h := 6.0 if band == 0 else 10.0
		box(0, y, 15, 35, h, 190, paint)
		box(0, y, -97, 35, h, 34, paint, 0.06)
	# Bridge, observation deck, funnel and foremast.
	box(0, 22, 66, 24, 20, 19, WHITE)
	for level in 4:
		box(0, 18 + level * 4, 66, 24.3, 0.91, 19.3, GLASS)
	box(0, 33, 65, 34, 2.1, 19, GLASS)
	box(0, 34.4, 65, 35, 0.8, 20, WHITE)
	box(0, 23, 86, 8, 22, 10, RED)
	box(0, 35, 86, 8.2, 3, 10.2, STEEL)
	mast(35, 64)
	mast(12, -94)
	var palette := [RED, WHITE, Color(0.021, 0.19, 0.41), Color(0.014, 0.29, 0.26),
			Color(0.83, 0.39, 0.025), Color(0.42, 0.041, 0.017)]
	var rng := RandomNumberGenerator.new()
	rng.seed = 285
	for row in 10:
		var layers := rng.randi_range(2, 4)
		for col in 8:
			for level in layers:
				box((col - 3.5) * 4, 13.53 + 3.06 * level, -71 + 12.8 * row,
						3.86, 3, 12.35, palette[rng.randi() % palette.size()])
	return finish()
