extends "res://scenery/world/vectors.gd"
## Worker-side conversion of the compact offline survey to the same vertex
## format and route batches as streamed tiles. No rendering calls here.

const Heights := preload("res://scenery/nyc/terrain/heights.gd")
const BINS := 16

var cell: Vector2i
var origin: Vector2
var stands: Variant


func _init(index: Vector2i, geo: GDScript = Heights.Geo) -> void:
	cell = index
	_size = geo.WIDTH / 4.0
	origin = geo.BOUNDS.position + Vector2(cell) * _size


func build_tile(records: Array, heights: Heights) -> void:
	var sample := func(x: float, z: float) -> float:
		return heights.sample(origin.x + x, origin.y + z)
	_height = sample
	var buildings: PackedVector3Array = records[0]
	var roads: PackedVector2Array = records[1]
	var i := 0
	while i < buildings.size():
		var header := buildings[i]
		var ring := PackedVector2Array()
		i += 1
		for j in int(header.x):
			var p := buildings[i]
			ring.append(Vector2(p.x, p.y))
			i += 1
		_building(ring, {"render_height": header.y, "render_min_height": header.z})
	# Match SF's freeway and city headways without raising the online tile budget.
	streets = Streets.new(1536, Vector2(38, 51))
	var deck := func(x: float, z: float) -> float: return maxf(5.5, sample.call(x, z))
	i = 0
	while i < roads.size():
		var header := roads[i]
		var end := i + int(header.x)
		_height = deck if header.y < 0.0 else sample
		streets.begin_path()
		_along = 0.0
		for j in range(i + 2, end + 1):
			_road(roads[j - 1], roads[j], absf(header.y))
		i = end + 1
	if records.size() > 2 and not records[2].is_empty():
		canopy = Canopy.new(_size)
		canopy._mask = records[2]
		var preview := Image.new()
		preview.load_jpg_from_buffer(records[3])
		stands = canopy.build(preview, sample, Vector3i(cell.x, cell.y, 14))
	finish()


static func bin_at(point: Vector2, side: float) -> Vector2i:
	return Vector2i(point * (BINS / side)).clamp(Vector2i.ZERO, Vector2i.ONE * (BINS - 1))


# The same clipped rings and minimum-height offsets drive collision, even
# before the resident low-rise meshes have been built after a replay cut.
static func contact(records: Array, point: Vector2, height: float, start: Vector2, heights: Heights) -> bool:
	var bin := bin_at(point, heights.step * 64.0)
	var i := bin.y * BINS + bin.x
	var offsets: PackedInt32Array = records[5]
	for j in range(offsets[i], offsets[i + 1]):
		var address := offsets[j]
		var shapes: PackedVector3Array = records[4 if address < 0 else 0]
		var head := ~address if address < 0 else address
		var header := shapes[head]
		var ring := PackedVector2Array()
		for k in int(header.x):
			var p := shapes[head + k + 1]
			ring.append(Vector2(p.x, p.y))
		if not Geometry2D.is_point_in_polygon(point, ring):
			continue
		var highest := 0.0
		for p in ring:
			highest = maxf(highest, heights.sample(start.x + p.x, start.y + p.y))
		if height <= highest + header.y and (header.z <= 0 or height >= highest + header.z):
			return true
	return false
