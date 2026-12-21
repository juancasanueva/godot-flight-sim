extends RefCounted
## Worker builds CPU arrays only. Each mounted fleet owns its own route atlas.

const RoadSurface := preload("res://scenery/relief/road_surface.gd")
const SAMPLES := 17
const TRAFFIC_REACH := 3300.0
const SOURCE := preload("res://scenery/region/roads.res")
var _cells: Dictionary = SOURCE.get_meta("cells")
var _airfields := preload("res://scenery/airport/airfield_ground.gd").new()
var _car := preload("res://scenery/harbor/models.gd").new().car()
var _bay: Node3D
var _asphalt := RoadSurface.new()
var _elapsed := 0.0
var _night := 0.0
signal clock(elapsed: float, night: float)


class Batch:
	var points := PackedVector3Array()
	var uv := PackedVector2Array()
	var lift := PackedFloat32Array() # Same strip offset for the shader, caps and route alpha.
	var widths := PackedVector2Array()
	var indices := PackedInt32Array()
	var rows := PackedColorArray()
	var cars := PackedColorArray()


class Joint:
	var arms := 0
	var width := 0.0
	var axis := Vector2.ZERO
	var capped := false

	func add(inward: Vector2, half_width: float) -> void:
		arms += 1
		if arms == 1:
			axis = inward
		elif arms == 2 and width == half_width and axis.dot(inward) < -0.5:
			# A gentle continuation shares a single cross section, even
			# if the two source ways run in opposite directions.
			axis = (axis - inward).normalized()
		else:
			axis = Vector2.ZERO
		if absf(half_width) > absf(width):
			width = half_width

	func continuous() -> bool:
		return arms == 2 and axis != Vector2.ZERO


class Fleet extends MultiMeshInstance3D:
	func sync(elapsed: float, night: float) -> void:
		material_override.set_shader_parameter("elapsed", elapsed)
		material_override.set_shader_parameter("night", night)


func _init() -> void:
	_asphalt.shader = preload("res://scenery/region/roads.gdshader")


func setup(bay: Node3D) -> void:
	_bay = bay
	_asphalt.drape(bay)


func sync(elapsed: float, night: float, wetness: float) -> void:
	_elapsed = elapsed
	_night = night
	_asphalt.set_shader_parameter("night", night)
	_asphalt.set_shader_parameter("wetness", wetness)
	clock.emit(elapsed, night)


func _joints(paths: PackedVector2Array) -> Dictionary[Vector2, Joint]:
	# Only merge identical baked nodes. Nearby cul-de-sacs are not a crossing.
	var joints: Dictionary[Vector2, Joint] = {}
	var start := 0
	while start < paths.size():
		var end := start + int(paths[start].x)
		for i: int in [start + 1, end]:
			var p := paths[i]
			var next := i - 1 if i == end else i + 1
			if not joints.has(p):
				joints[p] = Joint.new()
			joints[p].add(p.direction_to(paths[next]), paths[start].y)
		start = end + 1
	return joints


func build(cell: Vector2i, height_at: Callable) -> Variant:
	if not _cells.has(cell):
		return null
	var paths := _airfields.filter(cell, _cells[cell])
	if paths.is_empty():
		return null
	var joints := _joints(paths)
	var data := Batch.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(cell)
	var start := 0
	while start < paths.size():
		var count := int(paths[start].x)
		var width := paths[start].y
		start += 1
		var end := start + count - 1
		var inlet := joints[paths[start]]
		var outlet := joints[paths[end]]
		var smooth_start := inlet.continuous()
		var smooth_end := outlet.continuous()
		var distance := 0.0
		var first := data.points.size()
		for i in count:
			var p := paths[start + i]
			var a := paths[start + maxi(0, i - 1)]
			var b := paths[start + mini(count - 1, i + 1)]
			var tangent := a.direction_to(p) if i > 0 else p.direction_to(b)
			var axis := tangent
			if i == 0 and smooth_start:
				axis = inlet.axis * signf(inlet.axis.dot(tangent))
			elif i == count - 1 and smooth_end:
				axis = outlet.axis * signf(outlet.axis.dot(tangent))
			elif i > 0 and i < count - 1:
				axis = (tangent + p.direction_to(b)).normalized()
				if axis == Vector2.ZERO:
					axis = tangent
			# Limit the miter on tight bends and stay inside the 8 m bake margin.
			var half := minf(8.0, absf(width) / maxf(0.8, axis.dot(tangent)))
			var right := -axis.orthogonal()
			# Separate crossing strips, including perpendicular diagonal streets.
			var lift := 0.22 + 0.06 * absf(right.x) + 0.03 * right.x * right.y
			var clearance := 20.0
			if not smooth_start:
				clearance = p.distance_to(paths[start]) - absf(inlet.width)
			if not smooth_end:
				clearance = minf(clearance, p.distance_to(paths[end]) - absf(outlet.width))
			distance += p.distance_to(a)
			var k := data.points.size()
			for side: float in [-1.0, 1.0]:
				var offset := side * absf(width)
				var edge := p + right * side * half
				var y: float = height_at.call(edge.x, edge.y)
				data.points.append(Vector3(edge.x, y + lift, edge.y))
				data.lift.append(lift)
				data.uv.append(Vector2(offset, distance))
				data.widths.append(Vector2(width, clearance))
			if i > 0:
				data.indices.append_array([k-2, k, k-1, k-1, k, k+1])
		if count == SAMPLES and distance > 30.0:
			_traffic(data, rng, first, width, distance)
		# Keep every lane row's 17 pairs contiguous. Extend only the widest
		# approach at a node; its existing last edge is the cap's diameter.
		_cap(data, inlet, first, paths[start], -1.0, height_at)
		_cap(data, outlet, first + 2 * (count - 1), paths[end], 1.0, height_at)
		start += count
	return data


