extends RefCounted
## What stands off San Francisco's walls and roofs. Models are unit pieces
## placed by block.gd; the second UV holds the half width of a face and its
## finish (see fittings.gdshader): plain, bracketed, tiled, gable front or bay window.

enum { CANTED, BOXED, CORNICE, PENT, GABLE, CHIMNEY, HUT, PLANT, SOLAR, TANK }
const NAMES := ["Bays", "Boxes", "Cornices", "Tiles", "Gables", "Chimneys", "Huts", "Plant", "Solar", "Tanks"]
const RADIUS := [0.0, 0.0, 0.0, 0.0, 0.0, 0.7, 1.9, 2.3, 1.7, 2.1]
const REACH := [1200.0, 1200.0, 900.0, 1300.0, 1700.0, 800.0, 1300.0, 1200.0, 900.0, 2000.0]
const SHADOW := [true, true, false, true, true, false, true, false, false, true]
const PLAIN := 0.0
const BRACKETS := 0.25
const TILES := 0.5
const FRONT := 0.75
const WINDOWS := 1.0


static func models() -> Array[Mesh]:
	return [_bay([Vector2(1.5, 0), Vector2(0.88, 0.86), Vector2(-0.88, 0.86), Vector2(-1.5, 0)]),
		_bay([Vector2(1.65, 0), Vector2(1.65, 0.62), Vector2(-1.65, 0.62), Vector2(-1.65, 0)]),
		_cornice(), _pent(), _gable(), _chimney(), _hut(), _plant(), _solar(), _tank()]


static func _start() -> SurfaceTool:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	return surface


static func _finish(surface: SurfaceTool) -> Mesh:
	return surface.commit()


# Corners run anticlockwise seen from outside.
static func _quad(surface: SurfaceTool, corners: Array, uvs: Array, finish: float, half := 0.0, tone := 1.0) -> void:
	var normal: Vector3 = (corners[1] - corners[0]).cross(corners[-1] - corners[0]).normalized()
	surface.set_normal(normal)
	surface.set_color(Color(tone, tone, tone))
	surface.set_uv2(Vector2(half, finish))
	for i in range(2, corners.size()):
		for k in [0, i, i - 1]:
			surface.set_uv(uvs[k])
			surface.add_vertex(corners[k])


# Height runs from 0 to 1; the outline is given from the wall's right to its left.
static func _bay(plan: Array) -> Mesh:
	var surface := _start()
	for i in 3:
		var a := Vector3(plan[i].x, 0, plan[i].y)
		var b := Vector3(plan[i + 1].x, 0, plan[i + 1].y)
		var half := a.distance_to(b) * 0.5
		var up := Vector3.UP
		_quad(surface, [b, a, a + up, b + up], [Vector2(-half, 0), Vector2(half, 0), Vector2(half, 1), Vector2(-half, 1)], WINDOWS, half)
	var top := []
	var bottom := []
	var flat := []
	for p: Vector2 in plan:
		top.append(Vector3(p.x, 1, p.y))
		bottom.push_front(Vector3(p.x, 0, p.y))
		flat.append(Vector2.ZERO)
	top.reverse()
	bottom.reverse()
	_quad(surface, top, flat, PLAIN, 0.0, 0.55)
	_quad(surface, bottom, flat, PLAIN, 0.0, 0.42)
	return _finish(surface)


# One metre of moulding with its top at zero.
static func _cornice() -> Mesh:
	var surface := _start()
	var profile := [Vector2(0.0, -0.95), Vector2(0.10, -0.95), Vector2(0.16, -0.34), Vector2(0.52, -0.26), Vector2(0.58, 0.0), Vector2(-0.25, 0.0)]
	for i in 5:
		var a: Vector2 = profile[i]
		var b: Vector2 = profile[i + 1]
		_quad(surface, [Vector3(-0.5, a.y, a.x), Vector3(0.5, a.y, a.x), Vector3(0.5, b.y, b.x), Vector3(-0.5, b.y, b.x)],
				[Vector2(-0.5, a.y), Vector2(0.5, a.y), Vector2(0.5, b.y), Vector2(-0.5, b.y)],
				BRACKETS if i == 1 else PLAIN, 0.0, 0.62 if i == 2 else 1.0)
	for side in [-0.5, 0.5]:
		var ends := []
		for p: Vector2 in profile:
			ends.append(Vector3(side, p.y, p.x))
		if side < 0.0:
			ends.reverse()
		ends.reverse()
		_quad(surface, ends, [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], PLAIN)
	return _finish(surface)


