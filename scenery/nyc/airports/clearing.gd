extends RefCounted
## Make room for airfields that the survey was compiled without. The packs
## stay as they are: buildings, streets, woods and trees go from the city's
## own copy before the first district is streamed. After a new survey there
## is little left to remove. New York and Cape Town use it.

const Ground := preload("res://scenery/airport/airfield_ground.gd")
const Clearance := preload("res://scenery/airport/mapped_clearance.gd")
const CURB := 8.0 # Half of the widest street, as in Zone.intersects.
const OVERRUN := 250.0 # Metres without trees beyond each end of a runway.
const SHORE := 38.0 # Metres from the water within which the mapped shoreline is kept.
const BANK := 0.12 # Top of the shore above the ground, as in shore.gd.


## With `open_ends` no building stays within the overruns either, as where the
## bake has reserved the approaches.
static func apply(city: Node3D, fields: Array, open_ends := false) -> void:
	var zones := Ground.new(fields).zones
	var overruns: Array[Ground.Zone] = []
	for site in fields:
		for strip in site.strips:
			for end in 2:
				var outward: Vector2 = strip[1 - end].direction_to(strip[end])
				overruns.append(Ground.Zone.new(strip[end] + outward * OVERRUN * 0.5, outward, Vector2(OVERRUN, strip[2])))
	# Only New York has a mapped shoreline and street trees.
	var mapped := "_planted" in city
	if mapped:
		_coast(city, zones)
		city._planted = city._planted.duplicate()
	var side: float = city._side
	for key: Vector2i in city._survey:
		var origin: Vector2 = city._bounds.position + Vector2(key) * side
		# A building or a street reaches over the edge of its district.
		var cell := Rect2(origin, Vector2.ONE * side).grow(120)
		var inside := zones.filter(func(zone: Ground.Zone) -> bool: return zone.bounds.intersects(cell))
		var open := overruns.filter(func(zone: Ground.Zone) -> bool: return zone.bounds.intersects(cell))
		if inside.is_empty() and open.is_empty():
			continue
		open.append_array(inside)
		var records: Array = city._survey[key].duplicate()
		var solid := open if open_ends else inside
		if not solid.is_empty():
			var remap := {}
			records[0] = Clearance._buildings(records[0], origin, solid, remap, false)
			records[1] = _streets(records[1], origin, inside)
			records[4] = Clearance._buildings(records[4], origin, solid, remap, true)
			records[5] = Clearance._bins(records[5], remap)
		records[2] = Clearance._cover(records[2], origin, open, side)
		city._survey[key] = records
		if mapped and city._planted.has(key):
			city._planted[key] = _trees(city._planted[key], origin, open)


## Level ground replaces the shoreline where it counts as airfield, which
## suits a runway on a pier. These fields end on their own bank instead: next
## to the water the ground is as level, but the shoreline still cuts it.
static func _coast(city: Node3D, zones: Array[Ground.Zone]) -> void:
	var heights = city._heights
	var image: Image = heights.image
	for zone in zones:
		var box := zone.bounds.grow(Ground.BLEND + 2.0 * heights.step)
		var start := Vector2i(((box.position - heights.first) / heights.step).floor()).max(Vector2i.ZERO)
		var end := Vector2i(((box.end - heights.first) / heights.step).ceil()).min(image.get_size())
		for y in range(start.y, end.y):
			for x in range(start.x, end.x):
				var c := image.get_pixel(x, y)
				if c.b8 > 124 and city.harbor.depth(heights.first + Vector2(x, y) * heights.step) > -SHORE:
					image.set_pixel(x, y, Color8(c.r8, c.g8, 124, c.a8))
	city.elevation.update(image)
	# The banks were laid on the old ground.
	for tile: MeshInstance3D in city.find_children("Shore_*", "MeshInstance3D", false, false):
		var place := Rect2(tile.position.x, tile.position.z, city._side, city._side)
		var near := zones.filter(func(zone: Ground.Zone) -> bool: return zone.bounds.grow(Ground.BLEND * 2.0).intersects(place))
		if near.is_empty():
			continue
		var arrays: Array = tile.mesh.surface_get_arrays(0)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for i in points.size():
			var p := Vector2(points[i].x, points[i].z) + place.position
			if points[i].y > 0.0 and near.any(func(zone: Ground.Zone) -> bool: return Ground.influence(zone, p, heights.step) > 0.0):
				points[i].y = maxf(points[i].y, heights.sample(p.x, p.y) + BANK)
		arrays[Mesh.ARRAY_VERTEX] = points
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		tile.mesh = mesh


## Cut the streets at the edge of the field. A piece that is left between two
## runways leads nowhere and goes as well.
static func _streets(data: PackedVector2Array, origin: Vector2, zones: Array[Ground.Zone]) -> PackedVector2Array:
	var to_world := Transform2D(0.0, origin)
	var walls: Array[PackedVector2Array] = []
	for zone in zones:
		var h := zone.half + Vector2.ONE * CURB
		walls.append(to_world.affine_inverse() * zone.local.affine_inverse()
				* PackedVector2Array([h, Vector2(-h.x, h.y), -h, Vector2(h.x, -h.y)]))
	var kept := PackedVector2Array()
	var i := 0
	while i < data.size():
		var end := i + 1 + int(data[i].x)
		var path := data.slice(i + 1, end)
		var pieces: Array[PackedVector2Array] = [path]
		for j in zones.size():
			if not zones[j].intersects(to_world * path, 0, path.size()):
				continue
			var rest: Array[PackedVector2Array] = []
			for piece in pieces:
				rest.append_array(Geometry2D.clip_polyline_with_polygon(piece, walls[j]))
			pieces = rest
		for piece in pieces:
			if _ends_in(piece, path[0]) or _ends_in(piece, path[-1]):
				kept.append(Vector2(piece.size(), data[i].y))
				kept.append_array(piece)
		i = end
	return kept


static func _ends_in(piece: PackedVector2Array, p: Vector2) -> bool:
	return piece[0].distance_squared_to(p) < 0.01 or piece[-1].distance_squared_to(p) < 0.01


## Rows of east, south, height and kind. A crown is about as wide as it is high.
static func _trees(rows: PackedVector4Array, origin: Vector2, zones: Array[Ground.Zone]) -> PackedVector4Array:
	var kept := PackedVector4Array()
	for tree in rows:
		var p := origin + Vector2(tree.x, tree.y)
		var clear := true
		for zone in zones:
			clear = clear and zone.distance_to(p) > tree.z * 0.5
		if clear:
			kept.append(tree)
	return kept
