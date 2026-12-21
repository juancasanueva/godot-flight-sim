extends RefCounted
## Sketches traced over the two local aerial insets. Control points are
## (east, south) in a 1024-square preview, then deck elevation in metres.

const SLAB_DEPTH := 1.7
const MAX_GRADE := 0.07

var _surface := SurfaceTool.new()
var _hardware: Array[Transform3D] = []
var _colors := PackedColorArray()
var _origin: Vector2
var _scale: float
var _piers: Array[Transform3D] = []
var _lanes := PackedVector4Array()
var _routes: Array[Curve3D] = []
var _widths: Array[float] = []
var _bay: Node3D
var _heights: Dictionary[Vector2i, float] = {}


func build(bay: Node3D, airport: bool) -> void:
	_bay = bay
	var offset := Vector2(36, 80) if airport else Vector2(32, 42)
	_origin = offset * bay.SPAN / 80 - bay.ORIGIN
	_scale = bay.SPAN / 80 * 12 / 1024
	_surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	if airport:
		_airport()
	else:
		_downtown()
	_supports()
	var pavement := ShaderMaterial.new()
	pavement.shader = preload("res://scenery/terrain/freeway.gdshader")
	bay.freeway_materials.append(pavement)
	pavement.set_shader_parameter("grain", preload("res://scenery/terrain/micro.png"))
	_surface.set_material(pavement)
	_surface.generate_normals()
	var road := MeshInstance3D.new()
	road.name = "AirportFreeway" if airport else "CityFreeway"
	road.mesh = _surface.commit()
	road.visibility_range_end = 10500
	bay.register_scenery(road)
	bay.add_child(road)
	var box := BoxMesh.new()
	var concrete := ShaderMaterial.new()
	concrete.shader = pavement.shader
	concrete.set_shader_parameter("hardware", true)
	bay.freeway_materials.append(concrete)
	box.material = concrete
	var structures: MultiMeshInstance3D = bay._scatter(box, _hardware, _colors, 8000)
	structures.reparent(road)
	bay.register_scenery(structures)
	_traffic(bay, road)


func _traffic(bay: Node3D, road: MeshInstance3D) -> void:
	# Equal arc-length samples let the shader move the fleet at road
	# speed through bends and overpasses without per-frame CPU uploads.
	const SAMPLES := 512
	var atlas := Image.create_empty(SAMPLES, _routes.size(), false, Image.FORMAT_RGBAF)
	var instances := PackedColorArray()
	var rng := RandomNumberGenerator.new()
	rng.seed = 1989
	for row in _routes.size():
		var curve := _routes[row]
		var length := curve.get_baked_length()
		for i in SAMPLES:
			var p := curve.sample_baked(i * length / (SAMPLES - 1))
			atlas.set_pixel(i, row, Color(p.x, p.y, p.z))
		for direction in [-1, 1]:
			var lanes := 3 if _widths[row] >= 13 else (2 if _widths[row] >= 9 else 1)
			for lane in lanes:
				var count := ceili(length / (28.0 + lane * 4.0))
				var speed: float = direction * (26.0 - lane * 2.8)
				var offset: float = direction * (2.05 + lane * 3.9)
				var phase := rng.randf()
				for i in count:
					var start := (phase + i + rng.randf_range(-0.26, 0.26)) / count
					instances.append(Color((row + 0.5) / _routes.size(), start, speed / length, offset))

	var cars := MultiMesh.new()
	cars.transform_format = MultiMesh.TRANSFORM_3D
	cars.use_custom_data = true
	cars.mesh = preload("res://scenery/harbor/models.gd").new().car()
	cars.instance_count = instances.size()
	for i in instances.size():
		cars.set_instance_transform(i, Transform3D.IDENTITY)
		cars.set_instance_custom_data(i, instances[i])
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://scenery/terrain/motorway.gdshader")
	paint.set_shader_parameter("routes", ImageTexture.create_from_image(atlas))
	var batch := MultiMeshInstance3D.new()
	batch.name = "FreewayTraffic"
	batch.multimesh = cars
	batch.material_override = paint
	batch.custom_aabb = road.get_aabb().grow(4)
	batch.visibility_range_end = 3700
	bay.register_scenery(batch)
	road.add_child(batch)


