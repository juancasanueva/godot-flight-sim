extends SceneTree
## Compare the shipped road triangles to the PlaneMesh actually drawn under them.
const City := preload("res://scenery/rio/terrain/city.gd")
const Geo := preload("res://scenery/rio/geo.gd")
var step := Geo.WIDTH / 256.0
var side := Geo.WIDTH / 4.0
var failed := false
var relief: Image
var nodes := {}
var descending := false


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var city := City.new()
	root.add_child(city)
	_read_relief(city)
	_check_strips(city)
	for key in [Vector2i(19, 11), Vector2i(12, 15), Vector2i(7, 12), Vector2i(8, 10)]:
		var block := city._new_block(key)
		block.approaches = {}
		block.build_tile([PackedVector3Array(), city._survey[key][1]], city._heights)
		_check_surface(block.arrays, key)
	var camera := Camera3D.new()
	root.add_child(camera)
	for site in [Vector2(-43.181, -22.907), Vector2(-43.198, -22.939), Vector2(-43.25, -22.93)]:
		var point := Geo.project(site.x, site.y)
		camera.position = Vector3(point.x, 180, point.y)
		var key := Vector2i((point - Geo.BOUNDS.position) / (Geo.WIDTH / 4))
		var path := "Cell_%d_%d" % [key.x, key.y]
		for frame in 600:
			await process_frame
			if city.has_node(path):
				break
		var cell := city.get_node_or_null(path) as MeshInstance3D
		if not cell or not cell.mesh.get_surface_count():
			push_error("Missing district: " + path)
			failed = true
			continue
		_check_surface(cell.mesh.surface_get_arrays(0), key)
	camera.free()
	city.free()
	quit(int(failed))


func _read_relief(city: Node3D) -> void:
	nodes.clear()
	step = city._geo.WIDTH / 256.0
	side = city._geo.WIDTH / 4.0
	relief = city.elevation.get_image()
	var plane := city.get_child(0) as MeshInstance3D
	var arrays := plane.mesh.surface_get_arrays(0)
	var pos: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	for i in 3:
		var edge := pos[index[i]] - pos[index[(i + 1) % 3]]
		if edge.x * edge.z != 0:
			descending = edge.x * edge.z < 0


func _build(city: City, key: Vector2i, roads: PackedVector2Array) -> City.Block:
	var block: City.Block = City.Block.new(key, Geo)
	block.build_tile([PackedVector3Array(), roads], city._heights)
	return block


func _node(k: Vector2i) -> float:
	if not nodes.has(k):
		var code := 0
		for i in [k, k - Vector2i.ONE, k - Vector2i.RIGHT, k - Vector2i.DOWN]:
			var c := relief.get_pixelv(i)
			code += c.r8 * 256 + c.g8
		nodes[k] = code / 64.0 - 16.0
	return nodes[k]


func _ground(k: Vector2i, point: Vector3) -> float:
	var p := Vector2(point.x, point.z) / step
	var cell := Vector2i(p.floor())
	var f := p - Vector2(cell)
	var start := k * 64 + cell
	var dx := Vector2i.RIGHT
	if not descending:
		start += dx
		dx = -dx
		f.x = 1.0 - f.x
	if f.x + f.y > 1:
		start += dx + Vector2i.DOWN
		return _node(start) * (f.x + f.y - 1) + _node(start - dx) * (1 - f.x) + _node(start - Vector2i.DOWN) * (1 - f.y)
	return _node(start) * (1 - f.x - f.y) + _node(start + dx) * f.x + _node(start + Vector2i.DOWN) * f.y


func _check_surface(arrays: Array, key: Vector2i) -> void:
	var positions: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var styles: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var lowest := INF
	var buried := 0
	var count := 0
	for i in range(0, indices.size(), 3):
		if styles[indices[i]].x != 0.0:
			continue
		var radius := styles[indices[i]].y
		for j in 3:
			var id := indices[i + j]
			var p := positions[id]
			if radius <= 0 or absf(uv[id].x) > radius + 0.002 or radius != styles[id].y:
				push_error("Road marking outside strip in %s" % key)
				failed = true
				return
			if minf(p.x, p.z) < -0.001 or maxf(p.x, p.z) > side + 0.001:
				push_error("Road extends outside %s" % key)
				failed = true
				return
		var a := positions[indices[i]]
		var b := positions[indices[i + 1]]
		var c := positions[indices[i + 2]]
		for p: Vector3 in [a, b, c, a * 0.19 + b * 0.38 + c * 0.43,
				(a + b) / 2.0, (a + c) / 2.0, (b + c) / 2.0]:
			var gap := p.y - _ground(key, p)
			lowest = minf(lowest, gap)
			buried += int(gap < 0)
			count += 1
	print("%s: %d of %d road samples underground; minimum clearance %.3f m" % [key, buried, count, lowest])
	if count < 1000 or absf(lowest - 0.35) > 0.02:
		push_error("Roads must clear the rendered terrain in %s" % key)
		failed = true


func _check_strips(city: City) -> void:
	# Two connected diagonal sections and a half strip on the district boundary.
	var roads := PackedVector2Array([Vector2(3, -6), Vector2(30, 30), Vector2(930, 930), Vector2(1830, 1830),
			Vector2(2, 4), Vector2(0, -50), Vector2(0, 3000)])
	var block := _build(city, Vector2i(12, 21), roads)
	var v: PackedVector3Array = block.arrays[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = block.arrays[Mesh.ARRAY_TEX_UV]
	var index: PackedInt32Array = block.arrays[Mesh.ARRAY_INDEX]
	var area := 0.0
	var errors := 0
	for i in range(0, index.size(), 3):
		var a := v[index[i]]
		var b := v[index[i + 1]]
		var c := v[index[i + 2]]
		area += absf((b - a).cross(c - a).y) * 0.5
	for i in v.size():
		var p := v[i]
		var bridge := p.x > 5
		var target := Vector2((p.x - p.z) / sqrt(2.0), (p.x + p.z - 60.0) / sqrt(2.0)) if bridge else Vector2(p.x, p.z)
		if target.distance_to(uv[i]) > 0.003 or p.y < (5.849 if bridge else 0.349):
			errors += 1
	var expected := 1800.0 * sqrt(2.0) * 12.0 + side * 4
	print("Edge and diagonal strips: area ", area, " expected ", expected, " UV or deck errors ", errors)
	if absf(area - expected) > 0.25 or errors > 0:
		failed = true
