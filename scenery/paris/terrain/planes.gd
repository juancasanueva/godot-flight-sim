extends "res://scenery/rio/terrain/jungle.gd"
## Temperate crowns for the boulevards and woods, using the same plots and
## levels of detail as Rio's forest: spreading planes, domed limes and
## chestnuts, and narrow poplars and hornbeams.

const CROWNS := ["Plane", "Lime", "Column"]


func _init() -> void:
	_meshes.clear()
	for kind in 3:
		for level in 3:
			_meshes.append(_tree(level, kind))


static func _tree(level: int, kind: int) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var lobe := SphereMesh.new()
	lobe.radial_segments = [7, 6, 5][level]
	lobe.rings = [4, 3, 2][level]
	if level < 2:
		_trunk(surface, 0.42, 0.028)
	if level == 2:
		var size: Vector3 = [Vector3(1.0, 0.70, 1.0), Vector3(0.86, 0.76, 0.86), Vector3(0.46, 0.92, 0.46)][kind]
		surface.append_from(lobe, 0, Transform3D(Basis.IDENTITY.scaled(size), Vector3(0, 0.98 - size.y * 0.5, 0)))
		return _foliage(surface)
	var count: int = [[8, 4], [6, 4], [4, 3]][kind][level]
	for i in count:
		var axis := Basis(Vector3.UP, i * 2.39996)
		var share := float(i) / count
		var size: Vector3
		var center: Vector3
		if kind == 2:
			size = Vector3(0.40, 0.44, 0.40) * (1.0 - 0.32 * share)
			center = axis * Vector3(0.05, 0, 0) + Vector3(0, 0.34 + 0.46 * share, 0)
		elif i == 0:
			size = Vector3(0.62, 0.56, 0.60) if kind == 0 else Vector3(0.62, 0.66, 0.60)
			center = Vector3(0, 0.70 if kind == 0 else 0.64, 0)
		else:
			var spread := 0.29 if kind == 0 else 0.20
			size = Vector3(0.48, 0.38, 0.45) * (1.0 + 0.16 * sin(i * 4.1))
			center = axis * Vector3(spread + 0.05 * sin(i * 2.7), 0, 0)
			center.y = (0.56 if kind == 0 else 0.50) + 0.13 * sin(i * 1.9) + 0.06 * (i % 3)
		if level == 1:
			size *= 1.16
		surface.append_from(lobe, 0, Transform3D(axis.scaled_local(size), center))
	return _foliage(surface)