func _airport() -> void:
	# Bayshore, north flyover, cross street and two terminal access loops.
	_route(19, [[46,-12,4],[56,84,6],[59,163,6],[82,229,7],[102,302,6],
		[114,420,6],[143,541,6],[175,659,8],[205,704,7],[322,802,6],[568,998,3]])
	_route(13, [[-85,295,5],[5,294,15],[53,285,20],[83,268,22],[139,210,11],[195,199,4]])
	_route(6, [[4,294,15],[42,286,13],[71,260,11],[79,227,7],[72,200,6]])
	_route(6, [[-18,295,15],[52,297,17],[83,307,18],[105,332,13],[114,407,6]])
	_route(9, [[54,355,4.7],[73,354,9],[109,348,16],[154,323,6]])
	_crossing(_routes.back().sample_baked(0))
	_route(6, [[115,417,6],[115,363,10],[105,338,14],[86,347,15],[65,355,7]])
	# West access passes through the International Terminal portal. The
	# garage centre is (284, 500) on the terminal's 800-unit tracing.
	_route(9, [[109,630,11],[141,651,15],[174,656,19],[229,654,14],
		[280,640,6],[305,640,6],[330.72,640,6]])
	_route(6, [[163,615,8],[182,673,11],[200,693,14],[227,695,14],[260,661,9],[280,640,6]])
	_route(6, [[250,740,7],[216,709,12],[209,689,14],[222,678,12],[260,661,9.08]])
	var loop := []
	for i in 33:
		var p := Vector2(363.52, 640) + Vector2.LEFT.rotated(TAU * i / 32) * 32.8
		loop.append([p.x, p.y, 6.15])
	_route(8, loop)
	_route(8, [[343,947,8],[415,935,12],[472,896,17],[502,865,5]])


func _downtown() -> void:
	# Tie the eastern end into the existing, stylized west span.
	var link := (Vector2(7740, 3700) - _origin) / _scale
	_route(14, [[407,1030,28],[411,898,22],[405,855,24],[389,812,22],
		[396,774,20],[450,724,24],[539,638,41],[link.x,link.y,72]])
	_route(12, [[170,863,16],[282,874,18],[361,886,21],[391,883,26],[405,855,24]])
	_route(7, [[312,879,19],[371,890,23],[406,911,24],[411,952,25]])
	_route(6, [[365,886,21],[382,873,20],[369,857,17],[329,817,10]])
	_route(6, [[448,726,24],[480,705,21],[521,675,16],[557,631,10],[605,574,6]])
	_route(12, [[596,1018,11],[591,955,16],[536,892,19],[526,822,17],[481,777,5]])
	_route(6, [[580,943,16],[539,900,20],[492,855,18],[495,829,14],[575,754,6]])


func _height(cell: Vector2i) -> float:
	if not _heights.has(cell):
		var p: Vector2 = (Vector2(cell) + Vector2.ONE * 0.5) * _bay.PIXEL - _bay.ORIGIN
		_heights[cell] = _bay.height_at(p.x, p.y)
	return _heights[cell]


func _ground(p: Vector2) -> float:
	# Both freeway networks lie outside the fine relief inset. At native
	# spacing the DEM is bilinear, but its PlaneMesh cuts each cell NE-SW.
	# North of the peninsula seam, distant tiles also collapse to two-
	# and four-texel grids. This includes the northern tip of Bayshore.
	var grid: Vector2 = (p + _bay.ORIGIN) / _bay.PIXEL - Vector2.ONE * 0.5
	var level := 0.0
	var levels := 3 if grid.y < 1280 else 1
	for lod in levels:
		var step := 1 << lod
		var cell := (grid / step).floor()
		var k := Vector2i(cell) * step
		var f := grid / step - cell
		var a := _height(k)
		var b := _height(k + Vector2i.RIGHT * step)
		var c := _height(k + Vector2i.DOWN * step)
		var d := _height(k + Vector2i.ONE * step)
		var triangle := a + (b - a) * f.x + (c - a) * f.y
		if f.x + f.y > 1:
			triangle = d + (c - d) * (1 - f.x) + (b - d) * (1 - f.y)
		# The finer city grids interpolate between these two surfaces.
		var bilinear := lerpf(lerpf(a, b, f.x), lerpf(c, d, f.x), f.y)
		level = maxf(level, maxf(triangle, bilinear))
	return level


