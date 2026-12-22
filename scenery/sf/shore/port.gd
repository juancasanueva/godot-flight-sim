extends RefCounted
## Which part of the Bay has a mapped edge. Kept apart from the compiler, so
## that loading the terrain does not load every city's survey.

const Bay := preload("res://scenery/sf/geo.gd")

# The waters whose edge is drawn from the map, clockwise from the Marina.
const PORT := [-122.4490, 37.8000, -122.4490, 37.8125, -122.4190, 37.8155, -122.3960, 37.8160,
	-122.3835, 37.8380, -122.4000, 37.8900, -122.4080, 37.9120, -122.4350, 37.9400, -122.4400, 37.9800,
	-121.9000, 37.9800, -121.9000, 37.4000, -122.3600, 37.4000, -122.4300, 37.5600, -122.4400, 37.7000]

static var _ring := _outline()


static func _outline() -> PackedVector2Array:
	var ring := PackedVector2Array()
	for i in range(0, PORT.size(), 2):
		ring.append(Vector2(PORT[i], PORT[i + 1]))
	return ring


static func sheltered(world: Vector2) -> bool:
	return Geometry2D.is_point_in_polygon(Bay.lon_lat(world), _ring)


## The sheltered water as a raster over the whole Bay, fading out at its mouth.
static func shelter() -> Image:
	var size: Vector2i = Bay.TILES.size * 32
	var image := Image.create_empty(size.x, size.y, false, Image.FORMAT_L8)
	for y in size.y:
		for x in size.x:
			if sheltered(Bay.BOUNDS.position + (Vector2(x, y) + Vector2.ONE * 0.5) * (Bay.WIDTH / 32.0)):
				image.set_pixel(x, y, Color.WHITE)
	return image
