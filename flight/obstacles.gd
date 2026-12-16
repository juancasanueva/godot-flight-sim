extends RefCounted

# A spatial index avoids creating a physics body per building.
const CELL := 128.0
var blocks := {}

func _cell(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / CELL), floori(p.z / CELL))

func _insert(box: AABB) -> void:
	var start := _cell(box.position)
	var end := _cell(box.end)
	for x in range(start.x, end.x+1):
		for z in range(start.y, end.y+1):
			var key := Vector2i(x,z)
			if not blocks.has(key):
				blocks[key] = []
			blocks[key].append(box)

func build(bay: Node3D) -> void:
	for child in bay.get_children():
		if child is MultiMeshInstance3D and child.multimesh.mesh is BoxMesh:
			var batch: MultiMesh = child.multimesh
			var box := batch.mesh.get_aabb()
			for i in batch.instance_count:
				var transform: Transform3D = child.transform * batch.get_instance_transform(i)
				_insert((transform * box).grow(1.5))
		elif child is MeshInstance3D and child.mesh is CylinderMesh:
			_insert((child.transform * child.get_aabb()).grow(1.5))

func contact(p: Vector3, bridge: Node3D) -> bool:
	var local := bridge.to_local(p)
	if absf(local.x) < 17 and local.z > -1400 and local.z < 1700:
		if local.y > 62 and local.y < 76:
			return true
	if absf(absf(local.z)-640) < 8 and absf(local.x) < 22 and local.y < 229:
		if absf(local.x) > 10 or local.y < 21:
			return true
		for bar in [28,58,98,133,164,191,215]:
			if absf(local.y-bar) < 5:
				return true
	for box: AABB in blocks.get(_cell(p), []):
		if box.has_point(p):
			return true
	return false
