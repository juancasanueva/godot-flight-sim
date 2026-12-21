extends RefCounted
## Remove overlapping survey scenery before the first district is streamed.
## Grading extends beyond the pavement; use the precise mask for access roads.

const Ground := preload("res://scenery/airport/airfield_ground.gd")
const Block := preload("res://scenery/nyc/terrain/block.gd")


static func apply(city: Node3D, zones: Array[Ground.Zone], mask: BitMap, chart: Rect2) -> void:
	var scale := Vector2(mask.get_size()) / chart.size
	var side: float = city._side
	for key: Vector2i in city._survey:
		var origin: Vector2 = city._bounds.position + Vector2(key) * side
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
		records[1] = _streets(records[1], Transform2D(0.0, origin - chart.position).scaled(scale), mask)
		records[2] = _cover(records[2], origin, nearby, side)
		records[4] = _buildings(records[4], origin, nearby, remap, true)
		records[5] = _bins(records[5], remap)
		city._survey[key] = records
		var skyline := city.get_node_or_null("Skyline_%d_%d" % [key.x, key.y]) as MeshInstance3D
		if skyline:
			# Towers are prebuilt rather than streamed. Rebuild any survivors
			# at the new elevation without modifying the cached mesh.
			var block := Block.new(key, city._geo)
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


static func _cover(data: PackedByteArray, origin: Vector2, zones: Array[Ground.Zone], side: float) -> PackedByteArray:
	var canopy := Block.Canopy.new(side)
	canopy._mask = data.duplicate()
	for zone in zones:
		var h := zone.half + Vector2.ONE * 9.0
		var shape := PackedVector2Array([h, Vector2(-h.x, h.y), -h, Vector2(h.x, -h.y)])
		var local := Transform2D(0.0, -origin) * zone.local.affine_inverse()
		canopy.record(Block.MVT.POLYGON, local * shape, {"layer": "building"})
	return canopy._mask