func _cap(data: Batch, joint: Joint, k: int, p: Vector2, direction: float, height_at: Callable) -> void:
	if joint.continuous() or joint.capped or data.widths[k].x != joint.width:
		return
	joint.capped = true
	var a := data.points[k]
	var radial := Vector2(a.x, a.z) - p
	var lift := data.lift[k]
	var first := data.points.size()
	for i in range(1, 4):
		var edge := p + radial.rotated(direction * i * PI / 4.0)
		var y: float = height_at.call(edge.x, edge.y)
		data.points.append(Vector3(edge.x, y + lift, edge.y))
		data.lift.append(lift)
		data.uv.append(Vector2(0, data.uv[k].y))
		data.widths.append(data.widths[k])
	data.indices.append_array([k, first, first+1, k, first+1, k+1, k+1, first+1, first+2])


func _traffic(data: Batch, rng: RandomNumberGenerator, first: int, width: float, length: float) -> void:
	var half := absf(width)
	var major := half >= 5.0
	var speed := 24.0 if half >= 7.0 else (14.0 if major else 9.0)
	var density := length / (29.0 if major else 49.0)
	# A negative width denotes one-way travel. Preserve separated lanes on
	# divided roads rather than putting the whole fleet on one centreline.
	var lanes := (3 if half >= 7.0 else 2) if major and width < 0 else 1
	if width >= 7.0:
		lanes = 2
	for direction: float in [1.0, -1.0]:
		if direction < 0.0 and width < 0.0:
			continue
		for lane in lanes:
			var count := floori(density + rng.randf())
			if count == 0:
				continue
			# Interpolate on the pavement, not the DEM centerline: the cars
			# should stay in contact even on roads cut across a hillside.
			var row := data.rows.size() / SAMPLES
			var offset := direction * (1.7 + lane * 3.4)
			if width < 0:
				offset = (lane - (lanes - 1) * 0.5) * 3.4
			var lateral := 0.5 + offset / (2 * half)
			for i in SAMPLES:
				var k := first + 2 * i
				var p := data.points[k].lerp(data.points[k+1], lateral)
				data.rows.append(Color(p.x, p.y + 0.05, p.z, data.lift[k] + 0.05))
			var phase := rng.randf()
			var rate := direction * speed * rng.randf_range(0.85, 1.08) / length
			for i in count:
				var start := (phase + i + rng.randf_range(-0.15, 0.15)) / count
				data.cars.append(Color(row, start, rate, 0))


func mount(parent: Node3D, data: Batch) -> void:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = data.points
	arrays[Mesh.ARRAY_CUSTOM0] = data.lift
	arrays[Mesh.ARRAY_TEX_UV] = data.uv
	arrays[Mesh.ARRAY_TEX_UV2] = data.widths
	arrays[Mesh.ARRAY_INDEX] = data.indices
	var pavement := MeshInstance3D.new()
	pavement.name = "Roads"
	pavement.mesh = ArrayMesh.new()
	pavement.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {},
		Mesh.ARRAY_CUSTOM_R_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	pavement.material_override = _asphalt
	pavement.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(pavement)
	if data.cars.is_empty():
		return

	var rows := data.rows.size() / SAMPLES
	var atlas := Image.create_from_data(SAMPLES, rows, false, Image.FORMAT_RGBAF, data.rows.to_byte_array())
	var paint := RoadSurface.new()
	paint.shader = preload("res://scenery/terrain/motorway.gdshader")
	if _bay:
		paint.drape(_bay)
	paint.set_shader_parameter("routes", ImageTexture.create_from_image(atlas))
	var cars := MultiMesh.new()
	cars.transform_format = MultiMesh.TRANSFORM_3D
	cars.use_custom_data = true
	cars.mesh = _car
	cars.instance_count = data.cars.size()
	for i in data.cars.size():
		var lane := data.cars[i]
		lane.r = (lane.r + 0.5) / rows
		cars.set_instance_transform(i, Transform3D.IDENTITY)
		cars.set_instance_custom_data(i, lane)
	var fleet := Fleet.new()
	fleet.name = "Traffic"
	fleet.multimesh = cars
	fleet.material_override = paint
	fleet.custom_aabb = pavement.get_aabb().grow(4)
	fleet.visibility_range_end = TRAFFIC_REACH
	fleet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fleet.sync(_elapsed, _night)
	clock.connect(fleet.sync)
	parent.add_child(fleet)