func _grade(samples: PackedVector3Array, half: float) -> void:
	# Keep the authored overpasses. Raise the entire cross-section if
	# relief reaches the slab, then spread each climb along both approaches.
	var across := ceili(half / 2.0)
	for i in samples.size():
		var a := samples[maxi(i-1, 0)]
		var b := samples[mini(i+1, samples.size()-1)]
		var side := Vector2(b.z - a.z, a.x - b.x).normalized()
		var p := Vector2(samples[i].x, samples[i].z)
		for j in range(-across, across + 1):
			var ground := _ground(p + side * (half * j / across))
			samples[i].y = maxf(samples[i].y, ground + SLAB_DEPTH)
	for direction: int in [1, -1]:
		for j in range(1, samples.size()):
			var i := j if direction > 0 else samples.size() - 1 - j
			var a := samples[i - direction]
			var b := samples[i]
			var run := Vector2(b.x - a.x, b.z - a.z).length()
			samples[i].y = maxf(b.y, a.y - MAX_GRADE * run)


func _route(half: float, points: Array) -> void:
	var curve := Curve3D.new()
	curve.bake_interval = 10
	var path := PackedVector3Array()
	for point in points:
		var p := _origin + Vector2(point[0], point[1]) * _scale
		path.append(Vector3(p.x, point[2], p.y))
	for i in path.size():
		var a := path[maxi(i-1, 0)]
		var b := path[mini(i+1, path.size()-1)]
		var tangent := a.direction_to(b) * 0.32
		curve.add_point(path[i], -tangent * path[i].distance_to(a), tangent * path[i].distance_to(b))
	var samples := curve.get_baked_points()
	_grade(samples, half)
	# Traffic and lamps use the very same graded polyline as the deck.
	curve.clear_points()
	for p in samples:
		curve.add_point(p)
	_routes.append(curve)
	_widths.append(half)
	var length := 0.0
	var next_pier := 20.0
	var next_sign := 256.0
	var next_light := 52.0
	var last_side := Vector3.ZERO
	for i in samples.size():
		var center := samples[i]
		var direction := samples[maxi(i-1, 0)].direction_to(samples[mini(i+1, samples.size()-1)])
		var side := Vector3(direction.z, 0, -direction.x).normalized()
		if i > 0:
			var end := length + samples[i-1].distance_to(center)
			_span(samples[i-1], center, last_side, side, half, length, end)
			length = end
		last_side = side
		var frame := Basis(side, Vector3.UP, side.cross(Vector3.UP))
		_lanes.append(Vector4(center.x, center.y, center.z, half))
		if length > next_pier:
			_piers.append(Transform3D(frame.scaled_local(Vector3(half, 1, 1)), center))
			next_pier += 45.0
		if length > next_light:
			var steel := Color(0.16, 0.17, 0.18)
			var pole := curve.sample_baked(next_light) + side * (half - 0.24)
			_box(frame, pole + Vector3.UP * 4.7, Vector3(0.19, 9.4, 0.19), steel)
			_box(frame, pole + Vector3.UP * 9.3 - side * 1.8, Vector3(3.7, 0.18, 0.18), steel)
			_box(frame, pole + Vector3.UP * 9.2 - side * 3.6, Vector3(1.7, 0.34, 0.74), Color(1, 0.83, 0.56, 0))
			next_light += 68.0
		if length > next_sign and half > 10:
			var steel := Color(0.14, 0.16, 0.16)
			for edge in [-half, half]:
				_box(frame, center + side * edge + Vector3.UP * 4, Vector3(0.3, 8, 0.3), steel)
			_box(frame, center + Vector3.UP * 7.8, Vector3(half*2, 0.45, 0.42), steel)
			var sign_center := center + Vector3.UP * 7.5 + side * half * 0.55
			_box(frame, sign_center, Vector3(half*0.71, 3.1, 0.22), Color(0.012, 0.13, 0.085))
			var enamel := Color(0.76, 0.81, 0.76)
			for edge in [-1, 1]:
				_box(frame, sign_center + Vector3.UP * edge * 1.41, Vector3(half*0.68, 0.09, 0.26), enamel)
				var arrow: Vector3 = sign_center + side * edge * 1.93
				_box(frame, arrow, Vector3(0.24, 1.84, 0.28), enamel)
				for tip in [-1, 1]:
					var tilt := frame * Basis(Vector3.FORWARD, tip * 0.78)
					var wing: Vector3 = arrow - Vector3.UP * 0.58 - side * tip * 0.37
					_box(tilt, wing, Vector3(1.11, 0.23, 0.28), enamel)
			next_sign += 470.0


