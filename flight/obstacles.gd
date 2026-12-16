extends RefCounted

# A spatial index avoids creating a physics body per building.
const CELL := 128.0
var blocks := {}

func _cell(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / CELL), floori(p.z / CELL))

func _insert(box: AABB, shape: Array) -> void:
	var start := _cell(box.position)
	var end := _cell(box.end)
	for x in range(start.x, end.x+1):
		for z in range(start.y, end.y+1):
			var key := Vector2i(x,z)
			if not blocks.has(key):
				blocks[key] = []
			blocks[key].append([box, shape])

func build(bay: Node3D) -> void:
	for child in bay.get_children():
		for prism in child.get_meta("prisms", []):
			var outline: PackedVector2Array = prism[0]
			var box := AABB(Vector3(outline[0].x, prism[1], outline[0].y), Vector3.ZERO)
			for vertex in outline:
				box = box.expand(Vector3(vertex.x, prism[2], vertex.y))
			if prism.size() == 4:
				for vertex in prism[3]:
					box = box.expand(Vector3(vertex.x, prism[2], vertex.y))
			_insert(box.grow(1.5), prism)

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
	for entry in blocks.get(_cell(p), []):
		if not entry[0].has_point(p):
			continue
		var prism: Array = entry[1]
		var outline: PackedVector2Array = prism[0]
		# Sloping walls: intersect the shell at the aircraft's height.
		if prism.size() == 4:
			outline = outline.duplicate()
			var fraction := clampf(inverse_lerp(prism[1], prism[2], p.y), 0.0, 1.0)
			for i in outline.size():
				outline[i] = outline[i].lerp(prism[3][i], fraction)
		if Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), outline):
			return true
	return false
