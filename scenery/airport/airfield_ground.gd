extends RefCounted
## Survey coordinates and grading masks are immutable before the first region job.
## One oriented box covers a runway, its parallel taxiway and all crossovers.

const Sites := preload("res://scenery/airport/sites.gd")
const PIXEL := 30.19036
const FIRST := Vector2.ONE * PIXEL * 0.5 - Vector2(0.293824, 0.508361092) * (1280 * PIXEL)
# Patch limits on the same texel-centred grid as the peninsula mesh.
const EXTENSIONS := [Rect2i(296, 1792, 60, 24), Rect2i(1032, 1792, 56, 24)]
const GRADE := 4.0
const BLEND := 120.0


class Zone:
	var local: Transform2D
	var half: Vector2
	var bounds: Rect2

	func _init(center: Vector2, axis: Vector2, size: Vector2) -> void:
		var frame := Transform2D(axis, -axis.orthogonal(), center)
		local = frame.inverse()
		half = size * 0.5 + Vector2.ONE * 35.0
		bounds = frame * Rect2(-half, half * 2.0)

	func distance_to(point: Vector2) -> float:
		var gap := (local * point).abs() - half
		return maxf(gap.x, gap.y)

	func intersects(points: PackedVector2Array, first: int, end: int) -> bool:
		# Include the 8 m maximum road miter and tree crown. Test the whole
		# footprint, not just vertices: a long segment can span a runway.
		var box := Rect2(local * points[first], Vector2.ZERO)
		for i in range(first + 1, end):
			box = box.expand(local * points[i])
		return box.grow(8).intersects(Rect2(-half, half * 2.0))


var zones: Array[Zone] = []
# The baked Bay exclusion stops short of SFO's north maintenance ramp.
# Reserve just the two apron shoulders for scenery, not for DEM grading:
# the inlet lies inside their bounds and must stay below sea level.
var _maintenance: Array[Zone] = [
	Zone.new(Vector2(7360, 20715), Vector2.RIGHT, Vector2(640, 790)),
	Zone.new(Vector2(7750, 20400), Vector2.RIGHT, Vector2(630, 510)),
]


func _init(fields: Array = Sites.FIELDS) -> void:
	for site in fields:
		var heading: Vector2 = site.strips[0][0].direction_to(site.strips[0][1])
		zones.append(Zone.new(site.ramp, heading, site.size))
		var first: Array = site.strips[0]
		var taxi := heading.orthogonal() * float(first[5])
		var nearest := Geometry2D.get_closest_point_to_segment(site.ramp, first[0] + taxi, first[1] + taxi)
		var link_size := Vector2(site.size.x * 0.64 + 24.0, nearest.distance_to(site.ramp))
		zones.append(Zone.new(nearest.lerp(site.ramp, 0.5), heading, link_size))
		for strip in site.strips:
			var a: Vector2 = strip[0]
			var b: Vector2 = strip[1]
			var axis := a.direction_to(b)
			var offset := axis.orthogonal() * float(strip[5])
			# Continue both southern approaches beyond the last local DEM row.
			if b.y > 34400:
				b += axis * ((34980.0 - b.y) / axis.y)
			var size := Vector2(a.distance_to(b), strip[2] + offset.length())
			zones.append(Zone.new((a + b + offset) * 0.5, axis, size))


static func extension(point: Vector2) -> bool:
	var pixel := (point - FIRST) / PIXEL
	for patch: Rect2i in EXTENSIONS:
		if Rect2(patch).grow_side(SIDE_TOP, 1.0).has_point(pixel):
			return true
	return false


func near_cell(cell: Vector2i) -> Array[Zone]:
	var nearby: Array[Zone] = []
	var step := Vector2.ONE * (32 * PIXEL)
	# Footprints are owned by their centroid cell; include neighbours.
	var bounds := Rect2(Vector2(cell) * step + FIRST, step).grow(step.x)
	for zone in _maintenance:
		if zone.bounds.intersects(bounds):
			nearby.append(zone)
	for zone in zones:
		if zone.bounds.intersects(bounds):
			nearby.append(zone)
	return nearby


func filter(cell: Vector2i, records: PackedVector2Array) -> PackedVector2Array:
	var nearby := near_cell(cell)
	if nearby.is_empty():
		return records
	var kept := PackedVector2Array()
	var i := 0
	while i < records.size():
		var end := i + 1 + int(records[i].x)
		var clear := true
		for zone in nearby:
			if zone.intersects(records, i + 1, end):
				clear = false
				break
		if clear:
			kept.append_array(records.slice(i, end))
		i = end
	return kept


# Modify private copies of the packed RG elevations once, not every terrain
# query. Blue, formerly zero, masks stale aerial markings and street lights.
func grade(north: Image, south: Image) -> void:
	south.crop(1280, 512 + EXTENSIONS[0].size.y + 1)
	south.blit_rect(south, Rect2i(0, 511, 1280, 1), Vector2i(0, 512))
	for patch: Rect2i in EXTENSIONS:
		for x in range(patch.position.x, patch.end.x + 1):
			var shore := south.get_pixel(x, 511)
			for y in range(513, south.get_height()):
				# Round off the local coastline instead of ending on a tile edge.
				var side := mini(x - patch.position.x, patch.end.x - x)
				var reach := minf(8 + 3*sin(x*0.43) + 2*cos(x*0.83), side * 0.6)
				var depth := smoothstep(512.0, 513.0 + reach, y)
				var h := roundi(lerpf(shore.r8 * 256 + shore.g8, 192, depth))
				south.set_pixel(x, y, Color8(h >> 8, h & 255, 0))
	for zone in zones:
		var bounds := zone.bounds.grow(250.0)
		var start := Vector2i(((bounds.position - FIRST) / PIXEL).floor())
		var end := Vector2i(((bounds.end - FIRST) / PIXEL).ceil())
		for y in range(start.y, mini(end.y, 1280 + south.get_height())):
			var image := north if y < 1280 else south
			var row := y if y < 1280 else y - 1280
			for x in range(start.x, end.x):
				var p := FIRST + Vector2(x, y) * PIXEL
				var weight := influence(zone, p, PIXEL)
				if weight == 0:
					continue
				var c := image.get_pixel(x, row)
				var h := roundi(lerpf(c.r8 * 256 + c.g8, (GRADE + 16) * 16, weight))
				image.set_pixel(x, row, Color8(h >> 8, h & 255, maxi(c.b8, roundi(255 * weight))))
	# Fade only beyond the playable area, even where an angled runway's
	# grading margin crosses the end of the fallback mesh.
	for patch: Rect2i in EXTENSIONS:
		for x in range(patch.position.x, patch.end.x + 1):
			for y in range(529, south.get_height()):
				var c := south.get_pixel(x, y)
				var fade := smoothstep(528.0, 534.0 + sin(x*0.57), y)
				var h := roundi(lerpf(c.r8 * 256 + c.g8, 192, fade))
				south.set_pixel(x, y, Color8(h >> 8, h & 255, c.b8))


static func influence(zone: Zone, p: Vector2, spacing: float) -> float:
	# A full grid diagonal protects the edge from bilinear interpolation.
	var margin := 1.5 * spacing
	return 1.0 - smoothstep(margin, margin + BLEND, zone.distance_to(p))
