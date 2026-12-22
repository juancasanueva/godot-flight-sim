extends RefCounted
## A Canary Island date palm, the tree of the Embarcadero and Dolores Street.

const HEIGHT := 7.6
const REACH := 3.9


static func mesh(level: int, material: Material) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_material(material)
	var sides: int = [9, 6, 3][level]
	# The trunk swells into the cut leaf bases below the crown.
	var rings := [[0.0, 0.52], [0.5, 0.36], [HEIGHT - 1.3, 0.31], [HEIGHT - 0.5, 0.62], [HEIGHT, 0.34]]
	if level == 2:
		rings = [[0.0, 0.42], [HEIGHT, 0.42]]
	for i in rings.size() - 1:
		for side in sides:
			var quad: Array = []
			for corner in [[i, side], [i, side + 1], [i + 1, side + 1], [i + 1, side]]:
				var way := Basis(Vector3.UP, corner[1] * TAU / sides) * Vector3.RIGHT
				quad.append([way * rings[corner[0]][1] + Vector3.UP * rings[corner[0]][0], way, Vector2(rings[corner[0]][0] * 3.0, 0)])
			_quad(surface, quad, Color(0, 0, 0, 0))
	var fronds: int = [34, 20, 9][level]
	var steps: int = [5, 3, 2][level]
	for i in fronds:
		var up := 1.0 - (i + 0.5) / fronds # Young fronds stand, old ones hang.
		var axis := Basis(Vector3.UP, i * 2.39996)
		var rise := lerpf(-0.35, 1.35, up)
		var ribs: Array = []
		for step in steps + 1:
			var t := float(step) / steps
			var out := REACH * lerpf(1.0, 0.72, up * up) * t * (1.0 - 0.1 * t)
			ribs.append(Vector3(out, HEIGHT + rise * out * (1.0 - 0.32 * t) - 1.25 * t * t, 0))
		for step in steps:
			for hand: float in [-1.0, 1.0]:
				var quad: Array = []
				for corner in [[step, 0.0], [step + 1, 0.0], [step + 1, 1.0], [step, 1.0]]:
					var t := float(corner[0]) / steps
					var wide: float = corner[1] * (0.62 if level < 2 else 0.85) * sin(PI * (0.10 + 0.86 * t))
					var normal := axis * Vector3(0.25, 0.9, hand * 0.45).normalized()
					quad.append([axis * (ribs[corner[0]] + Vector3(0, -wide * 0.42, wide * hand)), normal, Vector2(t * 21.0, corner[1])])
				_quad(surface, quad, Color(0.25 + 0.75 * up, 0, 0, 1))
	surface.index()
	return surface.commit()


static func _quad(surface: SurfaceTool, quad: Array, tint: Color) -> void:
	for corner: int in [0, 1, 2, 0, 2, 3]:
		surface.set_color(tint)
		surface.set_normal(quad[corner][1])
		surface.set_uv(quad[corner][2])
		surface.add_vertex(quad[corner][0])
