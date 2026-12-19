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

var arrays: Array:
	get:
		return _arrays.duplicate(true)


func build(data: PackedByteArray, size: float, edges: Dictionary) -> bool:
	if not _arrays.is_empty() or size <= 0 or not is_finite(size):
		return false
	for side in edges:
		if side not in SIDES or edges[side].size() != WIDTH:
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
	# Later overrides own shared corners. Stitch before computing the normals.
	for side in edges:
		for i in WIDTH:
			var h: float = edges[side][i]
			_heights[_edge_index(side, i)] = h if h > 0 else SEABED
	_build_mesh()
	return true


func edge(side: String) -> PackedFloat32Array:
	var heights := PackedFloat32Array()
	if side not in SIDES or _arrays.is_empty():
		return heights
	for i in WIDTH:
		heights.append(_heights[_edge_index(side, i)])
	return heights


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
		return maxf(0, _heights[i] * (1 - u - v) + ne * u + sw * v)
	return maxf(0, _heights[i + WIDTH + 1] * (u + v - 1) + ne * (1 - v) + sw * (1 - u))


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
