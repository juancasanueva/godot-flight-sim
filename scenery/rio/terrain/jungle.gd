extends "res://scenery/region/trees.gd"
## Atlantic forest crowns, tall emergents and palms in place of the Bay's
## cypress, pine and eucalyptus. Each district's stand is split into plots
## with their own level of detail, so only the nearest crowns are modelled.

const KINDS := ["Canopy", "Emergent", "Palm"]
const PLOTS := 4
const NEAR := 420.0
const MIDDLE := 1050.0


func _init() -> void:
	_meshes.clear()
	for kind in 3:
		for level in 3:
			_meshes.append(_palm(level) if kind == 2 else _crown(level, kind == 1))


static func _foliage(surface: SurfaceTool) -> ArrayMesh:
	var foliage := ShaderMaterial.new()
	foliage.shader = preload("res://scenery/terrain/foliage.gdshader")
	foliage.set_shader_parameter("micro", Detail.MICRO)
	surface.set_material(foliage)
	return surface.commit()


static func _trunk(surface: SurfaceTool, top: float, width: float) -> void:
	var trunk := CylinderMesh.new()
	trunk.radial_segments = 4
	trunk.rings = 0
	trunk.cap_top = false
	trunk.cap_bottom = false
	trunk.bottom_radius = width
	trunk.top_radius = width * 0.6
	trunk.height = top + 0.25
	surface.append_from(trunk, 0, Transform3D(Basis.IDENTITY, Vector3(0, top * 0.5 - 0.125, 0)))


# Wide flat-topped crowns touch their neighbours. Emergents rise above
# them on a bare trunk.
static func _crown(level: int, emergent: bool) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var lobe := SphereMesh.new()
	lobe.radial_segments = [7, 6, 5][level]
	lobe.rings = [3, 2, 1][level]
	if level < 2:
		_trunk(surface, 0.62, 0.03)
	if level == 2:
		var size := Vector3(0.82, 0.52, 0.82) if emergent else Vector3(1.08, 0.72, 1.08)
		surface.append_from(lobe, 0, Transform3D(Basis.IDENTITY.scaled(size), Vector3(0, 0.72 if emergent else 0.52, 0)))
		return _foliage(surface)
	var count: int = [6, 3][level]
	for i in count:
		var axis := Basis(Vector3.UP, i * 2.4 + (0.7 if emergent else 0.0))
		var out := 0.0 if i == 0 else (0.22 if emergent else 0.29) + 0.05 * sin(i * 2.7)
		var size := Vector3(0.70, 0.44, 0.66) if i == 0 else Vector3(0.52, 0.34, 0.48) * (1.0 + 0.16 * sin(i * 4.1))
		if level == 1:
			size *= Vector3(1.22, 1.1, 1.22)
		var center := axis * Vector3(out, (0.80 if emergent else 0.68) - 0.55 * out + 0.05 * sin(i * 1.9), 0)
		surface.append_from(lobe, 0, Transform3D(axis.scaled_local(size), center))
	return _foliage(surface)


# Drooping fronds are drawn from both sides; there is no solid crown.
static func _palm(level: int) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	_trunk(surface, 0.84, 0.024)
	var fronds: int = [11, 8, 5][level]
	var steps: int = [3, 2, 1][level]
	for i in fronds:
		var axis := Basis(Vector3.UP, i * TAU / fronds + 0.3 * sin(i * 5.0))
		var lift := 0.10 + 0.07 * sin(i * 2.3)
		var ribs := PackedVector3Array()
		for step in steps + 1:
			var t := float(step) / steps
			ribs.append(Vector3(0.03 + 0.50 * t, 0.84 + lift * sin(t * 2.2) - 0.16 * t * t, 0))
		for step in steps:
			var wide := 0.085 * (1.0 - 0.55 * float(step) / steps) * (1.5 if level == 2 else 1.0)
			var tip := 0.02 if step == steps - 1 else wide * 0.85
			var quad := [ribs[step] + Vector3(0, -0.02, wide), ribs[step] + Vector3(0, -0.02, -wide),
				ribs[step + 1] + Vector3(0, -0.02, -tip), ribs[step + 1] + Vector3(0, -0.02, tip)]
			for face in [[0, 1, 2, 0, 2, 3], [0, 2, 1, 0, 3, 2]]:
				for corner in face:
					surface.set_normal(axis * Vector3(0.35, 0.94, 0))
					surface.add_vertex(axis * quad[corner])
	return _foliage(surface)


func mount(parent: Node3D, stands: Array) -> void:
	var side := 1.0
	for data: PackedFloat32Array in stands:
		for i in range(0, data.size(), 16):
			side = maxf(side, maxf(data[i + 3], data[i + 11]))
	for species in 3:
		var plots: Array[PackedFloat32Array] = []
		plots.resize(PLOTS * PLOTS)
		var data: PackedFloat32Array = stands[species]
		for i in range(0, data.size(), 16):
			var x := clampi(int(data[i + 3] / side * PLOTS), 0, PLOTS - 1)
			var y := clampi(int(data[i + 11] / side * PLOTS), 0, PLOTS - 1)
			plots[y * PLOTS + x].append_array(data.slice(i, i + 16))
		for index in plots.size():
			if plots[index].is_empty():
				continue
			var mesh := MultiMesh.new()
			mesh.transform_format = MultiMesh.TRANSFORM_3D
			mesh.use_colors = true
			mesh.mesh = _meshes[species * 3 + 2]
			mesh.instance_count = plots[index].size() >> 4
			mesh.buffer = plots[index]
			var batch := MultiMeshInstance3D.new()
			batch.name = "%s_%d" % [KINDS[species], index]
			batch.multimesh = mesh
			batch.set_meta("species", species)
			batch.set_meta("plot", Vector3((index % PLOTS + 0.5) * side / PLOTS, plots[index][7],
					(index / PLOTS + 0.5) * side / PLOTS))
			batch.set_meta("reach", side / PLOTS * 0.6)
			parent.add_child(batch)


func detail(parent: Node3D, distance: float) -> void:
	var camera := parent.get_viewport().get_camera_3d() if parent.is_inside_tree() else null
	var eye := parent.to_local(camera.global_position) if camera else Vector3.ZERO
	for batch in parent.get_children():
		var range_m := distance
		if camera:
			range_m = maxf(distance, eye.distance_to(batch.get_meta("plot")) - batch.get_meta("reach"))
		var level := 0 if range_m < NEAR else (1 if range_m < MIDDLE else 2)
		var fraction := 1.0 - 0.55 * smoothstep(1400.0, 3600.0, range_m)
		batch.multimesh.visible_instance_count = ceili(batch.multimesh.instance_count * fraction)
		var index: int = batch.get_meta("species") * 3 + level
		if batch.multimesh.mesh != _meshes[index]:
			batch.multimesh.mesh = _meshes[index]
		batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if level == 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
