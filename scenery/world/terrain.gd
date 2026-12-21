extends RefCounted
## Worker-built Terrarium tile. Local X runs east, Z south, from the NW corner.

const STEPS := 128
const WIDTH := STEPS + 1
const PIXELS := 256
const SEABED := -2.0
const SIDES := ["west", "east", "north", "south"]
# PNG signature, 13-byte IHDR and big-endian width/height of 256.
const HEADER := [
	137, 80, 78, 71, 13, 10, 26, 10, 0, 0, 0, 13, 73, 72, 68, 82,
	0, 0, 1, 0, 0, 0, 1, 0,
]

var _arrays: Array = []
var _heights := PackedFloat32Array()
var _step := 0.0
# A tile outside a rectangle can share at most one side with its interior.
var _border := ""
var _midpoints := PackedFloat32Array()

var arrays: Array:
	get:
		return _arrays.duplicate(true)


func build(data: PackedByteArray, size: float, edges: Dictionary) -> bool:
	if not _arrays.is_empty() or size <= 0 or not is_finite(size):
		return false
	for side in edges:
		if side is int:
			if side < 0 or side > 3:
				return false
		elif side not in SIDES or edges[side].size() not in [WIDTH, PIXELS + 1]:
			return false

	# Bound the decoded surface before passing network or cached bytes to PNG.
	if data.size() < 57 or data.slice(0, HEADER.size()) != PackedByteArray(HEADER):
		return false
	var image := Image.new()
	if image.load_png_from_buffer(data) != OK or image.get_size() != Vector2i(PIXELS, PIXELS):
		return false
	if image.get_format() not in [Image.FORMAT_RGB8, Image.FORMAT_RGBA8]:
		return false

	_step = size / STEPS
	_sample_grid(image.get_data(), 3 if image.get_format() == Image.FORMAT_RGB8 else 4)
	# Corner-only neighbours take precedence over the raw DEM, but
	# complete sides (especially the bundled region) take priority.
	for corner in 4:
		if edges.has(corner):
			var index := (corner % 2 + (corner >> 1) * WIDTH) * STEPS
			_heights[index] = edges[corner] if edges[corner] > 0 else SEABED
	for side in edges:
		if side is int:
			continue
		var fine: bool = edges[side].size() == PIXELS + 1
		for i in WIDTH:
			var h: float = edges[side][i * 2 if fine else i]
			_heights[_edge_index(side, i)] = h if h > 0 else SEABED
		if fine:
			_border = side
			for i in STEPS:
				var h: float = edges[side][i * 2 + 1]
				_midpoints.append(h if h > 0 else SEABED)
	_build_mesh()
	return true


func edge(side: String) -> PackedFloat32Array:
	var heights := PackedFloat32Array()
	if side not in SIDES or _arrays.is_empty():
		return heights
	for i in WIDTH:
		heights.append(_heights[_edge_index(side, i)])
	return heights


# A z12 terrain tile covers four z14 vector tiles along each axis.
func detail_edge(cell: Vector2i) -> String:
	match _border:
		"west" when cell.x == 0: return _border
		"east" when cell.x == 3: return _border
		"north" when cell.y == 0: return _border
		"south" when cell.y == 3: return _border
	return ""


func _edge_index(side: String, i: int) -> int:
	match side:
		"west": return i * WIDTH
		"east": return i * WIDTH + STEPS
		"north": return i
		"south": return STEPS * WIDTH + i
	return -1


func height_at(x: float, z: float) -> float:
	var u := clampf(x / _step, 0, STEPS)
	var v := clampf(z / _step, 0, STEPS)
	var col := mini(floori(u), STEPS - 1)
	var row := mini(floori(v), STEPS - 1)
	u -= col
	v -= row
	var i := row * WIDTH + col
	var ne := _heights[i + 1]
	var sw := _heights[i + WIDTH]
	# Barycentric weights on the same NE-SW diagonal as the index buffer.
	if u + v <= 1:
		var h := _heights[i] * (1 - u - v) + ne * u + sw * v
		if _border == "west" and col == 0:
			h += _correction(row, 1-u-v, v)
		elif _border == "north" and row == 0:
			h += _correction(col, 1-u-v, u)
		return maxf(0, h)
	var h := _heights[i + WIDTH + 1] * (u + v - 1) + ne * (1 - v) + sw * (1 - u)
	if _border == "east" and col == STEPS - 1:
		h += _correction(row, 1-v, u+v-1)
	elif _border == "south" and row == STEPS - 1:
		h += _correction(col, 1-u, u+v-1)
	return maxf(0, h)


