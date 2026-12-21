extends RefCounted
## Reserve the expanded CDG airside in the existing offline Paris survey.
## Coordinates from © OpenStreetMap contributors (ODbL), openstreetmap.org/copyright.

const Geo := preload("res://scenery/paris/geo.gd")
const Sites := preload("res://scenery/paris/airports/sites.gd")
const Ground := preload("res://scenery/airport/airfield_ground.gd")
const CHART := preload("res://scenery/paris/airports/airside.gd").CHART
const Block := preload("res://scenery/nyc/terrain/block.gd")

# West, north, east, south in metres in the runway frame. Separate strips
# leave the landside hotels, access roads and logistics district intact.
const AIRSIDE := [
	# North runways, western freight and de-icing pads
	[-2680, -1440, 1640, -920], [-1880, -1810, 1030, -1400],
	[-1920, -970, -960, -750], [-3750, -1190, -2950, -930],
	[-3110, -985, -1910, -475], [-3120, -640, -2700, -90],
	[-4140, -855, -3040, -715], [-4140, -745, -4050, -455],
	# Terminal 1, central tower and Terminal 3
	[-1040, -990, 205, -125], [-180, -160, -130, 45],
	[100, -395, 610, -120], [595, -610, 1140, -355],
	[590, -450, 780, -105],
	# Maintenance and eastern perimeter
	[920, -960, 1050, -675], [400, -1090, 2260, -895],
	[1710, -610, 2370, -170], [2180, -970, 2360, 260],
	[2550, -50, 2750, 60], [3195, 15, 3360, 180], [3630, -720, 3810, -285],
	# Terminal 2 and connecting taxiways
	[35, -175, 235, 350], [110, 290, 400, 1170], [290, 290, 3560, 1390],
	[865, 205, 3550, 390], [3350, 745, 3970, 1120],
	# South runways
	[-265, 1110, 3880, 1440], [-175, 1430, 4310, 1630],
	[3780, 1290, 4310, 1490], [575, 1610, 3710, 2010],
	# Cargo stands and hangars
	[-1520, 1320, -1150, 2150], [-1380, 1130, 360, 1290],
	[-1320, 1250, -965, 1480], [-1360, 890, -340, 1140],
	[-835, 660, -250, 970], [-90, 705, 85, 875],
]


static func apply(city: Node3D) -> void:
	var frame := Transform2D(-0.082, Geo.project(2.55, 49.01))
	var zones: Array[Ground.Zone] = []
	for strip in AIRSIDE:
		var a := Vector2(strip[0], strip[1])
		var b := Vector2(strip[2], strip[3])
		zones.append(Ground.Zone.new(frame * a.lerp(b, 0.5), frame.x, b - a))
	Sites.grade_airside(city._heights.image, zones)
	city.elevation.update(city._heights.image)

	# Grading shoulders can be much wider than the actual taxiway. Preserve
	# landside traffic there, using the same chart frame as the pavement.
	var mask := preload("res://scenery/paris/airports/road_mask.res") as BitMap
	var corner := Geo.project(2.56762, 49.0041) + CHART.position
	var scale := Vector2(mask.get_size()) / CHART.size
	var side := Geo.WIDTH / 4
	for key: Vector2i in city._survey:
		var origin := Geo.BOUNDS.position + Vector2(key) * side
		var cell := Rect2(origin, Vector2.ONE * side).grow(120)
		var nearby: Array[Ground.Zone] = []
		for zone in zones:
			if zone.bounds.intersects(cell):
				nearby.append(zone)
		if nearby.is_empty():
			continue
		var records: Array = city._survey[key].duplicate()
		var remap := {}
		records[0] = _buildings(records[0], origin, nearby, remap, false)
		records[1] = _streets(records[1], Transform2D(0.0, origin - corner).scaled(scale), mask)
		records[2] = _cover(records[2], origin, nearby)
		records[4] = _buildings(records[4], origin, nearby, remap, true)
		records[5] = _bins(records[5], remap)
		city._survey[key] = records
		var skyline := city.get_node_or_null("Skyline_%d_%d" % [key.x, key.y]) as MeshInstance3D
		if skyline:
			# Towers are prebuilt rather than streamed. Rebuild any survivors
			# at the new elevation without modifying the cached mesh.
			var block := Block.new(key, Geo)
			block.build_tile([records[4], PackedVector2Array()], city._heights)
			skyline.mesh = null
			if not block.arrays.is_empty():
				var mesh := ArrayMesh.new()
				mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, block.arrays)
				skyline.mesh = mesh


