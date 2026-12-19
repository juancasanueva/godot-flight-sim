extends RefCounted
## Indexed shells in 1 km cells. Two vertices per corner: the shader derives
## flat normals from the rendered triangles, so adjacent faces can share them.

const FOOTPRINTS := preload("res://scenery/buildings/sf.res")
const Blocks := preload("res://scenery/buildings/districts/blocks.gd")
const Landmarks := preload("res://scenery/buildings/landmarks.gd")
const PAINT := [
	Color(0.54, 0.48, 0.42), Color(0.45, 0.40, 0.35), Color(0.62, 0.57, 0.49),
	Color(0.54, 0.55, 0.53), Color(0.37, 0.39, 0.41), Color(0.39, 0.29, 0.23),
]


static func build(bay: Node3D) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = preload("res://scenery/facades.gdshader")
	var cells := {}
	var blocks := Blocks.new()
	var data: PackedVector2Array = FOOTPRINTS.get_meta("footprints")
	var i := 0
	while i < data.size():
		var count := int(data[i].x)
		var height := data[i].y
		var outline := data.slice(i + 1, i + 1 + count)
		i += 1 + count
		if outline[0] in Landmarks.REPLACED:
			continue
		var center := Vector2.ZERO
		for point in outline:
			center += point
		center /= count
		var ground: float = bay.height_at(center.x, center.y)
		var key := Vector2i((center / 1000).floor())
		if not cells.has(key):
			cells[key] = Patch.new()
		var patch: Patch = cells[key]
		var seed_value := hash(center) % 10000
		var paint: Color = PAINT[seed_value % PAINT.size()]
		paint.a = 0.04 + seed_value * 0.00009
		if count == 4 and height > 9 and height < 32 and patch.courtyard(outline, center, ground, height, paint):
			continue
		if height < 34:
			paint = blocks.residence(outline, center, ground, height, seed_value, paint)
		# 555 California: fluted bronze walls, with a second tier over the offices.
		if height > 218 and center.distance_to(Vector2(6555, 3094)) < 45:
			paint = Color(0.27, 0.145, 0.075, 0.46)
			var crown := patch.rectangle(Vector2(6555, 3094), Vector2(26, 13), -0.16)
			patch.extrude(crown, ground + height, 17.0, paint, crown, 0.15)
			patch.rooftop(crown, ground + height + 17, paint, blocks)
		patch.extrude(outline, ground, height, paint)
		if height > 35 and height < 218:
			patch.rooftop(outline, ground + height, paint, blocks)
	for patch: Patch in cells.values():
		patch.install(bay, material)
	var landmarks := Patch.new()
	landmarks.skyline(bay)
	landmarks.install(bay, material)
	var transmitter := Patch.new()
	transmitter.sutro(bay)
	transmitter.install(bay, material)
	var sites := Landmarks.new()
	sites.palace(bay, Patch.new(), material)
	sites.park(bay, Patch.new(), material)
	blocks.install(bay)
	return material


class Patch:
	var vertices := PackedVector3Array()
	var colors := PackedColorArray()
	var levels := PackedVector2Array()
	var indices := PackedInt32Array()
	var obstacles: Array = []
	var tallest := 0.0
	var courts := 0

	func courtyard(ring: PackedVector2Array, center: Vector2, ground: float, h: float, paint: Color) -> bool:
		# Only carve broad, nearly rectangular apartment blocks.
		for i in 4:
			var edge := ring[i] - ring[i-1]
			if edge.length() < 33 or edge.length() > 84:
				return false
			if absf(edge.normalized().dot(ring[i].direction_to(ring[(i+1)%4]))) > 0.08:
				return false
		courts += 1
		for i in 4:
			var a := ring[i-1]
			var b := ring[i]
			var wing := PackedVector2Array([a, b, b.lerp(center, 0.54), a.lerp(center, 0.54)])
			extrude(wing, ground, h, paint)
			var rail := PackedVector2Array([a, b, b.lerp(center, 0.04), a.lerp(center, 0.04)])
			extrude(rail, ground+h, 0.95, Color(0.65,0.61,0.53,0), rail, 0)
			var axis := (b-a).angle()
			var plant := rectangle(((a+b)*0.5).lerp(center, 0.27), Vector2(4,1.9), axis)
			extrude(plant, ground+h, 2.2, Color(0.21,0.25,0.28,0), plant, 0)
		return true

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

	func rooftop(ring: PackedVector2Array, y: float, paint: Color, blocks: Blocks) -> void:
		# Place mechanical penthouses inside the footprint, including concave roofs.
		var bounds := Rect2(ring[0], Vector2.ZERO)
		for p in ring:
			bounds = bounds.expand(p)
		var center := bounds.get_center()
		var radius := 14.0
		for i in ring.size():
			var foot := Geometry2D.get_closest_point_to_segment(center, ring[i - 1], ring[i])
			radius = minf(radius, center.distance_to(foot))
		if radius < 4 or not Geometry2D.is_point_in_polygon(center, ring):
			return
		var angle := (ring[1] - ring[0]).angle()
		var plant := center + Vector2(0, -radius * 0.21).rotated(angle)
		var half_size := Vector2(0.49 + 0.24 * paint.a, 0.37) * radius
		var box := rectangle(plant, half_size, angle)
		var penthouse := Color(0.26, 0.26, 0.24, 0.0)
		extrude(box, y, 2.5 + paint.a * 5.0, penthouse, box, 0.25)
		blocks.plant(plant, y + 2.5 + paint.a * 5.0, angle, radius, paint.a)
		var metal := Color(0.12, 0.13, 0.14, 0.0)
		for i in 3:
			var offset := Vector2((i - 1) * 0.36, 0.48) * radius
			var unit := center + offset.rotated(angle)
			var vent := rectangle(unit, Vector2(0.14, 0.23) * radius, angle)
			extrude(vent, y, 1.7, metal, vent, 0.25)
			blocks.condenser(unit, y + 1.7, angle, radius)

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
		if courts:
			batch.set_meta("courts", courts)
		batch.set_meta("prisms", obstacles)
		bay.add_child(batch)
