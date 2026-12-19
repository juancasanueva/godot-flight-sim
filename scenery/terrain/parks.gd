extends RefCounted
## Site coordinates in pixels of the Presidio aerial, including Golden Gate Park.

const PINS := [
	Vector2(2201, 1216), Vector2(2222, 1346), Vector2(2331, 1159), Vector2(2391, 1164),
	Vector2(2519, 1202), Vector2(2538, 1263), Vector2(2587, 1268), Vector2(2759, 1413),
	Vector2(2706, 1436), Vector2(2531, 1450), Vector2(2338, 1498), Vector2(2433, 1369),
	Vector2(2395, 1313), Vector2(825, 1615), Vector2(718, 1722), Vector2(844, 1653),
	Vector2(961, 1660), Vector2(1154, 1644), Vector2(1087, 1704), Vector2(962, 1750),
	Vector2(1105, 1795), Vector2(601, 2666), Vector2(672, 2715), Vector2(627, 2734),
	Vector2(709, 2691), Vector2(726, 2643), Vector2(757, 2717), Vector2(636, 2762),
	Vector2(691, 2734),
]


static func _position(bay: Node3D, pixel: Vector2) -> Vector3:
	var p: Vector2 = (Vector2(16, 42) + pixel / 256.0) * (bay.SPAN / 80.0) - bay.ORIGIN
	return Vector3(p.x, bay.height_at(p.x, p.y), p.y)


func build(bay: Node3D) -> void:
	bay.ground.set_shader_parameter("turf", preload("res://scenery/terrain/turf.png"))
	var poses: Array[Transform3D] = []
	var colors := PackedColorArray()
	for site in PINS:
		poses.append(Transform3D(Basis.IDENTITY, _position(bay, site)))
		colors.append(Color.WHITE_SMOKE)
	for flag in [false, true]:
		var box := BoxMesh.new()
		box.size = Vector3(0.94, 0.51, 0.07) if flag else Vector3(0.065, 3.8, 0.065)
		var batch: MultiMeshInstance3D = bay._scatter(box, poses, colors, 1900)
		batch.position = Vector3(0.47, 2.45, 0) if flag else Vector3(0, 0.8, 0)
		batch.name = "Flag" if flag else "Pin"
		var fabric := StandardMaterial3D.new()
		fabric.albedo_color = Color("e83924") if flag else Color.WHITE
		batch.material_override = fabric
	_mill(bay, "Dutch", Vector2(465, 2551), 0.86)
	_mill(bay, "Murphy", Vector2(500, 2898), 1.0)


func _mill(bay: Node3D, label: String, pixel: Vector2, scale: float) -> void:
	var mill := MeshInstance3D.new()
	mill.name = label
	bay.add_child(mill)
	mill.position = _position(bay, pixel)
	mill.scale = Vector3.ONE * scale
	mill.visibility_range_end = 5100
	bay.register_scenery(mill)
	var mesh := ArrayMesh.new()
	mill.mesh = mesh
	# Octagonal shingle siding, balcony, flared cap and four lattice sails.
	for layer in 3:
		var surface := SurfaceTool.new()
		surface.begin(Mesh.PRIMITIVE_TRIANGLES)
		if layer != 2:
			var body := CylinderMesh.new()
			body.radial_segments = 8
			body.bottom_radius = 8.2 if layer == 0 else 5.2
			body.top_radius = 4.1 if layer == 0 else 0.6
			body.height = 26 if layer == 0 else 4.2
			surface.append_from(body, 0, Transform3D(Basis.IDENTITY, Vector3.UP * (10 if layer == 0 else 25)))
		else:
			var deck := CylinderMesh.new()
			deck.radial_segments = 8
			deck.bottom_radius = 8.6
			deck.top_radius = 8.6
			deck.height = 0.85
			surface.append_from(deck, 0, Transform3D(Basis.IDENTITY, Vector3.UP * 8))
		for i in 4:
			var axis := Basis(Vector3.RIGHT, i * PI / 2 + (0.45 if label == "Dutch" else 0.98))
			var hub := Vector3(-6, 21, 0)
			if layer == 1:
				_box(surface, axis, hub, Vector3(0, 10, 0), Vector3(0.48, 20, 0.53))
				_box(surface, axis, hub, Vector3(0, 12, 2.9), Vector3(0.2, 16, 0.2))
			elif layer == 2:
				for rung in 17:
					_box(surface, axis, hub, Vector3(0, 4 + rung, 1.43), Vector3(0.16, 0.18, 3.4))
		var paint := StandardMaterial3D.new()
		paint.albedo_color = [Color("86634a"), Color("352f2d"), Color("ecdfbf")][layer]
		surface.set_material(paint)
		surface.commit(mesh)


func _box(surface: SurfaceTool, axes: Basis, hub: Vector3, offset: Vector3, size: Vector3) -> void:
	var box := BoxMesh.new()
	box.size = size
	surface.append_from(box, 0, Transform3D(axes, hub + axes * offset))
