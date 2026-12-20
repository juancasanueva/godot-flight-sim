extends "res://scenery/harbor/models.gd"
## One indexed surface per campus. +Z faces the runway across the apron.

const SHEET := Color(0.52, 0.54, 0.55)
const ROOF := Color(0.24, 0.28, 0.31)


func stand(naval: bool) -> ArrayMesh:
	var extent := 15.0 if naval else 9.0
	for side in [-1, 1]:
		box(side * extent, 0, 0, 0.18, 0.01, extent * 2, WHITE)
	box(0, 0, -extent, extent * 2, 0.01, 0.19, RED)
	box(0, 0, extent, 0.23, 0.01, extent * 2, Color(0.95, 0.59, 0.035))
	return finish()


func campus(code: String, size: Vector2, width: float, face: float) -> ArrayMesh:
	var airline := code == "KOAK"
	var naval := code == "KNGZ"
	var height := 14.0 if airline else 8.0
	var depth := 55.0 if airline else 24.0
	var z := face - depth * 0.5
	var trim := Color(0.018, 0.24, 0.37) if airline else RED
	box(0, height / 2, z, width, height, depth, WHITE)
	for level in (3 if airline else 2):
		box(0, 2.2 + 3.8 * level, z, width + 0.2, 2.7, depth + 0.2, GLASS)
	box(0, height, z, width + 3, 0.6, depth + 3, trim)
	for i in int(width / 12):
		var x := 6.0 + 12 * i - width / 2
		box(x, height / 2, face + 0.2, 0.75, height, 0.7, SHEET)
		if i % 3 == 0:
			box(x, height + 1, z, 7, 2, 4, ROOF)
			box(x, height + 2.1, z, 6, 0.3, 3, SHEET)
	if code == "KHAF":
		# Half Moon Bay has a beacon, not an ATC tower.
		mast(height, z)
	else:
		var tall := 47.0 if airline else (31.0 if naval else 19.0)
		_tower(width / 2 + 15, z, tall, trim)
	var bays := 2 if airline else (3 if naval else 5)
	var gap := width / 2 + 32
	var spacing := (size.x / 2 - gap) / bays
	for side in [-1, 1]:
		for i in bays:
			var x: float = side * (gap + (i + 0.5) * spacing)
			_hangar(x, z, spacing - 5, trim if i % 2 == 0 else ROOF)
	return finish()


func _hangar(x: float, z: float, width: float, trim: Color) -> void:
	var h := width * 0.28
	var depth := width * 0.76
	var face := z + depth * 0.5
	box(x, h / 2, z, width, h, depth, SHEET)
	box(x, h, z, width + 2, 0.8, depth + 2, trim)
	box(x, h + 1, z, width + 1, 1.5, depth + 1, WHITE, 1, 0.82)
	box(x, h * 0.42, face, width * 0.85, h * 0.84, 0.25, ROOF)
	box(x, h * 0.61, face + 0.14, width * 0.8, 1.2, 0.12, GLASS)
	for i in range(-2, 3):
		box(x + width * i * 0.14, h * 0.42, face + 0.22, 0.2, h * 0.84, 0.16, SHEET)
		box(x + width * i * 0.14, h + 1.8, z, 1.3, 0.2, depth * 0.61, ROOF)
	box(x, h * 0.91, face + 0.35, 1.6, 0.3, 0.5, HEADLIGHT)


func _tower(x: float, z: float, h: float, trim: Color) -> void:
	box(x, h / 2, z, 10, h, 10, WHITE, 1, 0.65)
	box(x, h / 2, z + 4, 3, h, 2.4, trim)
	box(x, h - 2, z, 9, 4, 9, ROOF, 1, 1.6)
	box(x, h, z, 17, 0.7, 17, WHITE)
	box(x, h + 2, z, 12, 3.6, 12, GLASS, 1, 1.25)
	box(x, h + 4, z, 16, 0.75, 16, trim)
	box(x, h + 8, z, 0.45, 8, 0.45, WHITE)
	box(x, h + 10, z, 6, 1.2, 1.6, SHEET)
	box(x, h + 12, z, 0.8, 0.8, 0.8, TAIL)
