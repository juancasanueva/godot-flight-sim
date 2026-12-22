extends "res://scenery/harbor/models.gd"
## Moored yachts, ten metres long; -Z is the bow. The harbour's paint tints
## the hull with the colour of the instance.

const HULLS := [Color.WHITE, Color(0.94, 0.95, 0.93), Color(0.90, 0.88, 0.80), Color(0.20, 0.29, 0.46),
	Color.WHITE, Color(0.86, 0.90, 0.94), Color.WHITE, Color(0.24, 0.42, 0.42), Color.WHITE,
	Color(0.95, 0.94, 0.90), Color(0.45, 0.13, 0.11), Color.WHITE, Color(0.92, 0.92, 0.94)]
const TEAK := Color(0.40, 0.27, 0.15)
const SPAR := Color(0.72, 0.73, 0.74)
const CANVAS := Color(0.10, 0.20, 0.38)


func _hull(beam: float, freeboard: float) -> void:
	box(0, freeboard * 0.5 - 0.15, 1.1, beam, freeboard + 0.3, 6.6, WHITE, 0.98, 1.04)
	box(0, freeboard * 0.5 - 0.15, -3.45, beam * 0.98, freeboard + 0.3, 2.9, WHITE, 0.06, 1.04)
	box(0, freeboard + 0.02, 0.9, beam * 0.88, 0.06, 6.4, TEAK, 0.95)


func sloop() -> ArrayMesh:
	_hull(3.1, 1.0)
	box(0, 1.25, -0.4, 1.9, 0.5, 4.0, WHITE, 0.6, 0.86)
	box(0, 1.27, -0.4, 1.93, 0.2, 3.2, GLASS, 0.66, 0.95)
	box(0, 7.4, -1.1, 0.15, 12.8, 0.15, SPAR)
	box(0, 2.35, 1.1, 0.38, 0.38, 4.3, CANVAS)
	box(0, 8.0, -1.1, 1.7, 0.08, 0.08, SPAR)
	return finish()


func cruiser() -> ArrayMesh:
	_hull(3.6, 1.35)
	box(0, 1.95, 0.3, 2.9, 1.2, 5.0, WHITE, 0.7, 0.86)
	box(0, 2.10, 0.25, 2.93, 0.5, 4.6, GLASS, 0.72, 0.92)
	box(0, 2.95, 0.9, 2.2, 0.7, 2.6, WHITE, 0.8, 0.9)
	box(0, 4.05, 1.2, 2.1, 0.1, 2.3, CANVAS)
	box(0, 4.6, 1.9, 0.08, 1.8, 0.08, SPAR)
	return finish()
