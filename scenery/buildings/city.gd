extends RefCounted
## Hand-made towers and monuments over the survey (see scenery/sf/city). Two
## vertices per corner: the shader derives flat normals from the triangles.

const Blocks := preload("res://scenery/buildings/districts/blocks.gd")
const Landmarks := preload("res://scenery/buildings/landmarks.gd")

static func build(bay: Node3D) -> void:
	var material := ShaderMaterial.new()
	material.shader = preload("res://scenery/facades.gdshader")
	bay.models = material
	var landmarks := Patch.new()
	landmarks.skyline(bay)
	landmarks.install(bay, material)
	var transmitter := Patch.new()
	transmitter.sutro(bay)
	transmitter.install(bay, material)
	var sites := Landmarks.new()
	sites.palace(bay, Patch.new(), material)
	sites.park(bay, Patch.new(), material)
	Blocks.new().install(bay)


class Patch:
	var vertices := PackedVector3Array()
	var colors := PackedColorArray()
	var levels := PackedVector2Array()
	var indices := PackedInt32Array()
	var obstacles: Array = []
	var tallest := 0.0

	func extrude(ring: PackedVector2Array, base: float, height: float, paint: Color,
			top := PackedVector2Array(), skirt := 8.0) -> void:
		if top.is_empty():
			top = ring
		# Triangulate in local metres. At city-scale coordinates, rounding in
		# the signed-area calculation can erase small polygons like the spire.
		var cap := Geometry2D.triangulate_polygon(Transform2D(0.0, -top[0]) * top)
		if cap.is_empty():
			return
		var start := vertices.size()
		for i in ring.size():
			var a := start + 2 * i
			var b := start + 2 * ((i + 1) % ring.size())
			vertices.append(Vector3(ring[i].x, base - skirt, ring[i].y))
			vertices.append(Vector3(top[i].x, base + height, top[i].y))
			levels.append(Vector2(-skirt, height))
			levels.append(Vector2(height, height))
			colors.append(paint)
			colors.append(paint)
			indices.append_array(PackedInt32Array([a, b, a + 1, b, b + 1, a + 1]))
		for index in cap:
			indices.append(start + 2 * index + 1)
		tallest = maxf(tallest, height)
		var prism := [ring, base - skirt, base + height]
		if ring != top:
			prism.append(top)
		obstacles.append(prism)

	func rectangle(center: Vector2, size: Vector2, angle: float) -> PackedVector2Array:
		var result := PackedVector2Array()
		for corner in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			result.append(center + (size * corner).rotated(angle))
		return result

	func skyline(bay: Node3D) -> void:
		# Salesforce Tower: rounded corners, tapered curtain wall and silver crown.
		var sf := Vector2(7157, 3362)
		var base: float = bay.height_at(sf.x, sf.y)
		var glass := Color(0.32, 0.44, 0.53, 1.0)
		var silver := Color(0.52, 0.59, 0.65, 0.98)
		var previous := PackedVector2Array()
		var y := 0.0
		for section in [Vector2(0, 29), Vector2(140, 28), Vector2(225, 26),
				Vector2(288, 23), Vector2(317, 21), Vector2(326, 20)]:
			var rim := PackedVector2Array()
			for i in 40:
				var p := Vector2.from_angle(i * TAU / 40.0)
				var curve := Vector2(pow(absf(p.x), 0.72), pow(absf(p.y), 0.72))
				rim.append(sf + (p.sign() * curve * section.y).rotated(PI / 4))
			if not previous.is_empty():
				extrude(previous, base + y, section.x - y, glass if y < 288 else silver,
					rim, 5.0 if y == 0 else 0.0)
			previous = rim
			y = section.x
		# Transamerica Pyramid: receding planes, elevator wings and quartz spire.
		var pyramid := Vector2(6641, 2749)
		base = bay.height_at(pyramid.x, pyramid.y)
		var ivory := Color(0.84, 0.80, 0.72, 0.01)
		var lip := rectangle(pyramid, Vector2.ONE * 29, -0.16)
		var neck := rectangle(pyramid, Vector2.ONE * 6.3, -0.16)
		var point := rectangle(pyramid, Vector2.ONE * 0.3, -0.16)
		extrude(lip, base, 205, ivory, neck, 4)
		extrude(neck, base + 205, 55, Color(0.66, 0.61, 0.55, 0), point, 0)
		for side in [-1, 1]:
			var wing := pyramid + Vector2(12 * side, 0).rotated(-0.16)
			var box := rectangle(wing, Vector2(3.0, 5.5), -0.16)
			extrude(box, base + 100, 91, ivory, box, 0.0)

	func sutro(bay: Node3D) -> void:
		var center := Vector2(2238, 7194)
		var base: float = bay.height_at(center.x, center.y)
		var white := Color(0.88, 0.87, 0.82, 0.0)
		var red := Color(0.71, 0.063, 0.033, 0.0)
		var radii := [31, 26, 21, 17, 15, 17, 26, 26]
		for level in 7:
			var paint := red if level % 2 == 0 else white
			var y := base + level * 30
			for i in 3:
				var axis := Vector2.from_angle(PI + i * TAU / 3)
				var a: Vector2 = center + axis * radii[level]
				var b: Vector2 = center + axis * radii[level + 1]
				var c: Vector2 = center + axis.rotated(TAU / 3) * radii[level + 1]
				var foot := rectangle(a, Vector2.ONE * 1.4, 0.0)
				var head := rectangle(b, Vector2.ONE * 1.4, 0.0)
				extrude(foot, y, 30, paint, head, 5 if level == 0 else 0)
				var rail := rectangle((b + c) / 2, Vector2(b.distance_to(c) / 2, 1.0),
						(c - b).angle())
				extrude(rail, y + 29, 1.8, paint, rail, 0)
				var brace := rectangle(a, Vector2.ONE * 0.55, 0)
				extrude(brace, y, 30, paint, rectangle(c, Vector2.ONE * 0.55, 0), 0)
				if level == 6:
					for j in 5:
						var mast := rectangle(b, Vector2.ONE * (1.2 - j * 0.19), 0)
						extrude(mast, y + 30 + 15 * j, 15, white if j % 2 == 0 else red, mast, 0)
		tallest = 285

	func install(bay: Node3D, material: ShaderMaterial, site := "") -> void:
		if vertices.is_empty():
			return
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = vertices
		arrays[Mesh.ARRAY_COLOR] = colors
		arrays[Mesh.ARRAY_TEX_UV] = levels
		arrays[Mesh.ARRAY_INDEX] = indices
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var batch := MeshInstance3D.new()
		batch.mesh = mesh
		batch.material_override = material
		batch.visibility_range_end = 20000 if tallest > 45 else 6500
		if site:
			batch.name = site
			batch.visibility_range_end = 11000
		bay.register_scenery(batch)
		batch.set_meta("prisms", obstacles)
		bay.add_child(batch)
