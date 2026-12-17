extends RefCounted
## The Tomcat's wing roots overlap the fixed gloves. Follow connected
## triangles, not a span cutoff, so the two skins can slide past one another.

const PIVOT := Vector3(2.8, .6, 1.8)
var panels: Array[MeshInstance3D] = []


func fit(jet: Node3D) -> void:
	for part in ["TomcatBody", "TomcatDeck", "TomcatLights"]:
		var source := jet.get_node_or_null(part) as MeshInstance3D
		if source:
			_split(source)


func _split(source: MeshInstance3D) -> void:
	var fixed := ArrayMesh.new()
	var halves := [ArrayMesh.new(), ArrayMesh.new()]
	var overrides: Array[Material] = []
	for i in source.mesh.get_surface_count():
		var arrays := source.mesh.surface_get_arrays(i)
		var material := source.mesh.surface_get_material(i)
		overrides.append(source.get_surface_override_material(i))
		if source.name != "TomcatDeck" or material.resource_name in ["misc_b.0", "misc_b.1"]:
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			var moving := _wing_vertices(points, indices)
			var sets := [PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]
			for j in range(0, indices.size(), 3):
				var side := moving[indices[j]]
				sets[side].append(indices[j])
				sets[side].append(indices[j+1])
				sets[side].append(indices[j+2])
			for h in 2:
				if not sets[h+1].is_empty():
					arrays[Mesh.ARRAY_INDEX] = sets[h+1]
					_append(halves[h], arrays, source.get_active_material(i))
			arrays[Mesh.ARRAY_INDEX] = sets[0]
		_append(fixed, arrays, material)
	source.mesh = fixed
	for i in overrides.size():
		source.set_surface_override_material(i, overrides[i])
	for h in 2:
		if halves[h].get_surface_count() == 0:
			continue
		var panel := MeshInstance3D.new()
		panel.mesh = halves[h]
		panel.name = "PortWing" if h == 0 else "StarboardWing"
		source.add_child(panel)
		panels.append(panel)


func _append(mesh: ArrayMesh, arrays: Array, material: Material) -> void:
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.surface_set_material(mesh.get_surface_count()-1, material)


# Weld UV seams only for connectivity. The exported normals and UVs remain intact.
func _wing_vertices(points: PackedVector3Array, indices: PackedInt32Array) -> PackedByteArray:
	var side := PackedByteArray()
	side.resize(points.size())
	var neighbors := {}
	var pending: Array[int] = []
	var weld := {}
	for i in points.size():
		var p := points[i]
		if absf(p.x) < 2.25 or p.y < .43 or p.y > .83 or p.z < .8 or p.z > 4.3:
			continue
		var key := Vector3i((p * 1000).round())
		var group: Array = weld.get_or_add(key, [])
		group.append(i)
		neighbors[i] = group
		if absf(p.x) > 3.4:
			pending.append(i)
	for j in range(0, indices.size(), 3):
		var a := indices[j]
		var b := indices[j+1]
		var c := indices[j+2]
		if neighbors.has(a) and neighbors.has(b) and neighbors.has(c):
			neighbors[a].append(b)
			neighbors[b].append(c)
			neighbors[c].append(a)
	while not pending.is_empty():
		var i: int = pending.pop_back()
		if side[i] == 0:
			side[i] = 1 if points[i].x < 0 else 2
			for other in neighbors[i]:
				if side[other] == 0:
					pending.append(other)
	return side


func pose(angle: float) -> void:
	for panel in panels:
		var side := -1 if panel.name == "PortWing" else 1
		panel.transform = hinge(side, angle)


static func hinge(side: int, angle: float) -> Transform3D:
	var pivot := PIVOT * Vector3(side, 1, 1)
	var turn := Basis(Vector3.DOWN, side * angle)
	return Transform3D(turn, pivot - turn * pivot)