func _supports() -> void:
	var concrete := Color(0.27, 0.256, 0.22)
	for pier in _piers:
		var center := pier.origin
		var blocked := false
		# Span the carriageway below instead of planting pillars in traffic.
		for lane in _lanes:
			if lane.y > center.y - 3.0 or absf(lane.x - center.x) > lane.w + 5.0:
				continue
			if Vector2(lane.x, lane.z).distance_to(Vector2(center.x, center.z)) < lane.w + 5.0:
				blocked = true
				break
		if not blocked:
			var half := pier.basis.x.length()
			var frame := pier.basis.orthonormalized()
			_box(frame, center - Vector3.UP * center.y * 0.5, Vector3(3.2, center.y, 3.2), concrete)
			_box(frame, center - Vector3.UP * 2.4, Vector3(half * 1.53, 1.7, 3), concrete)


func _street_box(edge: Vector3, west: float, size: Vector3) -> float:
	var center := Vector3(-west, -1, 0)
	_box(Basis.IDENTITY, center, size, Color(0.123, 0.121, 0.116))
	var grade := 0.0
	var nx := ceili(size.x / 6)
	var nz := ceili(size.z / 6)
	for x in nx + 1:
		var run := west + size.x * (0.5 - float(x) / nx)
		if run <= 0:
			continue
		for z in nz + 1:
			var level := _ground(Vector2(edge.x - run, edge.z + size.z * (float(z) / nz - 0.5)))
			grade = maxf(grade, (level + 0.5 - edge.y - center.y - size.y / 2) / run)
	return grade


func _crossing(edge: Vector3) -> void:
	# Grade both junctions as one plane hinged at the airport overpass.
	# Include the ends of the side streets when finding the required rise.
	var first := _hardware.size()
	var grade := _street_box(edge, 300, Vector3(600, 2, 18))
	for offset: float in [39.0, 332.0]:
		var center := Vector3.LEFT * offset
		grade = maxf(grade, _street_box(edge, offset, Vector3(18, 1.96, 353)))
		for i in 4:
			var axis := Basis(Vector3.UP, i * PI / 2)
			var corner := center + axis * Vector3(9, 0, 9)
			_box(axis, corner + Vector3.UP * 2.5, Vector3(0.2, 5, 0.2), Color(0.15, 0.14, 0.16))
			_box(axis, corner + Vector3.UP * 4.6, Vector3(0.6, 1.2, 0.6), Color(0.8, 0.41, 0.04))
			for j in range(-7, 8, 2):
				_box(axis, center + axis * Vector3(j, 0.03, 11), Vector3(0.84, 0.14, 3), Color(0.8, 0.79, 0.73))
			var length := 22.0 if i == 1 and offset < 40 else 76.0
			_box(axis, center + axis * Vector3(0, 0.03, 15 + length / 2),
				Vector3(0.25, 0.14, length), Color(0.82, 0.51, 0.08))
			for side in [-8.0, 8.0]:
				_box(axis, center + axis * Vector3(side, 0.03, 15 + length / 2),
					Vector3(0.2, 0.14, length), Color(0.76, 0.74, 0.69))
	var slope := Transform3D(Basis(Vector3.FORWARD, atan(grade)), edge)
	for i in range(first, _hardware.size()):
		_hardware[i] = slope * _hardware[i]


func _box(frame: Basis, center: Vector3, size: Vector3, color: Color) -> void:
	_hardware.append(Transform3D(frame.scaled_local(size), center))
	_colors.append(color)


func _span(a: Vector3, b: Vector3, right_a: Vector3, right_b: Vector3,
		half: float, start: float, end: float) -> void:
	# Fold the cross-section down around both kerbs and close the underside.
	var lip := half - 0.45
	var profile := [Vector2(-half,-SLAB_DEPTH), Vector2(-half,0.84), Vector2(-lip,0.84),
		Vector2(-lip,0), Vector2(lip,0), Vector2(lip,0.84), Vector2(half,0.84),
		Vector2(half,-SLAB_DEPTH), Vector2(-half,-SLAB_DEPTH)]
	for j in 8:
		_surface.set_uv2(Vector2(half, float(j == 3)))
		for k in [0,1,3,0,3,2]:
			var p: Vector2 = profile[j + (k & 1)]
			_surface.set_uv(Vector2(p.x, start if k < 2 else end))
			var base := a + right_a * p.x if k < 2 else b + right_b * p.x
			_surface.add_vertex(base + Vector3.UP * p.y)
