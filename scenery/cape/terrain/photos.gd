extends SceneTree
## Resample the 34HBH true-colour granule into the same Mercator grid as
## the district vectors. The chart and the canopy previews share this grid.

const Geo := preload("res://scenery/cape/geo.gd")
const PACK := "res://scenery/cape/terrain/"
const EDGE := 10980
const START := Geo.TILES.position * 4
const SIZE := Geo.TILES.size * 4


func _initialize() -> void:
	if OS.get_cmdline_user_args().size() != 1:
		printerr("Expected -- <tile directory>")
		quit(2)
		return
	var dir := OS.get_cmdline_user_args()[0]
	var bytes := FileAccess.get_file_as_bytes(dir.path_join("TCI.raw"))
	if bytes.size() != EDGE * EDGE * 3:
		printerr("Expected the 10980 × 10980 RGB Sentinel-2 TCI raster")
		quit(1)
		return
	var raster := Image.create_from_data(EDGE, EDGE, false, Image.FORMAT_RGB8, bytes)
	var area := Image.create_empty(SIZE.x * 256, SIZE.y * 256, false, Image.FORMAT_RGB8)
	for y in SIZE.y:
		for x in SIZE.x:
			var key := START + Vector2i(x, y)
			var tile := _tile(raster, key)
			if not tile or tile.save_jpg(dir.path_join("%d-%d.jpg" % [key.x, key.y]), 0.96) != OK:
				quit(1)
				return
			area.blit_rect(tile, Rect2i(0, 0, 256, 256), Vector2i(x, y) * 256)
	var result := area.save_jpg(PACK + "region.jpg", 0.93)
	area.resize(SIZE.x * 64, SIZE.y * 64, Image.INTERPOLATE_LANCZOS)
	result |= area.save_jpg(PACK + "map.jpg", 0.92)
	quit(result)


func _tile(raster: Image, key: Vector2i) -> Image:
	var nw := _pixel(key)
	var ne := _pixel(key + Vector2i.RIGHT)
	var sw := _pixel(key + Vector2i.DOWN)
	var se := _pixel(key + Vector2i.ONE)
	var tile := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	# Interpolate grid coordinates across each 2.03 km district. Subpixel
	# bilinear sampling avoids stair-stepping along the rotated UTM grid.
	for y in 256:
		var west := nw.lerp(sw, (y + 0.5) / 256)
		var east := ne.lerp(se, (y + 0.5) / 256)
		for x in 256:
			var p := west.lerp(east, (x + 0.5) / 256)
			var i := int(p.x)
			var j := int(p.y)
			if mini(i, j) < 0 or maxi(i, j) >= EDGE - 1:
				printerr("District outside 34HBH: ", key)
				return null
			var a := raster.get_pixel(i, j).lerp(raster.get_pixel(i + 1, j), p.x - i)
			var b := raster.get_pixel(i, j + 1).lerp(raster.get_pixel(i + 1, j + 1), p.x - i)
			tile.set_pixel(x, y, a.lerp(b, p.y - j))
	return tile


# WGS84 to UTM 34S (EPSG:32734), limited to this granule near the central
# meridian. Easting/northing at the upper left: (199980, 6300040), 10 m pixels.
func _pixel(key: Vector2i) -> Vector2:
	const E := 0.00669437999014
	const SCALE := 6378137.0 * 0.9996
	var lat := atan(sinh(PI * (1.0 - key.y / 8192.0)))
	var lon := key.x * (TAU / 16384.0) - PI
	var a := cos(lat) * (lon - deg_to_rad(21))
	var t := tan(lat) ** 2
	var c := E / (1 - E) * cos(lat) ** 2
	var n := SCALE / sqrt(1 - E * sin(lat) ** 2)
	var m := SCALE * (0.99832429845 * lat - 0.00251460706 * sin(2 * lat)
			+ 0.00000263905 * sin(4 * lat) - 0.00000000342 * sin(6 * lat))
	var x := 500000 + n * (a + (1 - t + c) * a ** 3 / 6 + (5 - 18 * t + t * t) * a ** 5 / 120)
	var y := 10000000 + m + n * tan(lat) * (a * a / 2 + (5 - t + 9 * c + 4 * c * c) * a ** 4 / 24)
	return Vector2((x - 199980) / 10 - 0.5, (6300040 - y) / 10 - 0.5)