static func _blocked(points: PackedVector2Array, first: int, end: int, zones: Array[Ground.Zone]) -> bool:
	for zone in zones:
		if zone.intersects(points, first, end):
			return true
	return false


static func _buildings(data: PackedVector3Array, origin: Vector2, zones: Array[Ground.Zone],
		remap: Dictionary, towers: bool) -> PackedVector3Array:
	var kept := PackedVector3Array()
	var i := 0
	while i < data.size():
		var end := i + 1 + int(data[i].x)
		var ring := PackedVector2Array()
		for j in range(i + 1, end):
			ring.append(origin + Vector2(data[j].x, data[j].y))
		if not _blocked(ring, 0, ring.size(), zones):
			# Block.contact uses complemented offsets for skyline footprints.
			remap[~i if towers else i] = ~kept.size() if towers else kept.size()
			kept.append_array(data.slice(i, end))
		i = end
	return kept


static func _bins(data: PackedInt32Array, remap: Dictionary) -> PackedInt32Array:
	var kept := PackedInt32Array()
	kept.resize(Block.BINS * Block.BINS + 1)
	for bin in Block.BINS * Block.BINS:
		kept[bin] = kept.size()
		for j in range(data[bin], data[bin + 1]):
			if remap.has(data[j]):
				kept.append(remap[data[j]])
	kept[Block.BINS * Block.BINS] = kept.size()
	return kept


static func _streets(data: PackedVector2Array, to_mask: Transform2D, mask: BitMap) -> PackedVector2Array:
	var kept := PackedVector2Array()
	var pixels := to_mask * data
	var i := 0
	while i < data.size():
		var end := i + 1 + int(data[i].x)
		var path := PackedVector2Array()
		for j in range(i + 2, end):
			var a := data[j - 1]
			var b := data[j]
			var t := _clear_fraction(pixels[j - 1], pixels[j], mask)
			if t > 0 and path.is_empty():
				path.append(a)
			if t == 1:
				path.append(b)
				continue
			# Clip both approaches. Don't strand a new fragment between
			# two taxiways if neither original endpoint connects to it.
			if t > 0:
				path.append(a.lerp(b, t))
			_append_path(kept, path, data[i].y)
			path.clear()
			var back := _clear_fraction(pixels[j], pixels[j - 1], mask)
			if back > 0:
				path.append(b.lerp(a, back))
				path.append(b)
		_append_path(kept, path, data[i].y)
		i = end
	return kept


# Sample at half-cell intervals, but only add new vertices at cuts.
static func _clear_fraction(a: Vector2, b: Vector2, mask: BitMap) -> float:
	var bounds := Rect2i(Vector2i.ZERO, mask.get_size())
	var steps := maxi(1, ceili(a.distance_to(b) * 2))
	for k in steps + 1:
		var pixel := Vector2i(a.lerp(b, float(k) / steps).floor())
		if bounds.has_point(pixel) and mask.get_bitv(pixel):
			return float(maxi(0, k - 1)) / steps
	return 1.0


static func _append_path(kept: PackedVector2Array, path: PackedVector2Array, width: float) -> void:
	if path.size() >= 2 and (path.size() > 2 or path[0] != path[1]):
		kept.append(Vector2(path.size(), width))
		kept.append_array(path)


static func _cover(data: PackedByteArray, origin: Vector2, zones: Array[Ground.Zone]) -> PackedByteArray:
	var canopy := Block.Canopy.new(Geo.WIDTH / 4)
	canopy._mask = data.duplicate()
	for zone in zones:
		var h := zone.half + Vector2.ONE * 9.0
		var shape := PackedVector2Array([h, Vector2(-h.x, h.y), -h, Vector2(h.x, -h.y)])
		var local := Transform2D(0.0, -origin) * zone.local.affine_inverse()
		canopy.record(Block.MVT.POLYGON, local * shape, {"layer": "building"})
	return canopy._mask