func _correction(segment: int, a: float, b: float) -> float:
	# Splitting the edge at M moves twice the smaller endpoint weight to M.
	var start := _heights[_edge_index(_border,segment)]
	var end := _heights[_edge_index(_border,segment+1)]
	return minf(a,b) * (2 * _midpoints[segment] - start - end)


func _sample_grid(rgb: PackedByteArray, channels: int) -> void:
	_heights.resize(WIDTH * WIDTH)
	# Vertices fall halfway between texel centers. Clamp at the four borders.
	for z in WIDTH:
		var north := maxi(0, z * 2 - 1) * PIXELS
		var south := mini(PIXELS - 1, z * 2) * PIXELS
		for x in WIDTH:
			var west := maxi(0, x * 2 - 1)
			var east := mini(PIXELS - 1, x * 2)
			var h := (_meters(rgb, (north + west) * channels)
				+ _meters(rgb, (north + east) * channels)
				+ _meters(rgb, (south + west) * channels)
				+ _meters(rgb, (south + east) * channels)) * 0.25
			_heights[z * WIDTH + x] = h if h > 0 else SEABED


func _meters(rgb: PackedByteArray, i: int) -> float:
	return rgb[i] * 256 + rgb[i + 1] + rgb[i + 2] / 256.0 - 32768


func _build_mesh() -> void:
	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	for z in WIDTH:
		for x in WIDTH:
			var i := z * WIDTH + x
			var h := _heights[i]
			var normal := _normal(i, x, z)
			vertices.append(Vector3(x * _step, h, z * _step))
			normals.append(normal)
			colors.append(_color(h, normal))
			if x < STEPS and z < STEPS:
				indices.append(i)
				indices.append(i + 1)
				indices.append(i + WIDTH)
				indices.append(i + 1)
				indices.append(i + WIDTH + 1)
				indices.append(i + WIDTH)

	# Split only the 128 boundary triangles. Keep one vertex per local
	# relief pixel without quadrupling every streamed tile's triangle count.
	for j in _midpoints.size():
		var a := _edge_index(_border,j)
		var b := _edge_index(_border,j+1)
		var cell := j * STEPS if _border in ["west","east"] else j
		var third := a + 1
		match _border:
			"east":
				cell += STEPS - 1
				third = b - 1
			"north": third = a + WIDTH
			"south":
				cell += STEPS * (STEPS - 1)
				third = b - WIDTH
		if _border in ["west","south"]:
			var swap := a
			a = b
			b = swap
		var m := vertices.size()
		var p := (vertices[a] + vertices[b]) * .5
		p.y = _midpoints[j]
		vertices.append(p)
		var normal := (normals[a] + normals[b]).normalized()
		normals.append(normal)
		colors.append(_color(p.y,normal))
		var k := cell * 6 + (3 if _border in ["east","south"] else 0)
		indices[k] = a
		indices[k+1] = m
		indices[k+2] = third
		indices.append_array(PackedInt32Array([m,b,third]))

	_arrays.resize(Mesh.ARRAY_MAX)
	_arrays[Mesh.ARRAY_VERTEX] = vertices
	_arrays[Mesh.ARRAY_NORMAL] = normals
	_arrays[Mesh.ARRAY_COLOR] = colors
	_arrays[Mesh.ARRAY_INDEX] = indices


func _normal(i: int, x: int, z: int) -> Vector3:
	var west := i - 1 if x > 0 else i
	var east := i + 1 if x < STEPS else i
	var north := i - WIDTH if z > 0 else i
	var south := i + WIDTH if z < STEPS else i
	var dx := (_heights[west] - _heights[east]) / (east - west)
	var dz := (_heights[north] - _heights[south]) * WIDTH / (south - north)
	return Vector3(dx, _step, dz).normalized()


func _color(h: float, normal: Vector3) -> Color:
	var grass := Color(0.27, 0.29, 0.14)
	var forest := Color(0.06, 0.14, 0.07)
	var rock := Color(0.28, 0.24, 0.19)
	var slope := 1.0 - normal.y
	var cover := smoothstep(25.0, 480.0, h) + normal.z * 0.18
	var green := grass.lerp(forest, clampf(cover, 0, 1))
	var land := green.lerp(rock, smoothstep(0.07, 0.26, slope))
	return land.lerp(Color(0.84, 0.88, 0.91), smoothstep(2400.0, 3300.0, h))
