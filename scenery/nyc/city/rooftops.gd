extends RefCounted
## What stands on New York roofs: cedar water tanks on steel legs, stair
## bulkheads, and cooling plant with its fans.

const Boxes := preload("res://scenery/paris/terrain/chimneys.gd")
const NAMES := ["Tanks", "Bulkheads", "Plant"]
const RADIUS := [2.1, 1.9, 2.3] # Clearance needed on the roof, metres.
const REACH := [2300.0, 1500.0, 1300.0]
enum { TANK, HUT, PLANT }


static func models() -> Array[ArrayMesh]:
	return [_tank(), _hut(), _plant()]


static func _start() -> SurfaceTool:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	return surface


static func _finish(surface: SurfaceTool, metal := 0.0) -> ArrayMesh:
	var mesh := surface.commit()
	var finish := StandardMaterial3D.new()
	finish.vertex_color_use_as_albedo = true
	finish.roughness = 0.88 - 0.4 * metal
	finish.metallic = metal
	mesh.surface_set_material(0, finish)
	return mesh


# Vertex colours multiply the colour of the instance, so steel is written
# relative to weathered cedar.
static func _tank() -> ArrayMesh:
	var surface := _start()
	surface.set_color(Color(0.42, 0.62, 0.95))
	for x in [-1.25, 1.25]:
		for z in [-1.25, 1.25]:
			Boxes._box(surface, Vector3(x, 1.3, z), Vector3(0.2, 2.6, 0.2))
	Boxes._box(surface, Vector3(0, 1.35, 0), Vector3(2.7, 0.14, 0.14))
	Boxes._box(surface, Vector3(0, 1.35, 0), Vector3(0.14, 0.14, 2.7))
	Boxes._box(surface, Vector3(0, 2.62, 0), Vector3(3.3, 0.22, 3.3))
	var sides := 12
	for i in sides:
		var a := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / sides)
		var b := Vector3.RIGHT.rotated(Vector3.UP, TAU * (i + 1) / sides)
		surface.set_color(Color.WHITE * (0.86 + 0.28 * ((i * 5) % 4) / 3.0))
		_face(surface, [a * 1.85 + Vector3.UP * 2.73, b * 1.85 + Vector3.UP * 2.73,
				b * 1.76 + Vector3.UP * 6.5, a * 1.76 + Vector3.UP * 6.5], (a + b).normalized())
		surface.set_color(Color(0.60, 0.74, 0.98))
		_face(surface, [a * 2.02 + Vector3.UP * 6.42, b * 2.02 + Vector3.UP * 6.42,
				Vector3.UP * 7.75], ((a + b).normalized() + Vector3.UP * 1.45).normalized())
	return _finish(surface)


static func _hut() -> ArrayMesh:
	var surface := _start()
	surface.set_color(Color.WHITE)
	Boxes._box(surface, Vector3(0, 1.35, 0), Vector3(2.5, 2.7, 3.6))
	surface.set_color(Color(0.45, 0.5, 0.55))
	Boxes._box(surface, Vector3(0, 2.76, 0), Vector3(2.8, 0.14, 3.9))
	surface.set_color(Color(0.30, 0.32, 0.36))
	Boxes._box(surface, Vector3(0.2, 1.05, 1.82), Vector3(0.95, 2.05, 0.06))
	return _finish(surface)


static func _plant() -> ArrayMesh:
	var surface := _start()
	for unit in [[Vector3(-1.0, 1.0, -0.6), Vector3(1.9, 1.5, 2.5)], [Vector3(1.15, 0.75, 0.5), Vector3(1.6, 1.1, 1.8)]]:
		var center: Vector3 = unit[0]
		var size: Vector3 = unit[1]
		surface.set_color(Color.WHITE)
		Boxes._box(surface, center, size)
		surface.set_color(Color(0.20, 0.20, 0.21))
		Boxes._box(surface, center + Vector3(0, size.y * 0.5 + 0.03, 0), Vector3(size.x * 0.62, 0.06, size.x * 0.62))
		Boxes._box(surface, center + Vector3(0, 0, size.z * 0.5 + 0.02), Vector3(size.x * 0.8, size.y * 0.6, 0.05))
	surface.set_color(Color(0.8, 0.8, 0.82))
	Boxes._box(surface, Vector3(0.1, 0.55, 1.75), Vector3(3.6, 0.42, 0.5))
	return _finish(surface, 0.25)


static func _face(surface: SurfaceTool, corners: Array, normal: Vector3) -> void:
	surface.set_normal(normal)
	for i in range(2, corners.size()):
		# Clockwise seen from outside.
		for k in [0, i - 1, i]:
			surface.add_vertex(corners[k])


static func mount(tile: Node3D, meshes: Array[ArrayMesh], rows: Array[PackedFloat32Array]) -> void:
	for i in rows.size():
		if rows[i].is_empty():
			continue
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.use_colors = true
		batch.mesh = meshes[i]
		batch.instance_count = rows[i].size() >> 4
		batch.buffer = rows[i]
		var node := MultiMeshInstance3D.new()
		node.name = NAMES[i]
		node.multimesh = batch
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		tile.add_child(node)
