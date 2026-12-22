extends RefCounted
## One stack: a rendered brick slab carrying a row of clay pots.

const LENGTH := 2.6
const REACH := 1500.0


static func model() -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_color(Color(0.33, 0.285, 0.225))
	_box(surface, Vector3(0, 0.35, 0), Vector3(LENGTH, 2.5, 0.52))
	surface.set_color(Color(0.40, 0.355, 0.29))
	_box(surface, Vector3(0, 1.66, 0), Vector3(LENGTH + 0.18, 0.13, 0.70))
	surface.set_color(Color(0.36, 0.135, 0.070))
	for i in 5:
		_box(surface, Vector3((i - 2) * 0.48, 2.0 + 0.09 * (i * 3 % 2), 0), Vector3(0.23, 0.62, 0.23))
	var mesh := surface.commit()
	var finish := StandardMaterial3D.new()
	finish.vertex_color_use_as_albedo = true
	finish.roughness = 0.92
	mesh.surface_set_material(0, finish)
	return mesh


# Open underneath: stacks always stand on a wall.
static func _box(surface: SurfaceTool, center: Vector3, size: Vector3) -> void:
	for normal in [Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD, Vector3.UP]:
		var up: Vector3 = Vector3.UP if normal != Vector3.UP else Vector3.BACK
		var right: Vector3 = up.cross(normal)
		surface.set_normal(normal)
		var corners := []
		for at in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			corners.append(center + (normal + right * at.x + up * at.y) * size * 0.5)
		for i in [0, 1, 2, 0, 2, 3]:
			surface.add_vertex(corners[i])


static func mount(tile: Node3D, mesh: Mesh, rows: PackedFloat32Array) -> void:
	if rows.is_empty():
		return
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.mesh = mesh
	batch.instance_count = rows.size() >> 4
	batch.buffer = rows
	var node := MultiMeshInstance3D.new()
	node.name = "Chimneys"
	node.multimesh = batch
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tile.add_child(node)