# A strip of clay tiles sloping out from the parapet, as in the Sunset.
static func _pent() -> Mesh:
	var surface := _start()
	var top := Vector3(0, 0.95, -0.35)
	var lip := Vector3(0, -0.15, 0.55)
	var length := top.distance_to(lip)
	var x := Vector3.RIGHT * 0.5
	_quad(surface, [lip - x, lip + x, top + x, top - x], [Vector2(-0.5, 0), Vector2(0.5, 0), Vector2(0.5, length), Vector2(-0.5, length)], TILES)
	var back := Vector3(0, 0, -0.35)
	_quad(surface, [top - x, top + x, back + x, back - x], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], PLAIN, 0.0, 0.7)
	var under := Vector3(0, -0.32, 0.0)
	_quad(surface, [under - x, under + x, lip + x, lip - x], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], PLAIN, 0.0, 0.4)
	for side in [-1.0, 1.0]:
		var corners := [top + x * side, lip + x * side, under + x * side, back + x * side]
		if side > 0.0:
			corners.reverse()
		_quad(surface, corners, [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], PLAIN, 0.0, 0.8)
	return _finish(surface)


# A steep front gable and the roof behind it, one unit in each direction.
static func _gable() -> Mesh:
	var surface := _start()
	var left := Vector3(-0.5, 0, 0)
	var right := Vector3(0.5, 0, 0)
	var peak := Vector3(0, 1, 0)
	var back := Vector3(0, 0, -1)
	_quad(surface, [left, right, peak], [Vector2(-0.5, 0), Vector2(0.5, 0), Vector2(0, 1)], FRONT)
	_quad(surface, [right, right + back, peak + back, peak], [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)], TILES, 1.0)
	_quad(surface, [left + back, left, peak, peak + back], [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)], TILES, 1.0)
	_quad(surface, [right + back, left + back, peak + back], [Vector2(-0.5, 0), Vector2(0.5, 0), Vector2(0, 1)], PLAIN, 0.0, 0.8)
	return _finish(surface)


static func _box(surface: SurfaceTool, center: Vector3, size: Vector3, tone := Color.WHITE) -> void:
	for normal: Vector3 in [Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD, Vector3.UP]:
		var up := Vector3.UP if normal != Vector3.UP else Vector3.FORWARD
		var right := up.cross(normal)
		var corners := []
		for at: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			corners.append(center + (normal + right * at.x + up * at.y) * size * 0.5)
		_face(surface, corners, tone)


static func _face(surface: SurfaceTool, corners: Array, tone: Color) -> void:
	surface.set_normal((corners[1] - corners[0]).cross(corners[-1] - corners[0]).normalized())
	surface.set_color(Color(tone.r, tone.g, tone.b))
	surface.set_uv2(Vector2.ZERO)
	surface.set_uv(Vector2.ZERO)
	for i in range(2, corners.size()):
		for k in [0, i, i - 1]:
			surface.add_vertex(corners[k])


static func _chimney() -> Mesh:
	var surface := _start()
	_box(surface, Vector3(0, 0.95, 0), Vector3(0.62, 1.9, 0.85))
	_box(surface, Vector3(0, 1.95, 0), Vector3(0.78, 0.14, 1.0), Color(0.6, 0.6, 0.6))
	for z in [-0.22, 0.22]:
		_box(surface, Vector3(0, 2.2, z), Vector3(0.22, 0.4, 0.22), Color(0.95, 0.62, 0.45))
	return _finish(surface)


