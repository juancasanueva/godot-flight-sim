extends RefCounted
## The Bay's frame (see scenery/bay.gd) as fixed-scale zoom-12 tiles, the form
## the shared survey compiler expects. World +X east, +Z south, metres.
const PIXEL := 30.19036
const TILES := Rect2i(653, 1580, 5, 7)
const WIDTH := 256.0 * PIXEL
const ORIGIN := Vector2(0.293824, 0.508361092) * (1280.0 * PIXEL)
const BOUNDS := Rect2(-ORIGIN, Vector2(TILES.size) * WIDTH)
## Buildings, streets and trees are streamed in squares of this size.
const STEP := WIDTH / 8.0
const CELLS := Rect2i(0, 0, 40, 56)


static func project(lon: float, lat: float) -> Vector2:
	# Subtract the tile origin before conversion to single-precision vectors.
	var x := (lon + 180.0) * (4096.0 / 360.0)
	var y := 2048.0 * (1.0 - asinh(tan(deg_to_rad(lat))) / PI)
	return Vector2((x - TILES.position.x) * WIDTH - ORIGIN.x, (y - TILES.position.y) * WIDTH - ORIGIN.y)


static func lon_lat(point: Vector2) -> Vector2:
	var at := (point + ORIGIN) / WIDTH
	var lon := (at.x + TILES.position.x) * (360.0 / 4096.0) - 180.0
	var lat := rad_to_deg(atan(sinh(PI * (1.0 - (at.y + TILES.position.y) / 2048.0))))
	return Vector2(lon, lat)


static func corner(cell: Vector2i) -> Vector2:
	return Vector2(cell) * STEP - ORIGIN


static func cell_at(point: Vector2) -> Vector2i:
	return Vector2i(((point + ORIGIN) / STEP).floor())
