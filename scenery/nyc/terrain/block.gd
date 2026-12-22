extends "res://scenery/world/vectors.gd"
## Worker-side conversion of the compact offline survey to the same vertex
## format and route batches as streamed tiles. No rendering calls here.

const Heights := preload("res://scenery/nyc/terrain/heights.gd")
const BINS := 16
# The densest surveyed block uses 32,416 vertices after relief cuts.
# This is independent of the 32k cap on untrusted streamed road data.
const DRAPED_BUDGET := 36000

var cell: Vector2i
var origin: Vector2
var stands: Variant
var tree_limit := Canopy.MAX_TREES
var _grid: Dictionary


func _init(index: Vector2i, geo: GDScript = Heights.Geo) -> void:
	cell = index
	_size = geo.WIDTH / 4.0
	origin = geo.BOUNDS.position + Vector2(cell) * _size


func build_tile(records: Array, heights: Heights) -> void:
	# The block keeps this function, so it must not refer to the block itself:
	# such a cycle never leaves memory, and a flight builds hundreds of blocks.
	var start := origin
	var sample := func(x: float, z: float) -> float:
		return heights.sample(start.x + x, start.y + z)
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
	# Decks have a height floor. Do not reuse the streets' grid samples.
	var street_grid := {}
	var deck_grid := {}
	var deck := func(x: float, z: float) -> float: return maxf(5.5, sample.call(x, z))
	i = 0
	while i < roads.size():
		var header := roads[i]
		var end := i + int(header.x)
		_height = deck if header.y < 0.0 else sample
		_grid = deck_grid if header.y < 0.0 else street_grid
		streets.begin_path()
		_along = 0.0
		for j in range(i + 2, end + 1):
			_road(roads[j - 1], roads[j], absf(header.y))
		i = end + 1
	if records.size() > 2 and not records[2].is_empty():
		canopy = Canopy.new(_size)
		canopy.tree_limit = tree_limit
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


func _road_segment(a: Vector2, b: Vector2, radius: float) -> void:
	_draped_segment(a, b, radius, _size / 64.0, DRAPED_BUDGET)


# Grid intersections, not DEM pixel centres, are the visible ground vertices.
func _surface(p: Vector2) -> float:
	var grid := p * (64.0 / _size)
	var cell := grid.floor().min(Vector2(63, 63))
	var f := grid - cell
	var east := _node(cell + Vector2.RIGHT)
	var south := _node(cell + Vector2.DOWN)
	if f.x + f.y <= 1.0:
		return _node(cell) * (1.0 - f.x - f.y) + east * f.x + south * f.y
	return _node(cell + Vector2.ONE) * (f.x + f.y - 1.0) + south * (1.0 - f.x) + east * (1.0 - f.y)


func _node(cell: Vector2) -> float:
	if not _grid.has(cell):
		var p := cell * (_size / 64.0)
		_grid[cell] = _height.call(p.x, p.y)
	return _grid[cell]
