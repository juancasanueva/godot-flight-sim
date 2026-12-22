extends "res://scenery/nyc/city/survey.gd"
## The Bay's survey: every footprint with its finish, the height of the ground
## under it, which walls face a street, and which are buried in a neighbour.
##
## Finished records are Vector3 lists. Each building is
##   (corners, height, base) (highest ground, lowest ground, finish)
##   (east, south, wall) for every corner, local to its streaming cell,
## where the wall is the one that ends at that corner.

const Bay := preload("res://scenery/sf/geo.gd")
const BayStyles := preload("res://scenery/sf/city/styles.gd")

## Wall drawn with no windows, wall never seen, and wall along a street.
enum Wall { FREE, PARTY, STACK, HIDDEN, FRONT }

const UNMEASURED := 5.0 # The tiles' height for buildings nobody measured.
const SKYLINE := 34.0 # From here up a building never leaves the horizon.
const BUCKET := 48.0

var ground: Callable
var _levels := {}
var _streets := {}


func _init(sites: Array, plots: Array[PackedVector2Array]) -> void:
	super(Bay, sites, [[-122.47885, 37.80985, -122.47770, 37.83050, 30]], plots)


func _photo(_path: String) -> Image:
	return Image.create_empty(128, 128, false, Image.FORMAT_RGB8)


func _footprint(path: PackedVector2Array, props: Dictionary) -> void:
	if absf(float(props.get("render_height", UNMEASURED)) - UNMEASURED) < 0.01 and float(props.get("render_min_height", 0)) == 0.0:
		var area := 0.0
		var center := Vector2.ZERO
		for i in path.size():
			area += (path[i - 1] - path[0]).cross(path[i] - path[0]) * 0.5
			center += path[i]
		center = center / path.size() + tile.origin
		props = props.duplicate()
		if BayStyles.in_city(Bay.lon_lat(center)):
			props.render_height = 7.0 if area > 60.0 else 3.4
		else:
			props.render_height = BayStyles.estimate(center, area, Styles.identity(path, _side, tile.origin))
	super(path, props)


func _finish(world: Vector2, height: float, area: float, dice: int, mapped: Variant) -> int:
	return BayStyles.encode(BayStyles.kind_of(world, height, area, dice), dice, mapped)


# Highest and lowest ground under an outline.
func _level_of(address: int) -> Vector2:
	if not _levels.has(address):
		var shapes := towers if address < 0 else buildings
		var head := ~address if address < 0 else address
		var range_m := Vector2(-INF, INF)
		for k in int(shapes[head].x):
			var p := shapes[head + 1 + k]
			var y: float = ground.call(tile.origin.x + p.x, tile.origin.y + p.y)
			range_m = Vector2(maxf(range_m.x, y), minf(range_m.y, y))
		_levels[address] = range_m
	return _levels[address]


# On San Francisco's hills it is the roofs that decide which of two attached
# houses hides the other's wall, not their heights.
func _beside(point: Vector2, _top: float, own: int) -> Edge:
	var bin := Block.bin_at(point, _side)
	var mine := towers[~own] if own < 0 else buildings[own]
	var level := _level_of(own)
	var top := level.x + mine.y
	var result := Edge.FREE
	for address in _bins[bin.y * Block.BINS + bin.x]:
		if address == own:
			continue
		var shapes := towers if address < 0 else buildings
		var head := ~address if address < 0 else address
		if shapes[head].z > 0:
			continue
		var other := _level_of(address)
		var roof := other.x + shapes[head].y
		if roof < level.x + 2.0:
			continue
		var ring := PackedVector2Array()
		for k in int(shapes[head].x):
			ring.append(Vector2(shapes[head + k + 1].x, shapes[head + k + 1].y))
		if Geometry2D.is_point_in_polygon(point, ring):
			if roof > top - 0.25:
				return Edge.SEAM
			result = Edge.PARTY
	return result