static func _hut() -> Mesh:
	var surface := _start()
	_box(surface, Vector3(0, 1.3, 0), Vector3(2.4, 2.6, 3.4))
	_box(surface, Vector3(0, 2.66, 0), Vector3(2.7, 0.12, 3.7), Color(0.5, 0.52, 0.55))
	_box(surface, Vector3(0.2, 1.05, 1.72), Vector3(0.95, 2.05, 0.06), Color(0.3, 0.32, 0.36))
	return _finish(surface)


static func _plant() -> Mesh:
	var surface := _start()
	for unit in [[Vector3(-1.0, 1.0, -0.6), Vector3(1.9, 1.5, 2.5)], [Vector3(1.15, 0.75, 0.5), Vector3(1.6, 1.1, 1.8)]]:
		var center: Vector3 = unit[0]
		var size: Vector3 = unit[1]
		_box(surface, center, size)
		_box(surface, center + Vector3(0, size.y * 0.5 + 0.03, 0), Vector3(size.x * 0.62, 0.06, size.x * 0.62), Color(0.2, 0.2, 0.21))
		_box(surface, center + Vector3(0, 0, size.z * 0.5 + 0.02), Vector3(size.x * 0.8, size.y * 0.6, 0.05), Color(0.35, 0.35, 0.36))
	_box(surface, Vector3(0.1, 0.55, 1.75), Vector3(3.6, 0.42, 0.5), Color(0.8, 0.8, 0.82))
	return _finish(surface)


# Redwood staves on steel legs; steel is written relative to weathered wood.
static func _tank() -> Mesh:
	var surface := _start()
	var steel := Color(0.42, 0.62, 0.95)
	for x in [-1.25, 1.25]:
		for z in [-1.25, 1.25]:
			_box(surface, Vector3(x, 1.0, z), Vector3(0.2, 2.0, 0.2), steel)
	_box(surface, Vector3(0, 2.0, 0), Vector3(3.3, 0.22, 3.3), steel)
	for i in 12:
		var a := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 12)
		var b := Vector3.RIGHT.rotated(Vector3.UP, TAU * (i + 1) / 12)
		var tone := Color.WHITE * (0.86 + 0.28 * ((i * 5) % 4) / 3.0)
		_face(surface, [a * 1.85 + Vector3.UP * 2.1, b * 1.85 + Vector3.UP * 2.1, b * 1.76 + Vector3.UP * 5.6, a * 1.76 + Vector3.UP * 5.6], tone)
		_face(surface, [a * 2.0 + Vector3.UP * 5.5, b * 2.0 + Vector3.UP * 5.5, Vector3.UP * 6.7], Color(0.6, 0.74, 0.98))
	return _finish(surface)


# Four racks tilted towards the south light.
static func _solar() -> Mesh:
	var surface := _start()
	for i in 3:
		var z := (i - 1) * 1.15
		var low := 0.25
		var a := Vector3(-1.6, low, z + 0.48)
		var b := Vector3(1.6, low, z + 0.48)
		var c := Vector3(1.6, low + 0.42, z - 0.42)
		var d := Vector3(-1.6, low + 0.42, z - 0.42)
		_quad(surface, [a, b, c, d], [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)], 0.125)
		_quad(surface, [d, c, b, a], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], PLAIN, 0.0, 0.3)
	return _finish(surface)


static func mount(tile: Node3D, meshes: Array[Mesh], rows: Array[PackedFloat32Array], material: Material) -> void:
	for i in rows.size():
		if rows[i].is_empty():
			continue
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.use_colors = true
		batch.use_custom_data = true
		batch.mesh = meshes[i]
		batch.instance_count = rows[i].size() / 20
		batch.buffer = rows[i]
		var node := MultiMeshInstance3D.new()
		node.name = NAMES[i]
		node.multimesh = batch
		node.material_override = material
		node.set_meta("reach", REACH[i])
		node.set_meta("shadow", SHADOW[i])
		tile.add_child(node)
