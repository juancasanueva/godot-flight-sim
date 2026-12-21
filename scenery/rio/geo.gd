extends RefCounted
## Rio de Janeiro fixed-scale Web Mercator frame. World +X east, +Z south (metres).
const TILES := Rect2i(1553, 2313, 6, 6)
const CENTER := Vector2i(1556, 2316)
const WIDTH := 9012.0
const BOUNDS := Rect2(Vector2(TILES.position - CENTER) * WIDTH, Vector2(TILES.size) * WIDTH)

static func project(lon: float, lat: float) -> Vector2:
	# Subtract the origin before conversion to single-precision vectors.
	var x := (lon + 180.0) * (4096.0 / 360.0)
	var y := 2048.0 * (1.0 - asinh(tan(deg_to_rad(lat))) / PI)
	return Vector2(x - CENTER.x, y - CENTER.y) * WIDTH

static func lon_lat(point: Vector2) -> Vector2:
	var lon := (point.x / WIDTH + CENTER.x) * (360.0 / 4096.0) - 180.0
	var lat := rad_to_deg(atan(sinh(PI * (1.0 - (point.y / WIDTH + CENTER.y) / 2048.0))))
	return Vector2(lon, lat)

static func world(lon: float, lat: float, altitude: float) -> Vector3:
	var p := project(lon, lat)
	return Vector3(p.x, altitude, p.y)