func _index_streets() -> void:
	var i := 0
	while i < roads.size():
		var head := roads[i]
		var last := i + int(head.x)
		if head.y >= 2.4: # Not the alleys and driveways, nor the decks.
			for j in range(i + 2, last + 1):
				var box := Rect2(roads[j - 1], Vector2.ZERO).expand(roads[j]).grow(24.0)
				var from := Vector2i((box.position / BUCKET).floor())
				var to := Vector2i((box.end / BUCKET).floor())
				if (to - from).x > 60 or (to - from).y > 60:
					continue
				for y in range(from.y, to.y + 1):
					for x in range(from.x, to.x + 1):
						_streets.get_or_add(Vector2i(x, y), PackedVector2Array()).append_array([roads[j - 1], roads[j]])
		i = last + 1


func _on_street(a: Vector2, b: Vector2) -> bool:
	var middle := a.lerp(b, 0.5)
	var out := Vector2(b.y - a.y, a.x - b.x).normalized()
	var near: PackedVector2Array = _streets.get(Vector2i((middle / BUCKET).floor()), PackedVector2Array())
	for i in range(0, near.size(), 2):
		var way := Geometry2D.get_closest_point_to_segment(middle, near[i], near[i + 1]) - middle
		var gap := way.length()
		if gap < 22.0 and way.dot(out) > gap * 0.86:
			return true
	return false


## Split the tile into its four streaming cells: [low buildings, skyline].
func quarters() -> Array:
	_index_streets()
	var result := [[], [], [], []]
	for quarter: Array in result:
		quarter.append_array([PackedVector3Array(), PackedVector3Array()])
	for sky in [false, true]:
		var shapes := towers if sky else buildings
		var i := 0
		while i < shapes.size():
			_file(shapes, i, sky, result)
			i += int(shapes[i].x) + 1
	return result


func _file(shapes: PackedVector3Array, head: int, sky: bool, result: Array) -> void:
	var count := int(shapes[head].x)
	var level := _level_of(~head if sky else head)
	var ring := PackedVector2Array()
	var walls := PackedByteArray()
	var center := Vector2.ZERO
	for k in count:
		var corner := shapes[head + 1 + k]
		ring.append(Vector2(corner.x, corner.y))
		walls.append(int(corner.z) & 7)
		center += ring[k]
	center /= count
	var seams := false
	for k in count:
		seams = seams or (walls[k] == Edge.SEAM and _cut(shapes, head, count, k))
	if not seams:
		_simplify(ring, walls)
		count = ring.size()
	var half := _side * 0.5
	var spot := Vector2i((center / half).floor()).clamp(Vector2i.ZERO, Vector2i.ONE)
	var origin := Vector2(spot) * half
	var height := shapes[head].y
	var base := shapes[head].z if shapes[head].z < height else 0.0
	var records: PackedVector3Array = result[spot.y * 2 + spot.x][1 if height >= SKYLINE else 0]
	records.append(Vector3(count, height, base))
	records.append(Vector3(level.x, level.y, int(shapes[head + 1].z) >> 3))
	for k in count:
		var a := ring[k - 1]
		var b := ring[k]
		var wall := int(walls[k])
		if wall == Wall.FREE and base == 0.0 and a.distance_to(b) > 3.2 and _on_street(a, b):
			wall = Wall.FRONT
		records.append(Vector3(b.x - origin.x, b.y - origin.y, wall))
	result[spot.y * 2 + spot.x][1 if height >= SKYLINE else 0] = records


# Tile coordinates are half a metre apart, which leaves many corners that
# only nudge a straight wall. Neighbours drop the same ones.
static func _simplify(ring: PackedVector2Array, walls: PackedByteArray) -> void:
	var i := 0
	while i < ring.size() and ring.size() > 4:
		var next := (i + 1) % ring.size()
		var foot := Geometry2D.get_closest_point_to_segment(ring[i], ring[i - 1], ring[next])
		if walls[i] == walls[next] and foot.distance_squared_to(ring[i]) < 0.045:
			ring.remove_at(i)
			walls.remove_at(i)
		else:
			i += 1
