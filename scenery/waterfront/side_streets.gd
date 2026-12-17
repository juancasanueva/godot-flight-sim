extends SceneTree
## Offline only. Find cross streets adjoining the surveyed traffic network
## in the higher-coverage DataSF light atlas. All distances are in metres.

const Atlas := preload("res://scenery/lights/bake.gd")
const PATH := "res://scenery/waterfront/roads.res"
const SPEED := 8.0 # Primary streets from bake.gd have speeds of 11, 13 or 15.
const REACH := 280.0
const WALL_CELL := 64.0
var bay := preload("res://scenery/bay.gd").new()
var lights: PackedByteArray
var occupied := Image.create_empty(Atlas.SIZE, Atlas.SIZE, false, Image.FORMAT_L8)
var walls := {}
var junctions := {}


func pixel(p: Vector2) -> Vector2i:
	return Vector2i(((p - Atlas.CORNER) / 4).floor())


func reserve(a: Vector2, b: Vector2) -> void:
	var steps := ceili(a.distance_to(b) / 2)
	for i in steps + 1:
		var at := pixel(a.lerp(b, i / float(steps)))
		occupied.fill_rect(Rect2i(at - Vector2i.ONE, Vector2i(3, 3)), Color.WHITE)


func add_junction(p: Vector2) -> void:
	var cell := Vector2i((p / REACH).floor())
	junctions.get_or_add(cell, []).append(p)


func crossing_center(x: int, y: int) -> Vector2:
	# Subpixel centering keeps the curbs away from narrow rows of houses.
	var center := Vector2.ZERO
	var weight := 0.0
	for row in range(y - 2, y + 3):
		for col in range(x - 2, x + 3):
			var value := lights[row * Atlas.SIZE + col]
			center += Vector2(col + 0.5, row + 0.5) * value
			weight += value
	return Atlas.CORNER + center * (4.0 / weight)


func find_crossings() -> void:
	# Lamps are spaced along each street. Require three arms continuing
	# beyond the light halo so a lone lamp never becomes a junction.
	var arms := []
	for i in 24:
		var axis := Vector2.RIGHT.rotated(i * TAU / 24)
		var offsets := PackedInt32Array()
		for r in [3, 5]:
			var p := Vector2i((axis * r).round())
			offsets.append(p.y * Atlas.SIZE + p.x)
		arms.append(offsets)
	var seen := occupied.duplicate() as Image
	for y in range(6, Atlas.SIZE - 6):
		for x in range(6, Atlas.SIZE - 6):
			var index := y * Atlas.SIZE + x
			if lights[index] < 140 or seen.get_pixel(x, y).r > 0:
				continue
			var mask := 0
			for i in 24:
				if lights[index + arms[i][0]] >= 24 and lights[index + arms[i][1]] >= 24:
					mask |= 1 << i
			# Test all rotations of a T, allowing one angular bin of error.
			mask |= (mask << 24)
			var spread := mask | (mask >> 1) | (mask << 1)
			if mask & (spread >> 6) & (spread >> 12):
				add_junction(crossing_center(x, y))
				seen.fill_rect(Rect2i(x - 3, y - 3, 7, 7), Color.WHITE)


func index_buildings() -> void:
	var data: PackedVector2Array = preload("res://scenery/buildings/sf.res").get_meta("footprints")
	var i := 0
	while i < data.size():
		var count := int(data[i].x)
		var ring := data.slice(i + 1, i + 1 + count)
		i += 1 + count
		var bounds := Rect2(ring[0], Vector2.ZERO)
		for p in ring:
			bounds = bounds.expand(p)
		bounds = bounds.grow(8)
		for x in range(floori(bounds.position.x / WALL_CELL), floori(bounds.end.x / WALL_CELL) + 1):
			for y in range(floori(bounds.position.y / WALL_CELL), floori(bounds.end.y / WALL_CELL) + 1):
				walls.get_or_add(Vector2i(x, y), []).append(ring)


func clear_block(a: Vector2, b: Vector2) -> bool:
	var steps := ceili(a.distance_to(b) / 4)
	var cells := {}
	for i in steps + 1:
		var p := a.lerp(b, i / float(steps))
		var at := pixel(p)
		if not Rect2i(Vector2i.ZERO, occupied.get_size()).has_point(at):
			return false
		if i >= 3 and i <= steps - 3 and occupied.get_pixelv(at).r > 0:
			return false
		if lights[at.y * Atlas.SIZE + at.x] < 20 or bay.height_at(p.x, p.y) < 1:
			return false
		cells[Vector2i((p / WALL_CELL).floor())] = true
	# Keep both moving lanes and the parked cars clear of building walls.
	for cell in cells:
		for ring: PackedVector2Array in walls.get(cell, []):
			if Geometry2D.is_point_in_polygon(a, ring):
				return false
			for j in ring.size():
				var near := Geometry2D.get_closest_points_between_segments(a, b, ring[j-1], ring[j])
				if near[0].distance_to(near[1]) < 6.5:
					return false
	return true


func extend_network(roads: PackedVector2Array, starts: Dictionary) -> void:
	# Walk outwards from known intersections, trying shorter links first.
	# This excludes disconnected fragments and avoids paving over a crossing.
	var queue := starts.keys()
	var cursor := 0
	while cursor < queue.size():
		var a: Vector2 = queue[cursor]
		cursor += 1
		var cell := Vector2i((a / REACH).floor())
		var nearby := []
		for x in range(-1, 2):
			for y in range(-1, 2):
				nearby.append_array(junctions.get(cell + Vector2i(x, y), []))
		nearby.sort_custom(func(p, q): return a.distance_squared_to(p) < a.distance_squared_to(q))
		for b: Vector2 in nearby:
			var length := a.distance_to(b)
			if length >= 60 and length <= REACH and clear_block(a, b):
				roads.append_array([a, b, Vector2(SPEED, 1)])
				reserve(a, b)
				if not starts.has(b):
					starts[b] = true
					queue.append(b)


func _initialize() -> void:
	var image := Image.new()
	var bytes := FileAccess.get_file_as_bytes("res://scenery/lights/streets.png")
	if image.load_png_from_buffer(bytes) != OK or image.get_format() != Image.FORMAT_L8 \
			or image.get_size() != occupied.get_size():
		push_error("Expected the original grayscale street-light atlas")
		bay.free()
		quit(1)
		return
	lights = image.get_data()
	var base: PackedVector2Array = load(PATH).get_meta("roads")
	var roads := PackedVector2Array()
	var starts := {}
	for i in range(0, base.size(), 3):
		if base[i+2].x == SPEED:
			continue # Discard last bake's side streets before regenerating.
		roads.append_array(base.slice(i, i + 3))
		starts[base[i]] = true
		starts[base[i+1]] = true
		reserve(base[i], base[i+1])
	for p in starts:
		add_junction(p)
	# The district kit already draws a hand-fitted Alamo Square grid.
	occupied.fill_rect(Rect2i(pixel(Vector2(3550, 4400)), Vector2i(170, 200)), Color.WHITE)
	find_crossings()
	index_buildings()
	var initial := roads.size()
	extend_network(roads, starts)
	print("Added ", (roads.size() - initial) / 3, " side streets")
	var result := Resource.new()
	result.set_meta("roads", roads)
	bay.free()
	quit(ResourceSaver.save(result, PATH, ResourceSaver.FLAG_COMPRESS))
