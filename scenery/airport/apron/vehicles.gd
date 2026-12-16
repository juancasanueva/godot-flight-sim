extends "res://scenery/harbor/models.gd"
## Low-floor airport vehicles. Like the harbor models, -Z is forward and
## vertex alpha distinguishes the lamps and glass from painted panels.

const BLUE := Color(0.01, 0.18, 0.42)
const AQUA := Color(0.02, 0.61, 0.66)
const GOLD := Color(1.0, 0.51, 0.02)


func bus() -> ArrayMesh:
	# Keep the roof vents below the retracted bridge cab (2.55 m clearance).
	box(0, 0.78, 0, 2.52, 0.94, 10.2, WHITE)
	box(0, 0.42, 0, 2.54, 0.28, 10.24, BLUE)
	box(0, 1.06, 0, 2.54, 0.22, 10.24, AQUA)
	box(0, 1.71, 0, 2.48, 1.04, 10.16, GLASS)
	box(0, 2.25, 0, 2.56, 0.17, 10.24, WHITE, 1, 0.97)
	box(0, 2.39, 0.8, 1.84, 0.14, 3.6, BLUE)
	for i in 6:
		box(0, 2.47, -0.5 + 0.53 * i, 1.42, 0.04, 0.27, STEEL)
	for side in [-1, 1]:
		for i in 8:
			box(side * 1.24, 1.71, -4.9 + i * 1.4, 0.06, 1.02, 0.12, STEEL)
		for z in [-4.18, 1.42]:
			box(side * 1.28, 1.28, z, 0.06, 1.92, 1.21, STEEL)
			for panel in [-1, 1]:
				box(side * 1.32, 1.42, z + panel * 0.29, 0.04, 1.38, 0.46, GLASS)
		box(side * 0.91, 0.84, -5.11, 0.47, 0.22, 0.09, HEADLIGHT)
		box(side * 1.02, 0.9, 5.11, 0.18, 0.56, 0.09, TAIL)
	box(0, 2.04, -5.1, 1.64, 0.24, 0.09, STEEL)
	box(0, 2.04, -5.16, 1.27, 0.11, 0.04, GOLD)
	_wheels(1.18, 2.92, 0.46)
	return finish()


func patrol() -> ArrayMesh:
	box(0, 0.63, 0, 1.87, 0.71, 4.49, GOLD, 0.94)
	box(0, 1.23, 0.14, 1.82, 0.6, 3.01, GLASS, 1, 0.73)
	box(0, 1.55, 0.14, 1.43, 0.12, 2.3, GOLD)
	box(0, 1.69, -0.18, 0.98, 0.17, 0.24, STEEL)
	for side in [-1, 1]:
		box(side * 0.43, 1.71, -0.18, 0.32, 0.17, 0.25, HEADLIGHT)
		box(side * 0.59, 0.78, -2.25, 0.46, 0.19, 0.09, HEADLIGHT)
		box(side * 0.7, 0.74, 2.25, 0.39, 0.21, 0.09, TAIL)
		for i in 10:
			box(side * 0.94, 0.72 + (i % 2) * 0.14, -0.94 + i * 0.21, 0.06, 0.14, 0.21, STEEL)
	_wheels(0.87, 1.43, 0.33)
	return finish()


func _wheels(track: float, axle: float, radius: float) -> void:
	for side in [-1, 1]:
		for z in [-axle, axle]:
			# One continuous profile from the inner tread to the hub.
			for ring in 4:
				var x: float = side * (track + [-0.14, 0.14, 0.14, 0.16][ring])
				var r: float = radius * [1.0, 1.0, 0.51, 0.0][ring]
				var start := vertices.size()
				for j in 12:
					var t: float = side * TAU * j / 12
					vertices.append(Vector3(x, radius + r * cos(t), z + r * sin(t)))
					colors.append(STEEL if ring < 3 else WHITE)
					if ring:
						var a := start + j
						var b := start + (j + 1) % 12
						for k in [a-12, a, b, a-12, b, b-12]:
							indices.append(k)
